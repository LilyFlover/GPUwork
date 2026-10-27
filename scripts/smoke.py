#!/usr/bin/env python3
"""GPU interface smoke tests on a real small subset of the MNIST training split."""
import argparse
import csv
import math
import os
import pathlib
import subprocess
import tempfile
from evaluate import parse_predictions, run_infer

def check(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--build-dir", type=pathlib.Path, default=pathlib.Path("build"))
    p.add_argument("--data-dir", type=pathlib.Path, default=pathlib.Path("data"))
    a = p.parse_args()
    train, infer = (a.build_dir / "train").resolve(), (a.build_dir / "infer").resolve()
    source = a.data_dir / "train_images.f32"
    label_source = a.data_dir / "train_labels.i32"
    with tempfile.TemporaryDirectory(prefix="mnist-smoke-") as tmp:
        tmp = pathlib.Path(tmp)
        images, labels, model = tmp / "small.f32", tmp / "small.i32", tmp / "model"
        with source.open("rb") as f:
            raw = f.read(64 * 784 * 4)
        with label_source.open("rb") as f:
            label_raw = f.read(64 * 4)
        check(len(raw) == 64 * 784 * 4 and len(label_raw) == 64 * 4, "training data too short")
        images.write_bytes(raw); labels.write_bytes(label_raw)
        env = os.environ.copy()
        env.update(CNN_EPOCHS="10", CNN_BATCH="32", CNN_LR="0.001", CNN_SEED="42")
        r = subprocess.run([str(train), str(images), str(labels), "64", "1", "28", "28", "10", str(model)],
                           env=env, capture_output=True)
        check(r.returncode == 0, r.stderr.decode(errors="replace"))
        check(r.stdout == b"", "train unexpectedly wrote stdout")
        rows = list(csv.DictReader((model / "training.csv").open()))
        first, last = float(rows[0]["loss"]), float(rows[-1]["loss"])
        check(math.isfinite(last) and last < first, f"loss did not decrease: {first} -> {last}")
        reference, _, _, _, _ = run_infer(infer, images, model, 64, 32)
        for n in (1, 3, 33, 64):
            subset = tmp / f"n{n}.f32"; subset.write_bytes(raw[:n * 784 * 4])
            pred, _, _, _, _ = run_infer(infer, subset, model, n, 7)
            check(pred == reference[:n], "predictions depend on batch partition")
        infer_env = os.environ.copy(); infer_env["COURSE_MODEL_DIR"] = str(model)
        short = tmp / "truncated.f32"; short.write_bytes(raw[:-1])
        r = subprocess.run([str(infer), str(short), "64", "1", "28", "28", "10"],
                           env=infer_env, capture_output=True)
        check(r.returncode != 0 and r.stdout == b"", "truncated input not rejected cleanly")
        model_file = model / "model.bin"
        damaged = bytearray(model_file.read_bytes()); damaged[-1] ^= 1; model_file.write_bytes(damaged)
        r = subprocess.run([str(infer), str(images), "64", "1", "28", "28", "10"],
                           env=infer_env, capture_output=True)
        check(r.returncode != 0 and r.stdout == b"", "corrupt model not rejected cleanly")
        print(f"GPU smoke passed: real training subset loss {first:.6f} -> {last:.6f}; N=1,3,33,64; reload/batch checks")
if __name__ == "__main__":
    main()
