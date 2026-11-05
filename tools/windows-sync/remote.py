"""Self-contained Python 3.10+ helper, sent over SSH stdin; never installed.

Only a newly reserved operation directory is writable. The fixed H20 original
project remains protected even when --remote-project is overridden.
"""
import hashlib
import json
import os
import re
import shutil
import stat
import zipfile
from pathlib import Path, PurePosixPath

SCHEMA = 2
PREFIX = 'GPU_SYNC_V2 '
PROTECTED = '/gemini/code/gpu-hw1'
MAX_ZIP = 100 * 1024 * 1024
MAX_EXPANDED = 300 * 1024 * 1024
MAX_FILES = 10000
REQUIRED = {'CMakeLists.txt', 'main.cu', 'optimized_infer.cuh', 'inference_config.h'}
ROOT_FILES = REQUIRED | {
    'COURSE_REQUIREMENTS.md', 'FINAL_VALIDATION.md', 'README.md', 'REPORT.md',
    'requirements.txt', 'evaluation.json', '.gitignore',
}
SOURCE_PREFIXES = ('scripts/', 'tests/', 'v0/', 'baselines/',
                   'snapshots/pre_optimization/', 'codex_work/phase_a_review/')
EXTENSIONS = {'.py', '.cu', '.cuh', '.h', '.hpp', '.cpp', '.cc', '.cmake',
              '.txt', '.md', '.json', '.yml', '.yaml', '.sh', '.ps1', '.bat', '.sum'}
# Referenced by CODE_REVIEW.md: allow this exact inventory, not every TSV.
INVENTORY = 'codex_work/phase_a_review/HANDOFF_FILES.tsv'


class GuardError(Exception):
    pass


def require(condition, code):
    if not condition:
        raise GuardError(code)


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def relative(name):
    require(isinstance(name, str) and bool(name), 'invalid_entry_path')
    require(not any(ord(c) < 32 for c in name) and '\\' not in name
            and ':' not in name, 'invalid_entry_path')
    parts = name.split('/')
    require(not name.startswith('/') and all(p not in ('', '.', '..') for p in parts),
            'invalid_entry_path')
    reserved = {'CON', 'PRN', 'AUX', 'NUL'} | {f'{p}{i}' for p in ('COM', 'LPT') for i in range(1, 10)}
    require(all(not p.endswith((' ', '.')) and not any(c in p for c in '<>"|?*')
                and p.split('.')[0].upper() not in reserved for p in parts), 'invalid_entry_path')
    return name


def allowed(name):
    relative(name)
    if name.startswith(('tools/', '.github/')):
        return False
    if re.search(r'(^|/)(build[^/]*|runs|model|\.git|__pycache__|\.venv|venv)(/|$)', name, re.I):
        return False
    if re.search(r'(secret|credential|token|password|\.env)', name, re.I):
        return False
    if name in ROOT_FILES or name in ('data/manifest.json', INVENTORY):
        return True
    p = PurePosixPath(name)
    return name.startswith(SOURCE_PREFIXES) and (p.suffix.lower() in EXTENSIONS or p.name == 'SHA256SUMS')


def file_info(path):
    path = Path(path)
    require(not path.is_symlink() and path.is_file(), 'file_missing_or_link')
    before = path.stat()
    sha = digest(path)
    after = path.stat()
    require((before.st_size, before.st_mtime_ns, before.st_ino) ==
            (after.st_size, after.st_mtime_ns, after.st_ino), 'file_changed')
    return {'size': after.st_size, 'sha256': sha}


def matches(path, expected):
    actual = file_info(path)
    require(actual == expected, 'file_integrity_mismatch')
    return actual


