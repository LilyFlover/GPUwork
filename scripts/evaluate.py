#!/usr/bin/env python3
"""Evaluate an actual infer executable and optionally render a true result image."""
import argparse
import array
import datetime
import hashlib
import json
import os
import pathlib
import platform
import re
import statistics
import subprocess
import sys
import time
from prepare_mnist import digest

def parse_predictions(raw, n, k=10):
    text = raw.decode("ascii")
    tokens = text.split()
    if len(tokens) != n or any(re.fullmatch(r"(0|[1-9][0-9]*)", t) is None for t in tokens):
        raise ValueError(f"infer stdout must contain exactly {n} integer labels; received {len(tokens)} tokens")
    preds = [int(t) for t in tokens]
    if any(t >= k for t in preds):
        raise ValueError("prediction outside class range")
    return preds

def read_labels(path, n):
    if path.stat().st_size != n * 4:
        raise ValueError("label file must contain exactly N int32 values")
    a = array.array("i")
    with path.open("rb") as f:
        a.fromfile(f, n)
    if sys.byteorder != "little":
        a.byteswap()
    if any(t < 0 or t >= 10 for t in a):
        raise ValueError("label outside [0,9]")
    return list(a)

def run_infer(exe, images, model, n, batch):
    env = os.environ.copy()
    env["COURSE_MODEL_DIR"] = str(model.resolve())
    env["CNN_INFER_BATCH"] = str(batch)
    start = time.perf_counter()
    r = subprocess.run([str(exe.resolve()), str(images.resolve()), str(n), "1", "28", "28", "10"],
                       env=env, capture_output=True)
    elapsed = (time.perf_counter() - start) * 1000
    if r.returncode:
        raise RuntimeError(f"infer failed ({r.returncode}): {r.stderr.decode(errors='replace')}")
    predictions = parse_predictions(r.stdout, n)
    metrics = []
    for line in r.stderr.decode(errors="replace").splitlines():
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(item, dict) and item.get("samples") == n and "h2d_forward_d2h_ms" in item:
            metrics.append(item)
    if len(metrics) != 1:
        raise ValueError("missing/unexpected inference timing record")
    gpu_ms = metrics[0]["h2d_forward_d2h_ms"]
    if not isinstance(gpu_ms, (float, int)) or not 0 < gpu_ms < float("inf"):
        raise ValueError("invalid inference timing")
    return predictions, r.stdout, r.stderr, elapsed, gpu_ms

def verify_manifest(path, images, labels, n):
    if not path:
        return False
    m = json.loads(path.read_text(encoding="utf-8"))
    t = m["splits"]["test"]
    if n != 10000 or t["N"] != n:
        raise ValueError("official test requires all 10000 examples")
    if digest(images) != t["images_sha256"] or digest(labels) != t["labels_sha256"]:
        raise ValueError("test file does not match prepared official MNIST manifest")
    from prepare_mnist import FILES
    if m.get("raw_md5") != FILES:
        raise ValueError("manifest does not identify official MNIST source hashes")
    return True

