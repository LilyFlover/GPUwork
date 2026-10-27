#!/usr/bin/env python3
"""Create a source-transfer ZIP or a checked submission ZIP; never include datasets/builds."""
import argparse
import json
import pathlib
import stat
import zipfile
from prepare_mnist import digest

ROOT = pathlib.Path(__file__).resolve().parents[1]
FILES = ["CMakeLists.txt", "main.cu", "evaluation.json", "README.md", "REPORT.md",
         "requirements.txt", ".gitignore"]
DIRS = ["scripts", "tests"]

def collect(root, source_only):
    paths = [root / name for name in FILES]
    for dirname in DIRS:
        base = root / dirname
        if base.is_symlink():
            raise ValueError(f"symlink forbidden: {base}")
        paths += [p for p in base.rglob("*") if p.suffix in (".py", ".h", ".md")]
    if not source_only:
        paths += [root / "result.png", root / "model/model.bin", root / "model/training.csv",
                  root / "model/training_config.json", root / "runs/full/metrics.json",
                  root / "runs/full/predictions.txt", root / "runs/full/infer.stderr.log"]
    result = []
    for p in paths:
        if p.is_symlink():
            raise ValueError(f"symlink forbidden: {p}")
        # Check every ancestor under root as well, so symlinked model/runs cannot enter.
        q = p
        while q != root:
            if q.is_symlink():
                raise ValueError(f"symlink forbidden: {q}")
            q = q.parent
        if not p.is_file():
            raise ValueError(f"missing required file: {p}")
        if "__pycache__" in p.parts:
            continue
        result.append(p)
    return sorted(set(result))

def check_evidence(root):
    m = json.loads((root / "runs/full/metrics.json").read_text(encoding="utf-8"))
    if m.get("N") != 10000 or not m.get("official_test_verified") or not m.get("passed") or m.get("accuracy", 0) < .96:
        raise ValueError("submission requires a real verified 10000-sample evaluation >=96%")
    if digest(root / "model/model.bin") != m["model_sha256"]:
        raise ValueError("model changed since evaluation")
    from evaluate import parse_predictions
    parse_predictions((root / "runs/full/predictions.txt").read_bytes(), 10000)
    data = (root / "result.png").read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("result.png is not a PNG")
    config = json.loads((root / "evaluation.json").read_text(encoding="utf-8"))
    if config != {"mode": "image", "image_origin": "archive", "result_image": "result.png"}:
        raise ValueError("evaluation.json mismatch")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-only", action="store_true", help="transferable source only; NOT a final submission")
    p.add_argument("--output", type=pathlib.Path, required=True)
    a = p.parse_args()
    if not a.source_only:
        check_evidence(ROOT)
    files = collect(ROOT, a.source_only)
    if sum(p.stat().st_size for p in files) > 300_000_000:
        raise ValueError("uncompressed package exceeds 300MB")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = a.output.with_suffix(a.output.suffix + ".tmp")
    try:
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for path in files:
                z.write(path, path.relative_to(ROOT).as_posix())
        if temporary.stat().st_size > 100_000_000:
            raise ValueError("compressed package exceeds 100MB")
        with zipfile.ZipFile(temporary) as z:
            if z.testzip() is not None:
                raise ValueError("archive CRC verification failed")
            for info in z.infolist():
                if stat.S_ISLNK(info.external_attr >> 16):
                    raise ValueError("archive contains a symlink")
                if pathlib.PurePosixPath(info.filename).name.lower() == "dockerfile":
                    raise ValueError("archive contains Dockerfile")
        temporary.replace(a.output)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"{'SOURCE ONLY (not final submission)' if a.source_only else 'SUBMISSION'}: "
          f"{a.output}, {a.output.stat().st_size} bytes, {len(files)} files")
if __name__ == "__main__":
    main()