def exclusive_json(path, value):
    with open(path, 'x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, ensure_ascii=False, sort_keys=True, indent=2)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())


def check_manifest(m):
    require(isinstance(m, dict) and m.get('schema') == SCHEMA and m.get('kind') == 'source', 'manifest_schema')
    require(m.get('repository') == 'LilyFlover/GPUwork' and
            re.fullmatch(r'[0-9a-f]{40}', m.get('commit', '')) is not None, 'manifest_commit')
    files = m.get('files')
    require(isinstance(files, list) and 0 < len(files) <= MAX_FILES, 'manifest_files')
    paths = []
    for item in files:
        require(isinstance(item, dict), 'manifest_entry')
        name = relative(item.get('path'))
        require(allowed(name), 'entry_not_allowed')
        require(type(item.get('size')) is int and 0 <= item['size'] <= MAX_EXPANDED and
                re.fullmatch(r'[0-9a-f]{64}', item.get('sha256', '')) is not None, 'manifest_entry')
        paths.append(name)
    require(len(set(p.casefold() for p in paths)) == len(paths), 'duplicate_entry')
    require(REQUIRED <= set(paths), 'missing_required_source')
    require(sum(i['size'] for i in files) <= MAX_EXPANDED, 'expanded_limit')
    require(isinstance(m.get('zip'), dict) and type(m['zip'].get('size')) is int and
            0 < m['zip']['size'] <= MAX_ZIP and
            re.fullmatch(r'[0-9a-f]{64}', m['zip'].get('sha256', '')) is not None, 'manifest_zip')
    return {i['path']: i for i in files}


def check_zip(path, manifest=None):
    """Read every payload (including CRC) before any extraction."""
    require(Path(path).stat().st_size <= MAX_ZIP, 'zip_limit')
    expected = check_manifest(manifest) if manifest is not None else None
    found, folded, total = {}, set(), 0
    with zipfile.ZipFile(path) as z:
        require(0 < len(z.infolist()) <= MAX_FILES, 'zip_entry_limit')
        for item in z.infolist():
            require(item.orig_filename == item.filename, 'ambiguous_entry_name')
            name = relative(item.filename[:-1] if item.is_dir() else item.filename)
            require(name.casefold() not in folded, 'duplicate_entry')
            folded.add(name.casefold())
            mode = stat.S_IFMT(item.external_attr >> 16)
            require(mode in (0, stat.S_IFREG, stat.S_IFDIR) and
                    not (item.flag_bits & 1), 'zip_link_or_encrypted')
            if item.is_dir():
                require(expected is None and mode in (0, stat.S_IFDIR), 'unexpected_directory')
                continue
            require(mode != stat.S_IFDIR, 'zip_invalid_mode')
            total += item.file_size
            require(total <= MAX_EXPANDED, 'expanded_limit')
            h, size = hashlib.sha256(), 0
            with z.open(item) as f:
                for block in iter(lambda: f.read(1024 * 1024), b''):
                    size += len(block)
                    require(size <= item.file_size and size <= MAX_EXPANDED, 'entry_limit')
                    h.update(block)
            require(size == item.file_size, 'entry_size')
            found[name] = {'size': size, 'sha256': h.hexdigest()}
        require(bool(found), 'empty_archive')
        if expected is not None:
            require(set(found) == set(expected), 'entry_set_mismatch')
            for name, actual in found.items():
                require(actual == {k: expected[name][k] for k in ('size', 'sha256')}, 'entry_integrity_mismatch')
    file_paths = {p.casefold() for p in found}
    for name in file_paths:
        parts = name.split('/')
        require(not any('/'.join(parts[:i]) in file_paths for i in range(1, len(parts))),
                'entry_parent_collision')
    return found


def linux_path(value):
    require(isinstance(value, str) and re.fullmatch(r'/[A-Za-z0-9._/-]+', value)
            is not None and '..' not in value.split('/'), 'invalid_remote_path')
    return Path(value)


def inside(child, parent):
    return child == parent or parent in child.parents


def operation(req, create=False):
    project = linux_path(req['project']).resolve(strict=True)
    require(project.is_dir(), 'project_missing')
    protected = linux_path(PROTECTED).resolve()
    staging = linux_path(req['staging']).resolve()
    linux_path(str(staging))
    require(not any(inside(staging, p) for p in (project, protected)), 'protected_project')
    op_id = req['operation_id']
    require(re.fullmatch(r'op-[a-z0-9-]{10,80}', op_id) is not None, 'operation_id')
    if create:
        staging.mkdir(parents=True, exist_ok=True)
    root = staging / op_id
    if create:
        root.mkdir(mode=0o700)
        exclusive_json(root / 'RECEIVING.json', {'schema': SCHEMA, 'operation_id': op_id})
    require(not root.is_symlink() and root.is_dir() and root.resolve() == root, 'operation_path_changed')
    if req.get('expected_root'):
        require(str(root) == req['expected_root'], 'operation_path_changed')
    require(not any(inside(root, p) for p in (project, protected)), 'protected_project')
    return root


def publish(source, destination):
    # No-clobber, same filesystem. Keep partial files as transfer evidence.
    require(not Path(source).is_symlink(), 'file_missing_or_link')
    os.link(source, destination)


def dispatch(req):
    action = req['action']
    if action == 'probe':
        return file_info(linux_path(req['path']))
    root = operation(req, create=(action == 'setup'))
    if action == 'setup':
        return {'operation_id': req['operation_id'], 'root': str(root)}
    if action == 'probe_upload':
        require(req['name'] in ('source.zip.partial', 'manifest.json.partial'), 'upload_name')
        return file_info(root / req['name'])
    require(action == 'finish', 'unknown_action')
    with open(root / 'FINISH.lock', 'x'):
        pass
    zip_path, manifest_path = root / 'source.zip.partial', root / 'manifest.json.partial'
    matches(zip_path, req['zip'])
    matches(manifest_path, req['manifest'])
    require(manifest_path.stat().st_size <= 8 * 1024 * 1024, 'manifest_limit')
    with manifest_path.open(encoding='utf-8') as f:
        manifest = json.load(f)
    require(manifest.get('operation_id') == req['operation_id'] and
            manifest.get('zip') == req['zip'], 'manifest_operation')
    expected = check_zip(zip_path, manifest)
    stage = root / 'source.partial'
    stage.mkdir()
    with zipfile.ZipFile(zip_path) as z:
        for name in expected:
            destination = stage.joinpath(*name.split('/'))
            destination.parent.mkdir(parents=True, exist_ok=True)
            with z.open(name) as src, destination.open('xb') as dst:
                shutil.copyfileobj(src, dst)
            # Preserve executable source scripts; never restore setuid/setgid.
            os.chmod(destination, 0o755 if (z.getinfo(name).external_attr >> 16) & 0o100 else 0o644)
    actual = {}
    for path in stage.rglob('*'):
        require(not path.is_symlink(), 'extracted_link')
        if path.is_file():
            actual[path.relative_to(stage).as_posix()] = file_info(path)
    require(actual == expected, 'extracted_integrity_mismatch')
    matches(zip_path, req['zip'])
    matches(manifest_path, req['manifest'])
    require(not (root / 'source').exists(), 'destination_exists')
    stage.rename(root / 'source')
    publish(zip_path, root / 'source.zip')
    publish(manifest_path, root / 'manifest.json')
    result = {'schema': SCHEMA, 'operation_id': req['operation_id'], 'state': 'complete',
              'commit': manifest['commit'], 'zip': req['zip'],
              'manifest': req['manifest'], 'file_count': len(actual)}
    exclusive_json(root / 'COMPLETE.json', result)
    return result


def main(req):
    response = {'schema': SCHEMA, 'request_id': req.get('request_id')}
    try:
        response.update(ok=True, result=dispatch(req))
    except Exception as exc:
        response.update(ok=False, error=str(exc) if isinstance(exc, GuardError) else type(exc).__name__)
    print(PREFIX + json.dumps(response, sort_keys=True))
    return 0 if response['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main(REQUEST))
