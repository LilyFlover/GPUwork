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
         "requirements.txt", ".gitignore", "optimized_infer.cuh", "inference_config.h", "v0/main.cu", "FINAL_VALIDATION.md", "COURSE_REQUIREMENTS.md"]
DIRS = ["scripts", "tests"]

def archive_name(path, root, source_only):
    name = path.relative_to(root).as_posix()
    return 'result.png' if not source_only and name == 'result_final.png' else name

def collect(root, source_only):
    paths = [root / name for name in FILES]
    for dirname in DIRS:
        base = root / dirname
        if base.is_symlink():
            raise ValueError(f"symlink forbidden: {base}")
        paths += [p for p in base.rglob("*") if p.suffix in (".py", ".h", ".md")]
    if not source_only:
        paths += [root / "result_final.png", root / "model/model.bin", root / "runs/final/metrics.json",
                  root / "runs/final/predictions.txt", root / "runs/final/infer.stderr.log", root / "runs/final/acceptance.json"]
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
    from evaluate import final_lines, measurement_id, parse_predictions
    from PIL import Image
    m = json.loads((root / 'runs/final/metrics.json').read_text())
    accepted = json.loads((root / 'runs/final/acceptance.json').read_text())
    final_lines(m)
    if not all(accepted.get(k) is True for k in ('complete', 'ctest_passed', 'identical_to_v0')):
        raise ValueError('final acceptance checks are incomplete')
    for path, expected in accepted['source_sha256'].items():
        if pathlib.PurePosixPath(path).is_absolute() or '..' in pathlib.PurePosixPath(path).parts:
            raise ValueError('invalid source path')
        if digest(root / path) != expected:
            raise ValueError('source changed since final evaluation: ' + path)
    if digest(root / 'inference_config.h') != accepted['config_sha256']:
        raise ValueError('default configuration changed')
    if (m['backend'], m['batch']) != (accepted['selected']['backend'], accepted['selected']['batch']):
        raise ValueError('final metrics/default selection mismatch')
    if not m['timing_protocol']['config_from_header'] or m['test_time']['metric'] != 'h2d_forward_d2h_ms':
        raise ValueError('final executable defaults and timing were not verified')
    if digest(root / 'model/model.bin') != m['model_sha256'] or m['model_sha256'] != accepted['model_sha256']:
        raise ValueError('model changed since evaluation')
    if digest(root / 'result.png') != accepted['original_result_sha256']:
        raise ValueError('original result.png changed')
    if digest(root / 'runs/full/metrics.json') != accepted['original_metrics_sha256']:
        raise ValueError('original full metrics changed')
    prediction_path = root / 'runs/final/predictions.txt'
    parse_predictions(prediction_path.read_bytes(), 10000)
    if digest(prediction_path) != m['predictions_sha256']:
        raise ValueError('predictions changed since evaluation')
    image_path = root / 'result_final.png'
    if digest(image_path) != m['result_image_sha256']:
        raise ValueError('final image changed since evaluation')
    if image_path.stat().st_size > 4_000_000:
        raise ValueError('final image exceeds 4MB')
    with Image.open(image_path) as image:
        if image.format != 'PNG' or image.width * image.height > 16_000_000:
            raise ValueError('invalid final image format/dimensions')
        if image.info.get('measurement_id') != measurement_id(m):
            raise ValueError('final image does not match measured metrics')
        image.verify()
    config = json.loads((root / 'evaluation.json').read_text())
    if config != {'mode': 'image', 'image_origin': 'archive', 'result_image': 'result.png'}:
        raise ValueError('evaluation.json mismatch')
    return m, accepted

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-only", action="store_true", help="transferable source only; NOT a final submission")
    p.add_argument("--output", type=pathlib.Path, required=True)
    a = p.parse_args()
    target = a.output.resolve()
    for protected in ('model', 'data', 'baselines', 'runs/full'):
        if (ROOT / protected).resolve() in target.parents:
            raise ValueError('output would overwrite a protected artifact directory')
    if target in ((ROOT / 'result.png').resolve(), (ROOT / 'result_final.png').resolve()):
        raise ValueError('output would overwrite a protected result image')
    if not a.source_only:
        m, acceptance = check_evidence(ROOT)
    files = collect(ROOT, a.source_only)
    if not a.source_only:
        evidence = pathlib.PurePosixPath(acceptance['evidence_run'])
        if evidence.is_absolute() or '..' in evidence.parts:
            raise ValueError('invalid evidence directory')
        files += [p for p in (ROOT / evidence).rglob('*') if p.is_file() and p.suffix in ('.json', '.txt', '.log', '.csv')]
        files += [p for p in (ROOT / 'model').iterdir() if p.name in ('training.csv', 'training_config.json') and p.is_file()]
        for path in files:
            q = path
            while q != ROOT:
                if q.is_symlink():
                    raise ValueError('symlink forbidden: ' + str(q))
                q = q.parent
        if a.output.exists():
            raise ValueError('refusing to overwrite existing submission')
    if sum(p.stat().st_size for p in files) > 300_000_000:
        raise ValueError("uncompressed package exceeds 300MB")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = a.output.with_suffix(a.output.suffix + ".tmp")
    try:
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for path in files:
                name = archive_name(path, ROOT, a.source_only)
                z.write(path, name)
            if not a.source_only:
                report = ('Final measured evaluation\n'
                          + f"Test Accuracy: {m['accuracy'] * 100:.2f}%\n"
                          + f"Test Time: {m['test_time']['value_ms']:.3f} ms\n"
                          + m['test_time']['definition'] + '\n'
                          + 'Teacher did not specify the timing scope in the supplied interface.\n\n'
                          + (ROOT / 'REPORT.md').read_text())
                z.writestr('report', report)
        if temporary.stat().st_size > 100_000_000:
            raise ValueError("compressed package exceeds 100MB")
        with zipfile.ZipFile(temporary) as z:
            if sum(info.file_size for info in z.infolist()) > 300_000_000:
                raise ValueError('actual archive contents exceed 300MB')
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