def render_result(metrics, path):
    # Visualization of observed metrics, never a fabricated terminal screenshot.
    from PIL import Image, ImageDraw, ImageFont
    image = Image.new("RGB", (1120, 760), "#101827")
    d = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=24)
    small = ImageFont.load_default(size=17)
    lines = [
        "MNIST / Handwritten CUDA CNN - measured evaluation",
        f"UTC: {metrics['timestamp_utc']}",
        f"GPU: {metrics['gpu'][:85]}",
        f"Samples: {metrics['N']} | correct: {metrics['correct']}",
        f"Accuracy: {metrics['accuracy'] * 100:.4f}% | target >= 96%: {metrics['passed']}",
        f"Official 10000 test provenance checked: {metrics['official_test_verified']}",
        f"Full N H2D + forward + D2H median: {metrics['batch_median_ms']:.3f} ms",
        f"Process median (includes startup/model/I/O): {metrics['process_median_ms']:.3f} ms",
        f"Batch size: {metrics['batch']} | repeats: {metrics['repeats']}",
        "Model SHA256: " + metrics["model_sha256"][:48],
        "Test SHA256: " + metrics["images_sha256"][:48],
    ]
    y = 30
    for line in lines:
        d.text((28, y), line, font=font if y == 30 else small, fill="#e4edf7")
        y += 47
    d.text((28, 585), "Confusion matrix (rows=true, columns=predicted):", font=small, fill="#73d6b4")
    # Compact machine-readable evidence accompanies this image in metrics.json.
    for i, row in enumerate(metrics["confusion_matrix"]):
        d.text((28 + (i // 5) * 550, 620 + (i % 5) * 23),
               f"{i}: " + " ".join(str(v) for v in row), font=small, fill="#cbd5e1")
    image.save(path)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--infer", type=pathlib.Path, default=pathlib.Path("build/infer"))
    p.add_argument("--images", type=pathlib.Path, default=pathlib.Path("data/test_images.f32"))
    p.add_argument("--labels", type=pathlib.Path, default=pathlib.Path("data/test_labels.i32"))
    p.add_argument("--manifest", type=pathlib.Path)
    p.add_argument("--model-dir", type=pathlib.Path, default=pathlib.Path("model"))
    p.add_argument("--out-dir", type=pathlib.Path, default=pathlib.Path("runs/full"))
    p.add_argument("--n", type=int, default=10000)
    p.add_argument("--batch", type=int, default=512)
    p.add_argument("--warmups", type=int, default=1)
    p.add_argument("--repeats", type=int, default=5)
    p.add_argument("--require-accuracy", type=float, default=.96)
    p.add_argument("--result-image", type=pathlib.Path)
    a = p.parse_args()
    if a.n <= 0 or a.repeats < 1 or a.warmups < 0 or not 1 <= a.batch <= 10000 or not 0 <= a.require_accuracy <= 1:
        p.error("invalid evaluation counts/accuracy/batch")
    if a.images.stat().st_size != a.n * 784 * 4:
        raise ValueError("image file size mismatch")
    labels = read_labels(a.labels, a.n)
    official = verify_manifest(a.manifest, a.images, a.labels, a.n)
    a.out_dir.mkdir(parents=True, exist_ok=True)
    timings, processes, expected, raw, stderr = [], [], None, None, None
    for i in range(a.warmups + a.repeats):
        preds, raw, stderr, process_ms, batch_ms = run_infer(a.infer, a.images, a.model_dir, a.n, a.batch)
        if expected is not None and preds != expected:
            raise ValueError("predictions changed across repeated model reload/inference")
        expected = preds
        if i >= a.warmups:
            timings.append(batch_ms)
            processes.append(process_ms)
    correct = sum(x == y for x, y in zip(expected, labels))
    confusion = [[0] * 10 for _ in range(10)]
    for label, pred in zip(labels, expected):
        confusion[label][pred] += 1
    try:
        gpu = subprocess.check_output(["nvidia-smi", "--query-gpu=name,driver_version", "--format=csv,noheader"],
                                      text=True).strip().replace("\n", "; ")
    except (OSError, subprocess.CalledProcessError):
        gpu = "unavailable"
    metrics = {"timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "N": a.n, "correct": correct, "accuracy": correct / a.n,
        "passed": correct / a.n >= a.require_accuracy, "threshold": a.require_accuracy,
        "official_test_verified": official, "gpu": gpu, "platform": platform.platform(),
        "batch": a.batch, "repeats": a.repeats, "batch_ms": timings, "process_ms": processes,
        "batch_median_ms": statistics.median(timings), "process_median_ms": statistics.median(processes),
        "model_sha256": digest(a.model_dir / "model.bin"),
        "images_sha256": digest(a.images), "labels_sha256": digest(a.labels),
        "infer_sha256": digest(a.infer), "confusion_matrix": confusion}
    (a.out_dir / "predictions.txt").write_bytes(raw)
    (a.out_dir / "infer.stderr.log").write_bytes(stderr)
    (a.out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    if a.result_image:
        a.result_image.parent.mkdir(parents=True, exist_ok=True)
        render_result(metrics, a.result_image)
    print(json.dumps(metrics, indent=2))
    return 0 if metrics["passed"] else 2

if __name__ == "__main__":
    sys.exit(main())
