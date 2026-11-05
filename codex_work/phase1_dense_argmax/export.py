#!/usr/bin/env python3
"""Export an additive source-only bundle; never include model/data/build/runs."""
import argparse
import difflib
import hashlib
import json
import pathlib
import zipfile

EXP = pathlib.Path(__file__).resolve().parent
PREFIX = 'codex_work/phase1_dense_argmax/'
FILES = ('.gitignore', 'CMakeLists.txt', 'main.cu', 'dense_argmax.cuh', 'tests.cuh',
         'run_experiment.py', 'statistics_tools.py', 'test_phase1.py', 'export.py',
         'SOURCE_BASELINE.json', 'README.md', 'DESIGN.md', 'VALIDATION.md',
         'baseline/main.cu', 'baseline/optimized_infer.cuh', 'baseline/inference_config.h',
         'baseline/tests/cuda_checks.h')

def source_bundle(destination):
    destination = pathlib.Path(destination)
    if destination.exists():
        raise ValueError('refusing to overwrite an existing bundle')
    pins = json.loads((EXP / 'SOURCE_BASELINE.json').read_text())
    for name, expected in pins['baseline_files'].items():
        if hashlib.sha256((EXP / 'baseline' / name).read_bytes()).hexdigest() != expected:
            raise ValueError('frozen baseline mismatch: ' + name)
    payload = {}
    patch = []
    for name in FILES:
        p = EXP / name
        if p.is_symlink() or not p.is_file():
            raise ValueError('missing source or symlink: ' + name)
        raw = p.read_bytes(); payload[PREFIX + name] = raw
        target = PREFIX + name
        patch.append('diff --git a/' + target + ' b/' + target + '\nnew file mode 100644\n')
        patch.extend(difflib.unified_diff([], raw.decode('utf-8').splitlines(keepends=True),
                                         fromfile='/dev/null', tofile='b/' + target))
    payload[PREFIX + 'changes.patch'] = ''.join(patch).encode()
    mapping = {name: name for name in sorted(payload)}
    payload[PREFIX + 'FILE_MAP.json'] = (json.dumps(mapping, indent=2) + '\n').encode()
    hashes = {name: hashlib.sha256(raw).hexdigest() for name, raw in payload.items()}
    payload[PREFIX + 'SOURCE_SHA256SUMS'] = ''.join(h + '  ' + name + '\n' for name, h in sorted(hashes.items())).encode()
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + '.tmp')
    if temporary.exists():
        raise ValueError('temporary archive already exists')
    try:
        with zipfile.ZipFile(temporary, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for name, raw in payload.items():
                z.writestr(name, raw)
        with zipfile.ZipFile(temporary) as z:
            if z.testzip() is not None:
                raise ValueError('CRC check failed')
        if temporary.stat().st_size > 32 * 1024 * 1024:
            raise ValueError('source bundle exceeds 32 MiB')
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    return {'file': str(destination), 'bytes': destination.stat().st_size,
            'sha256': hashlib.sha256(destination.read_bytes()).hexdigest(),
            'files': len(payload), 'contains_model_data_build_or_results': False}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=pathlib.Path, default=EXP / 'output/phase1-dense-argmax-source.zip')
    a = p.parse_args()
    # Source export must not be redirected over any project source/asset/result.
    if a.output.resolve().suffix.lower() != '.zip':
        p.error('use a new .zip path')
    print(json.dumps(source_bundle(a.output), indent=2))

if __name__ == '__main__':
    main()
