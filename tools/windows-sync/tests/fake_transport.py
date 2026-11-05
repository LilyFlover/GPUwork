"""Child-process SSH/SCP fixtures. All paths map into one temporary fake GPU.

No ssh/scp/network executable is ever invoked. On Windows this virtual POSIX
mapping exercises the same remote dispatch/ZIP code using local NTFS paths;
Linux-specific realpath tests are separate and explicitly skipped on Windows.
"""
import contextlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import sys
import time

mode, config_path, *arguments = sys.argv[1:]
config = json.loads(Path(config_path).read_text(encoding='utf-8'))
root = Path(config['root']).resolve()
with (root / 'calls.jsonl').open('a', encoding='utf-8') as f:
    f.write(json.dumps({'kind': mode}) + '\n')


def physical(value):
    # Physical paths appear only inside helper validation after normalization.
    candidate = Path(value)
    if candidate.is_absolute() and (candidate == root or root in candidate.parents):
        return candidate
    if not re.fullmatch(r'/[A-Za-z0-9._/-]+', value) or '..' in value.split('/'):
        raise ValueError('invalid_mock_remote_path')
    return root.joinpath(*PurePosixPath(value).parts[1:])


if mode == 'ssh':
    payload = json.load(sys.stdin)
    req = payload['request']
    with (root / 'requests.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps({'action': req['action']}) + '\n')
    if config.get('ssh_failure') == req['action']:
        print('Permission denied: SYNTHETIC_SECRET_MUST_NOT_BE_LOGGED', file=sys.stderr)
        sys.exit(255)
    if config.get('banner'):
        print('Fixture banner\n12345')
    ns = {'__name__': 'fake_remote_import'}
    exec(compile(payload['helper'], '<actual-remote-helper>', 'exec'), ns)
    ns['linux_path'] = physical
    original = ns['dispatch']

    def dispatch(request):
        request = dict(request)
        if request.get('expected_root'):
            request['expected_root'] = str(physical(request['expected_root']))
        result = original(request)
        if request['action'] == 'setup':
            result['root'] = '/' + Path(result['root']).relative_to(root).as_posix()
        return result
    ns['dispatch'] = dispatch
    if config.get('bad_request_id'):
        req['request_id'] = 'incorrect'
    with contextlib.redirect_stdout(io.StringIO()) as capture:
        code = ns['main'](req)
    print(capture.getvalue(), end='')
    if config.get('disconnect_after') == req['action']:
        code = 255
    sys.exit(code)

source, destination = arguments[-2:]
if source.startswith('fixture:'):
    direction = 'download'
    source_path = physical(source[len('fixture:'):])
    destination_path = Path(destination)
else:
    direction = 'upload'
    if not destination.startswith('fixture:'):
        raise ValueError('mock_target_required')
    source_path = Path(source)
    destination_path = physical(destination[len('fixture:'):])
behavior = config.get('behavior', 'complete')
if destination_path.name == 'manifest.json.partial':
    behavior = config.get('manifest_behavior', behavior)
code = config.get('scp_exit', 0)
if behavior != 'missing':
    data = source_path.read_bytes()
    if behavior in ('truncated', 'disconnect'):
        data = data[:len(data) // 2]
    elif behavior == 'corrupt':
        data = bytes([data[0] ^ 1]) + data[1:]
    destination_path.write_bytes(data)
if behavior == 'disconnect':
    code = 255
if behavior == 'timeout_complete':
    time.sleep(30)
if code:
    print('Connection closed: SYNTHETIC_SECRET_MUST_NOT_BE_LOGGED', file=sys.stderr)
if config.get('mutate_remote_after_download') and direction == 'download':
    source_path.write_bytes(source_path.read_bytes() + b'changed')
sys.exit(code)
