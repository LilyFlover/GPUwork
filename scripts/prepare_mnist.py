#!/usr/bin/env python3
"""Download hash-verified official MNIST gzip files, or convert an offline copy.
Only Python's standard library is required (also works on Windows).
"""
import argparse
import array
import gzip
import hashlib
import json
import pathlib
import struct
import sys
import urllib.request

FILES = {
    "train-images-idx3-ubyte.gz": "f68b3c2dcbeaaa9fbdd348bbdeb94873",
    "train-labels-idx1-ubyte.gz": "d53e105ee54ea40749a09fcbcd1e9432",
    "t10k-images-idx3-ubyte.gz": "9fb629c4189551a2d022fa330f9573f3",
    "t10k-labels-idx1-ubyte.gz": "ec29112dd5afa0611ce80d1b7f02629c",
}
BASE = "https://storage.googleapis.com/cvdf-datasets/mnist/"

def digest(path, algorithm="sha256"):
    h = hashlib.new(algorithm)
    with open(path, "rb") as f:
        for part in iter(lambda: f.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()

def verified_files(raw_dir, offline):
    raw_dir.mkdir(parents=True, exist_ok=True)
    for name, expected in FILES.items():
        path = raw_dir / name
        if not path.exists():
            if offline:
                raise ValueError(f"missing offline file: {path}")
            tmp = path.with_suffix(".download")
            try:
                with urllib.request.urlopen(BASE + name, timeout=120) as src, open(tmp, "wb") as out:
                    while True:
                        part = src.read(1024 * 1024)
                        if not part:
                            break
                        out.write(part)
                if digest(tmp, "md5") != expected:
                    raise ValueError(f"download MD5 mismatch: {name}")
                tmp.replace(path)
            finally:
                tmp.unlink(missing_ok=True)
        if digest(path, "md5") != expected:
            raise ValueError(f"official MNIST MD5 mismatch: {path}; do not use this file")

def convert(raw_dir, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = {"source": BASE, "format": "little-endian float32 NCHW [0,1], int32 labels", "splits": {}}
    for split, prefix, count in (("train", "train", 60000), ("test", "t10k", 10000)):
        with gzip.open(raw_dir / f"{prefix}-images-idx3-ubyte.gz", "rb") as f:
            data = f.read()
        if len(data) < 16 or struct.unpack(">4I", data[:16]) != (2051, count, 28, 28):
            raise ValueError(f"invalid {split} IDX image header")
        if len(data) != 16 + count * 784:
            raise ValueError(f"invalid {split} IDX image length")
        with gzip.open(raw_dir / f"{prefix}-labels-idx1-ubyte.gz", "rb") as f:
            label_data = f.read()
        if len(label_data) != 8 + count or struct.unpack(">2I", label_data[:8]) != (2049, count):
            raise ValueError(f"invalid {split} IDX label header or length")
        if any(v > 9 for v in label_data[8:]):
            raise ValueError("invalid label")
        image_path, label_path = out_dir / f"{split}_images.f32", out_dir / f"{split}_labels.i32"
        # Chunk conversion avoids a Python list holding 47 million float objects.
        with open(image_path, "wb") as f:
            for start in range(16, len(data), 784 * 256):
                a = array.array("f", (v / 255.0 for v in data[start:start + 784 * 256]))
                if a.itemsize != 4:
                    raise ValueError("float32 unavailable on this platform")
                if sys.byteorder != "little":
                    a.byteswap()
                a.tofile(f)
        labels = array.array("i", (v for v in label_data[8:]))
        if labels.itemsize != 4:
            raise ValueError("int32 unavailable on this platform")
        if sys.byteorder != "little":
            labels.byteswap()
        with open(label_path, "wb") as f:
            labels.tofile(f)
        manifest["splits"][split] = {"N": count, "C": 1, "H": 28, "W": 28, "K": 10,
            "images": image_path.name, "labels": label_path.name,
            "images_sha256": digest(image_path), "labels_sha256": digest(label_path)}
        print(f"{split}: {count} samples -> {image_path}")
    manifest["raw_md5"] = FILES
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw-dir", type=pathlib.Path, default=pathlib.Path("data/raw"))
    p.add_argument("--out-dir", type=pathlib.Path, default=pathlib.Path("data"))
    p.add_argument("--offline", action="store_true")
    a = p.parse_args()
    verified_files(a.raw_dir, a.offline)
    convert(a.raw_dir, a.out_dir)

if __name__ == "__main__":
    main()
