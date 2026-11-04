#!/usr/bin/env python3
"""Make a write-once source/model/result backup BEFORE updating the H20 checkout."""
import argparse
import datetime
import hashlib
import json
import pathlib
import shutil
import subprocess

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def preserve(root, destination, allow_missing=False):
    root, destination = root.resolve(), destination.resolve()
    essential = ['model/model.bin', 'result.png', 'runs/full/metrics.json']
    manifest_path = destination / 'backup.json'
    if destination.exists():
        if not manifest_path.is_file():
            raise ValueError('backup directory already exists without a manifest; choose another destination')
        manifest = json.loads(manifest_path.read_text())
        for name, expected in manifest['files'].items():
            if sha(destination / name) != expected:
                raise ValueError('existing backup damaged: ' + name)
        if not allow_missing and manifest['missing']:
            raise ValueError('existing backup is incomplete; make a fresh backup on H20')
        for name in essential:
            key = 'artifacts/' + name
            if key in manifest['files'] and (root / name).exists() and sha(root / name) != manifest['files'][key]:
                raise ValueError('current artifact differs from V0: ' + name)
        return manifest
    missing = [name for name in essential if not (root / name).is_file()]
    if missing and not allow_missing:
        raise ValueError('required V0 files absent: ' + ', '.join(missing))
    destination.mkdir(parents=True)
    files = {}
    def copy(source, relative):
        if source.is_symlink() or any(p.is_symlink() for p in source.parents if p != root.parent):
            raise ValueError('refusing symlink in V0 backup: ' + str(source))
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        files[relative.as_posix()] = sha(target)
    try:
        top = pathlib.Path(subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, stderr=subprocess.DEVNULL).decode().strip()).resolve()
        if top != root:
            raise ValueError('root is not a repository top-level')
        names = subprocess.check_output(['git', 'ls-files', '-z'], cwd=root, stderr=subprocess.DEVNULL).decode().split('\0')
    except (OSError, subprocess.CalledProcessError, ValueError):
        names = [p.name for p in root.iterdir() if p.is_file() and p.suffix in ('.cu', '.cuh', '.h', '.txt', '.md', '.json')]
        for folder in ('scripts', 'tests', 'v0'):
            names += [p.relative_to(root).as_posix() for p in (root / folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    for name in names:
        if not name or pathlib.PurePosixPath(name).parts[0] in ('data', 'build', 'model', 'runs', 'work', 'output', 'baselines'):
            continue
        source = root / name
        if source.is_file() and name not in ('result.png', 'result_final.png'):
            copy(source, pathlib.Path('source') / name)
    for name in ('model/model.bin', 'model/training.csv', 'model/training_config.json', 'result.png', 'build/infer'):
        if (root / name).is_file():
            copy(root / name, pathlib.Path('artifacts') / name)
    for source in (root / 'runs/full').rglob('*'):
        if source.is_file():
            copy(source, pathlib.Path('artifacts') / source.relative_to(root))
    manifest = {'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                'files': files, 'missing': missing, 'complete': not missing}
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=pathlib.Path, default=pathlib.Path.cwd())
    p.add_argument('--destination', type=pathlib.Path)
    p.add_argument('--allow-missing', action='store_true', help='source-only cloud backup; cannot stand in for H20 artifact backup')
    a = p.parse_args()
    dest = a.destination or a.root / 'baselines/v0'
    manifest = preserve(a.root, dest, a.allow_missing)
    print(json.dumps({'backup': str(dest), 'complete': manifest['complete'], 'missing': manifest['missing']}, indent=2))

if __name__ == '__main__':
    main()
