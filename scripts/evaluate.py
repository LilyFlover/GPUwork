#!/usr/bin/env python3
"""Evaluate an actual infer executable and optionally render a true result image."""
import argparse
import array
import datetime
import hashlib
import json
import math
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

def timing_record(stderr, n):
    metrics = []
    for line in stderr.decode(errors='replace').splitlines():
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(item, dict) and item.get('samples') == n and 'h2d_forward_d2h_ms' in item:
            metrics.append(item)
    if len(metrics) != 1:
        raise ValueError('missing/unexpected inference timing record')
    gpu_ms = metrics[0]['h2d_forward_d2h_ms']
    if type(gpu_ms) not in (float, int) or not math.isfinite(gpu_ms) or gpu_ms <= 0:
        raise ValueError('invalid inference timing')
    return metrics[0]

def run_infer(exe, images, model, n, batch, backend=None, use_defaults=False):
    env = os.environ.copy()
    env["COURSE_MODEL_DIR"] = str(model.resolve())
    if use_defaults:
        env.pop('CNN_INFER_BATCH', None)
        env.pop('CNN_BACKEND', None)
    else:
        env['CNN_INFER_BATCH'] = str(batch)
        if backend is not None:
            env['CNN_BACKEND'] = backend
        else:
            env.pop('CNN_BACKEND', None)
    start = time.perf_counter()
    r = subprocess.run([str(exe.resolve()), str(images.resolve()), str(n), "1", "28", "28", "10"],
                       env=env, capture_output=True)
    elapsed = (time.perf_counter() - start) * 1000
    if r.returncode:
        raise RuntimeError(f"infer failed ({r.returncode}): {r.stderr.decode(errors='replace')}")
    predictions = parse_predictions(r.stdout, n)
    gpu_ms = timing_record(r.stderr, n)['h2d_forward_d2h_ms']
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

def measurement_id(metrics):
    keys = ('N', 'correct', 'accuracy', 'backend', 'batch', 'model_sha256', 'images_sha256',
            'labels_sha256', 'infer_sha256', 'predictions_sha256', 'test_time', 'timing_protocol')
    core = {k: metrics[k] for k in keys}
    return hashlib.sha256(json.dumps(core, sort_keys=True, allow_nan=False).encode()).hexdigest()

def final_lines(metrics):
    if (metrics.get('measurement_origin') != 'live_infer_subprocess' or metrics.get('N') != 10000
            or not metrics.get('official_test_verified') or not metrics.get('passed')):
        raise ValueError('final image requires a successful live full official test evaluation')
    accuracy, elapsed = metrics['accuracy'], metrics['test_time']['value_ms']
    if not math.isfinite(accuracy) or accuracy < .96 or accuracy != metrics['correct'] / 10000:
        raise ValueError('inconsistent final accuracy')
    if not math.isfinite(elapsed) or elapsed <= 0 or elapsed != statistics.median(metrics['batch_ms']):
        raise ValueError('inconsistent final time')
    return [f'Test Accuracy: {accuracy * 100:.2f}%', f'Test Time: {elapsed:.3f} ms']

def render_final(metrics, path):
    from PIL import Image, ImageDraw, ImageFont, PngImagePlugin
    path = pathlib.Path(path)
    lines = final_lines(metrics)
    if path.exists():
        raise ValueError('refusing to overwrite existing result image: ' + str(path))
    image = Image.new('RGB', (1000, 260), '#ffffff')
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=43)
    for y, line in zip((48, 150), lines):
        draw.text((48, y), line, fill='#152238', font=font)
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text('measurement_id', measurement_id(metrics))
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, pnginfo=metadata)
    return digest(path)

def evaluate_run(exe, images, labels_path, manifest, model, out_dir, n=10000, batch=512,
                 warmups=1, repeats=5, threshold=.96, backend=None, use_defaults=False):
    if n <= 0 or repeats < 1 or warmups < 0 or not 1 <= batch <= 10000 or not 0 <= threshold <= 1:
        raise ValueError('invalid evaluation settings')
    if images.stat().st_size != n * 784 * 4:
        raise ValueError('image file size mismatch')
    for name in ('metrics.json', 'predictions.txt', 'infer.stderr.log'):
        if (out_dir / name).exists():
            raise ValueError('refusing to overwrite evaluation: ' + str(out_dir))
    labels = read_labels(labels_path, n)
    official = verify_manifest(manifest, images, labels_path, n)
    out_dir.mkdir(parents=True, exist_ok=True)
    model_hash, exe_hash = digest(model / 'model.bin'), digest(exe)
    timings, processes, records, expected, logs = [], [], [], None, []
    for i in range(warmups + repeats):
        preds, raw, stderr, process_ms, batch_ms = run_infer(exe, images, model, n, batch, backend, use_defaults)
        if expected is not None and preds != expected:
            raise ValueError('predictions changed across repeated inference')
        expected = preds
        record = timing_record(stderr, n)
        if backend is not None and record.get('backend', 'v0') != backend:
            raise ValueError('executed backend differs from requested backend')
        if not use_defaults and record['batch'] != min(batch, n):
            raise ValueError('executed batch differs from requested batch')
        logs.append(stderr)
        if i >= warmups:
            timings.append(batch_ms); processes.append(process_ms); records.append(record)
    if digest(model / 'model.bin') != model_hash or digest(exe) != exe_hash:
        raise ValueError('model/executable changed during evaluation')
    actual = records[-1]
    if any((r.get('backend', 'v0'), r['batch']) != (actual.get('backend', 'v0'), actual['batch']) for r in records):
        raise ValueError('inference configuration changed during evaluation')
    correct = sum(x == y for x, y in zip(expected, labels))
    confusion = [[0] * 10 for _ in range(10)]
    for label, pred in zip(labels, expected):
        confusion[label][pred] += 1
    try:
        gpu = subprocess.check_output(['nvidia-smi', '--query-gpu=name,driver_version', '--format=csv,noheader'], text=True).strip().replace('\n', '; ')
    except (OSError, subprocess.CalledProcessError):
        gpu = 'unavailable'
    metrics = {'schema_version': 2, 'measurement_origin': 'live_infer_subprocess',
        'timestamp_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'N': n, 'correct': correct, 'accuracy': correct / n, 'passed': correct / n >= threshold,
        'threshold': threshold, 'official_test_verified': official, 'gpu': actual.get('device_name', gpu),
        'gpu_driver_query': gpu, 'platform': platform.platform(),
        'backend': actual.get('backend', 'v0'), 'batch': actual['batch'], 'repeats': repeats,
        'batch_ms': timings, 'process_ms': processes, 'batch_median_ms': statistics.median(timings),
        'process_median_ms': statistics.median(processes), 'model_sha256': model_hash,
        'images_sha256': digest(images), 'labels_sha256': digest(labels_path), 'infer_sha256': exe_hash,
        'predictions_sha256': hashlib.sha256(raw).hexdigest(), 'confusion_matrix': confusion,
        'test_time': {'value_ms': statistics.median(timings), 'unit': 'ms', 'statistic': 'median',
            'metric': 'h2d_forward_d2h_ms', 'teacher_specified': False,
            'definition': 'CUDA events enclose all N H2D copies, forward/argmax kernels and D2H copies; includes host dispatch gaps',
            'excludes': ['process startup', 'CUDA initialization', 'file I/O', 'model loading',
                         'allocation', 'host staging', 'warmup', 'stdout']},
        'timing_protocol': {'process_warmups': warmups, 'measured_processes': repeats,
            'inner_warmup_samples': actual.get('warmup_samples', min(n, batch)),
            'full_dataset_each_repeat': True, 'sample_order': 'original', 'config_from_header': use_defaults}}
    metrics['measurement_id'] = measurement_id(metrics)
    (out_dir / 'predictions.txt').write_bytes(raw)
    (out_dir / 'infer.stderr.log').write_bytes(b'\n'.join(logs))
    (out_dir / 'metrics.json').write_text(json.dumps(metrics, indent=2, allow_nan=False) + '\n')
    return metrics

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
    p.add_argument('--final-image', type=pathlib.Path)
    p.add_argument('--backend', choices=('v0', 'lean', 'specialized', 'fused'))
    p.add_argument('--use-default-config', action='store_true')
    a = p.parse_args()
    if a.n <= 0 or a.repeats < 1 or a.warmups < 0 or not 1 <= a.batch <= 10000 or not 0 <= a.require_accuracy <= 1:
        p.error("invalid evaluation counts/accuracy/batch")
    metrics = evaluate_run(a.infer, a.images, a.labels, a.manifest, a.model_dir, a.out_dir,
                           a.n, a.batch, a.warmups, a.repeats, a.require_accuracy, a.backend, a.use_default_config)
    if a.result_image:
        if a.result_image.exists():
            raise ValueError('refusing to overwrite existing result image')
        render_result(metrics, a.result_image)
    if a.final_image:
        metrics['result_image_sha256'] = render_final(metrics, a.final_image)
        (a.out_dir / 'metrics.json').write_text(json.dumps(metrics, indent=2) + '\n')
    print(json.dumps(metrics, indent=2))
    return 0 if metrics['passed'] else 2

if __name__ == "__main__":
    sys.exit(main())
