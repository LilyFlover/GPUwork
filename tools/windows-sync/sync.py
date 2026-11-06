"""Windows GPU sync engine. Standard library only, Python >=3.10.

Native diagnostics are captured in memory, never dumped into logs. Persist only
safe error categories, operation IDs, content metadata and return codes.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import uuid
import zipfile
from dataclasses import dataclass
from pathlib import Path

import remote

BOOTSTRAP = ('python3 -c \'import json,sys; p=json.load(sys.stdin); '
             'exec(compile(p["helper"],"<gpu-sync-helper>","exec"),'
             '{"REQUEST":p["request"],"__name__":"__main__"})\'')
REPOSITORIES = {
    'git@github.com:LilyFlover/GPUwork.git', 'https://github.com/LilyFlover/GPUwork.git',
    'https://github.com/LilyFlover/GPUwork',
    'ssh://git@ssh.github.com:443/LilyFlover/GPUwork.git',
}


@dataclass
class Result:
    code: int
    stdout: bytes = b''
    stderr: bytes = b''
    timed_out: bool = False


def category(stderr):
    # No arbitrary host/user/config text is persisted, even in error paths.
    text = stderr.decode('utf-8', errors='replace').lower()
    for needle, code in [('permission denied', 'authentication_or_permission'),
                         ('host key', 'host_key'), ('connection', 'connection'),
                         ('timed out', 'timeout'), ('protocol', 'protocol')]:
        if needle in text:
            return code
    return 'native_error' if text else 'none'


class Runner:
    def run(self, command, *, data=None, env=None, timeout=300):
        kwargs = {'stdin': subprocess.PIPE if data is not None else subprocess.DEVNULL,
                  'stdout': subprocess.PIPE, 'stderr': subprocess.PIPE, 'env': env}
        if os.name == 'nt':
            kwargs['creationflags'] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            kwargs['start_new_session'] = True
        try:
            process = subprocess.Popen(command, **kwargs)
        except OSError:
            return Result(127)
        def stop():
            if os.name == 'nt':
                subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            else:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            if process.poll() is None:
                process.kill()
        try:
            out, err = process.communicate(data, timeout=timeout)
            return Result(process.returncode, out, err)
        except subprocess.TimeoutExpired:
            stop()
            out, err = process.communicate()
            return Result(124, out, err, True)
        except BaseException:
            stop()
            process.communicate()
            raise


def operation_id():
    return 'op-' + datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dt%H%M%Sz') + '-' + uuid.uuid4().hex


def write_json(path, value):
    remote.exclusive_json(path, value)


def update_status(root, value):
    temp = root / ('status-' + uuid.uuid4().hex + '.partial')
    write_json(temp, value)
    os.replace(temp, root / 'STATUS.json')  # only this operation's mutable status


def copy_exclusive(source, dest):
    """Never overwrite; preserve source and failed partial destination."""
    with open(source, 'rb') as src, open(dest, 'xb') as dst:
        shutil.copyfileobj(src, dst)
        dst.flush()
        os.fsync(dst.fileno())
    remote.matches(dest, remote.file_info(source))


def local_directory(workspace, *parts):
    """Refuse junction/symlink redirection of generated artifacts."""
    root = workspace.resolve()
    path = workspace
    for part in parts:
        path = path / part
        remote.require(not path.is_symlink() and path.resolve() == root.joinpath(
            *path.relative_to(workspace).parts), 'local_path_redirected')
        # Path.is_symlink also recognizes ordinary Windows symlinks; Python 3.10
        # lacks is_junction, so the resolve comparison covers junctions too.
    return path


class Sync:
    def __init__(self, args, runner=None, ssh_command=None, scp_command=None):
        self.args = args
        default_repo = Path(__file__).resolve().parents[2]
        self.repo = Path(args.repo).resolve() if args.repo else default_repo
        self.workspace = Path(args.workspace).resolve() if args.workspace else self.repo.parent
        remote.require(not remote.inside(self.workspace, self.repo), 'workspace_inside_repository')
        remote.require(re.fullmatch(r'[A-Za-z0-9_@.][A-Za-z0-9_@.-]*', args.ssh_target)
                       is not None, 'invalid_ssh_target')
        self.runner = runner or Runner()
        self.ssh_command = ssh_command or [args.ssh_exe]
        self.scp_command = scp_command or [args.scp_exe]
        self.op = None
        self.op_id = None
        self.request_base = None
        self.remote_root = None
        self.warnings = 0

    def event(self, value):
        if self.op is not None:
            with (self.op / 'events.jsonl').open('a', encoding='utf-8', newline='\n') as f:
                f.write(json.dumps(value, sort_keys=True) + '\n')
                f.flush()

    def native(self, kind, command, data=None, env=None):
        start = time.perf_counter()
        result = self.runner.run(command, data=data, env=env, timeout=self.args.timeout)
        self.event({'kind': kind, 'exit_code': result.code, 'timed_out': result.timed_out,
                    'duration_ms': round((time.perf_counter() - start) * 1000, 3),
                    'diagnostic_category': category(result.stderr)})
        return result

    def git(self, *args):
        env = dict(os.environ, GIT_OPTIONAL_LOCKS='0') if self.args.action == 'Status' else None
        if self.args.git_ssh_command:
            env = dict(env or os.environ, GIT_SSH_COMMAND=self.args.git_ssh_command)
        result = self.native('git', ['git', '-C', str(self.repo), *args], env=env)
        remote.require(result.code == 0, 'git_failed')
        return result.stdout

    def ensure_repo(self):
        pinned = self.args.source_commit
        remote.require(self.args.source_profile in remote.PROFILES, 'unknown_source_profile')
        if pinned:
            remote.require(re.fullmatch(r'[0-9a-f]{40}', pinned) is not None, 'invalid_source_commit')
            remote.require(bool(self.args.expected_branch), 'pinned_requires_expected_branch')
        if self.args.source_profile == remote.DIAGNOSTIC_PROFILE:
            remote.require(bool(pinned), 'diagnostic_requires_pinned_commit')
        remote.require(self.args.repo_url in REPOSITORIES, 'repository_url_not_allowed')
        if not self.repo.exists():
            remote.require(bool(self.args.repo), 'repository_missing_set_repo')
            self.repo.parent.mkdir(parents=True, exist_ok=True)
            env = dict(os.environ, GIT_SSH_COMMAND=self.args.git_ssh_command) if self.args.git_ssh_command else None
            result = self.native('git_clone', ['git', 'clone', self.args.repo_url, str(self.repo)], env=env)
            remote.require(result.code == 0, 'git_clone_failed')
        top = Path(os.fsdecode(self.git('rev-parse', '--show-toplevel')).strip()).resolve()
        remote.require(top == self.repo, 'repository_root_mismatch')
        origin = self.git('remote', 'get-url', 'origin').decode().strip()
        remote.require(origin in REPOSITORIES, 'unexpected_git_origin')
        remote.require(not self.git('status', '--porcelain', '--untracked-files=all').strip(), 'dirty_repository')
        branch = self.git('branch', '--show-current').decode().strip()
        remote.require(bool(branch), 'detached_head')
        if self.args.expected_branch:
            remote.require(branch == self.args.expected_branch, 'unexpected_branch')
        upstream = self.git('rev-parse', '--abbrev-ref', '--symbolic-full-name', '@{u}').decode().strip()
        remote.require(upstream.startswith('origin/'), 'unexpected_upstream')
        if pinned:
            remote.require(upstream == 'origin/' + branch, 'unexpected_upstream')
        self.git('fetch', 'origin')
        head = self.git('rev-parse', 'HEAD').decode().strip()
        tip = self.git('rev-parse', '@{u}').decode().strip()
        if pinned:
            # Fetch updates remote refs only. Never merge/checkout/reset a
            # pinned operation, even if the local branch is behind upstream.
            self.git('merge-base', '--is-ancestor', head, tip)
            remote.require(self.git('cat-file', '-t', pinned).strip() == b'commit', 'source_not_commit')
            self.git('merge-base', '--is-ancestor', pinned, tip)
            commit = pinned
            remote.require(self.git('rev-parse', 'HEAD').decode().strip() == head and
                           self.git('branch', '--show-current').decode().strip() == branch,
                           'checkout_changed')
        if not pinned and head != tip:
            # Reject ahead/diverged histories before modifying the working tree.
            self.git('merge-base', '--is-ancestor', head, tip)
            self.git('merge', '--ff-only', tip)
        if not pinned:
            commit = self.git('rev-parse', 'HEAD').decode().strip()
            remote.require(commit == tip, 'head_upstream_mismatch')
        remote.require(not self.git('status', '--porcelain', '--untracked-files=all').strip(), 'dirty_repository')
        return {'commit': commit, 'branch': branch, 'upstream': upstream,
                'source_selection': {'mode': 'pinned_commit' if pinned else 'upstream_tip',
                                     'requested_commit': pinned or None,
                                     'checkout_commit': head if pinned else commit,
                                     'upstream_commit': tip, 'upstream_ref': upstream}}

    def ssh_options(self):
        result = ['-o', 'BatchMode=yes', '-o', 'ConnectTimeout=15',
                  '-o', 'ServerAliveInterval=30', '-o', 'ServerAliveCountMax=3']
        if self.args.ssh_config:
            result += ['-F', self.args.ssh_config]
        if self.args.gpu_identity:
            result += ['-i', self.args.gpu_identity, '-o', 'IdentitiesOnly=yes']
        if self.args.allow_legacy_rsa:
            result += ['-o', 'PubkeyAcceptedAlgorithms=+ssh-rsa']
        return result

    def remote(self, action, **values):
        request_id = uuid.uuid4().hex
        req = dict(self.request_base or {}, **values, action=action, request_id=request_id)
        payload = json.dumps({'helper': Path(__file__).with_name('remote.py').read_text(encoding='utf-8'),
                              'request': req}, ensure_ascii=True).encode('utf-8')
        result = self.native('ssh_' + action,
                             self.ssh_command + self.ssh_options() + [self.args.ssh_target, BOOTSTRAP], payload)
        lines = [line[len(remote.PREFIX):] for line in result.stdout.decode('utf-8', errors='replace').splitlines()
                 if line.startswith(remote.PREFIX)]
        remote.require(result.code == 0 and len(lines) == 1, 'remote_verification_unavailable')
        response = json.loads(lines[0])
        remote.require(response.get('schema') == remote.SCHEMA and
                       response.get('request_id') == request_id and response.get('ok') is True,
                       'remote_verification_failed')
        return response['result']

    def upload(self, local, name, expected):
        remote.require(name in ('source.zip.partial', 'manifest.json.partial'), 'upload_name')
        result = self.native('scp_upload', self.scp_command + self.ssh_options() +
                             [str(local), self.args.ssh_target + ':' + self.remote_root + '/' + name])
        # Verify even after a nonzero exit or timeout; never accept code 0 alone.
        actual = self.remote('probe_upload', name=name)
        remote.require(actual == expected, 'upload_integrity_mismatch')
        if result.code != 0:
            self.warnings += 1
            self.event({'kind': 'verified_nonzero_scp', 'direction': 'upload', 'exit_code': result.code})
        remote.matches(local, expected)

    def bundle(self, info):
        commit = info['commit']
        profile = self.args.source_profile
        remote.require(re.fullmatch(r'[0-9a-f]{40}', commit) is not None, 'invalid_commit')
        entries, total = [], 0
        # -z avoids core.quotePath/newline parsing. Read immutable blobs, never
        # working-tree bytes (including CRLF/smudge filters and junctions).
        for record in self.git('ls-tree', '-rz', '-l', '--full-tree', commit).split(b'\0'):
            if not record:
                continue
            metadata, raw_name = record.split(b'\t', 1)
            mode, kind, oid, size = metadata.split()
            name = raw_name.decode('utf-8', errors='strict')
            if not remote.allowed(name, profile):
                continue
            remote.require(mode in (b'100644', b'100755') and kind == b'blob', 'git_link_or_submodule')
            total += int(size)
            remote.require(total <= remote.MAX_EXPANDED, 'source_size_limit')
            entries.append((name, oid.decode(), int(size), int(mode, 8)))
        entries.sort()
        remote.require(0 < len(entries) <= remote.MAX_FILES, 'source_entry_limit')
        names = {e[0] for e in entries}
        remote.require(remote.REQUIRED <= names, 'missing_required_source')
        if profile == remote.DIAGNOSTIC_PROFILE:
            remote.require(remote.DIAGNOSTIC_FILES | {remote.DIAGNOSTIC_INVENTORY} <= names,
                           'missing_diagnostic_source')
        if 'codex_work/phase_a_review/CODE_REVIEW.md' in names:
            remote.require(remote.INVENTORY in names, 'missing_review_inventory')
        zip_path = self.op / 'source.zip.partial'
        files = []
        with zipfile.ZipFile(zip_path, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for name, oid, size, mode in entries:
                content = self.git('cat-file', 'blob', oid)
                remote.require(len(content) == size, 'git_blob_size')
                item = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                item.create_system = 3
                item.external_attr = mode << 16
                item.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(item, content)
                files.append({'path': name, 'size': size, 'sha256': hashlib.sha256(content).hexdigest()})
        zip_info = remote.file_info(zip_path)
        manifest = {'schema': remote.SCHEMA, 'kind': 'source', 'repository': 'LilyFlover/GPUwork',
                    'operation_id': self.op_id, 'commit': commit, 'branch': info['branch'],
                    'source_profile': profile, 'zip': zip_info, 'files': files}
        if 'source_selection' in info:
            manifest['source_selection'] = info['source_selection']
        remote.check_zip(zip_path, manifest)
        manifest_path = self.op / 'manifest.json'
        write_json(manifest_path, manifest)
        copy_exclusive(zip_path, self.op / 'source.zip')
        return self.op / 'source.zip', manifest_path, manifest

    def push(self, info):
        zip_path, manifest_path, manifest = self.bundle(info)
        self.request_base = {'project': self.args.remote_project, 'staging': self.args.remote_staging,
                             'operation_id': self.op_id}
        setup = self.remote('setup')
        remote.require(setup.get('operation_id') == self.op_id, 'remote_operation_mismatch')
        self.remote_root = setup['root']
        remote.linux_path(self.remote_root)
        self.request_base['expected_root'] = self.remote_root
        # Persist content proof, never SSH config/identity/host information.
        manifest_info = remote.file_info(manifest_path)
        self.event({'kind': 'transfer_expected', 'zip': manifest['zip'], 'manifest': manifest_info})
        self.upload(zip_path, 'source.zip.partial', manifest['zip'])
        self.upload(manifest_path, 'manifest.json.partial', manifest_info)
        completed = self.remote('finish', zip=manifest['zip'], manifest=manifest_info)
        remote.require(completed.get('state') == 'complete' and completed.get('commit') == info['commit']
                       and completed.get('source_profile') == manifest['source_profile']
                       and completed.get('zip') == manifest['zip'] and completed.get('manifest') == manifest_info
                       and completed.get('file_count') == len(manifest['files'])
                       and completed.get('operation_id') == self.op_id, 'remote_completion_mismatch')
        write_json(self.op / 'REMOTE_COMPLETE.json', completed)
        return {'commit': info['commit'], 'source_profile': manifest['source_profile'],
                'file_count': len(manifest['files']),
                'remote_stage_suffix': self.op_id + '/source'}

    def archive(self, source, expected=None):
        source = Path(source)
        before = remote.file_info(source)
        if expected is not None:
            remote.require(before == expected, 'archive_source_mismatch')
        contents = remote.check_zip(source)
        directory = local_directory(self.workspace, 'archives', self.op_id)
        directory.mkdir(parents=True)  # exclusive, no timestamp collisions
        partial = directory / 'result.zip.partial'
        copy_exclusive(source, partial)
        remote.matches(source, before)
        remote.matches(partial, before)
        remote.require(remote.check_zip(partial) == contents, 'archive_contents_mismatch')
        copy_exclusive(partial, directory / 'result.zip')
        record = {'schema': remote.SCHEMA, 'operation_id': self.op_id, 'state': 'complete',
                  'zip': before, 'files': [{'path': p, **v} for p, v in sorted(contents.items())]}
        write_json(directory / 'ARCHIVE_MANIFEST.json', record)
        return {'archive_id': self.op_id, 'zip': before, 'file_count': len(contents)}

    def pull(self):
        remote.linux_path(self.args.remote_file)
        remote.require(self.args.remote_file.lower().endswith('.zip'), 'remote_file_not_zip')
        expected = self.remote('probe', path=self.args.remote_file)
        remote.require(type(expected.get('size')) is int and 0 < expected['size'] <= remote.MAX_ZIP,
                       'result_zip_limit')
        partial = self.op / 'result.zip.partial'
        result = self.native('scp_download', self.scp_command + self.ssh_options() +
                             [self.args.ssh_target + ':' + self.args.remote_file, str(partial)])
        # Independently check both ends regardless of the SCP return code.
        actual = remote.file_info(partial)
        after = self.remote('probe', path=self.args.remote_file)
        remote.require(actual == expected and after == expected, 'download_integrity_mismatch')
        remote.check_zip(partial)
        if result.code != 0:
            self.warnings += 1
            self.event({'kind': 'verified_nonzero_scp', 'direction': 'download', 'exit_code': result.code})
        copy_exclusive(partial, self.op / 'result.zip')
        return self.archive(self.op / 'result.zip', expected)

    def status(self):
        # No fetch, SSH, mkdir or log writes. Ahead/behind uses local refs only.
        result = {'schema': remote.SCHEMA, 'remote_checked': False, 'upstream_may_be_stale': True}
        if not (self.repo / '.git').exists():
            result['repository_present'] = False
        else:
            result.update(repository_present=True,
                          branch=self.git('branch', '--show-current').decode().strip(),
                          commit=self.git('rev-parse', 'HEAD').decode().strip(),
                          dirty=bool(self.git('status', '--porcelain', '--untracked-files=all').strip()))
            try:
                result['upstream'] = self.git('rev-parse', '--abbrev-ref', '--symbolic-full-name', '@{u}').decode().strip()
                counts = self.git('rev-list', '--left-right', '--count', 'HEAD...@{u}').decode().split()
                result.update(ahead=int(counts[0]), behind=int(counts[1]))
            except remote.GuardError:
                result['upstream'] = None
        operations = []
        for kind in ('outgoing', 'incoming', 'operations'):
            root = self.workspace / kind
            if root.is_dir():
                for status in root.glob('op-*/STATUS.json'):
                    try:
                        value = json.loads(status.read_text(encoding='utf-8'))
                        operations.append({k: value.get(k) for k in ('operation_id', 'action', 'state', 'warnings')})
                    except (ValueError, OSError):
                        operations.append({'operation_id': status.parent.name, 'state': 'unreadable'})
        result['operations'] = sorted(operations, key=lambda i: i['operation_id'])
        return result

    def execute(self):
        action = self.args.action
        if action == 'Status':
            return self.status()
        kind = 'outgoing' if action in ('Push', 'Prepare') else 'incoming' if action == 'Pull' else 'operations'
        self.op_id = operation_id()
        self.op = local_directory(self.workspace, kind, self.op_id)
        self.op.mkdir(parents=True)  # exclusive and never overwrite a prior operation
        state = {'schema': remote.SCHEMA, 'operation_id': self.op_id, 'action': action, 'state': 'running'}
        update_status(self.op, state)
        try:
            if action in ('Prepare', 'Push'):
                info = self.ensure_repo()
                if action == 'Push':
                    result = self.push(info)
                else:
                    _, _, manifest = self.bundle(info)
                    result = {'commit': info['commit'], 'source_profile': manifest['source_profile'],
                              'file_count': len(manifest['files'])}
            elif action == 'Pull':
                result = self.pull()
            else:
                remote.require(bool(self.args.input_zip), 'input_zip_required')
                result = self.archive(Path(self.args.input_zip))
            state.update(state='complete', warnings=self.warnings, result=result)
            update_status(self.op, state)
            return state
        except BaseException as exc:
            state.update(state='interrupted' if isinstance(exc, (KeyboardInterrupt, SystemExit)) else 'failed',
                         warnings=self.warnings,
                         error=str(exc) if isinstance(exc, remote.GuardError) else type(exc).__name__)
            update_status(self.op, state)
            raise


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['Prepare', 'Push', 'Pull', 'Archive', 'Status'])
    for name, default in [('repo', ''), ('workspace', ''), ('repo-url', 'git@github.com:LilyFlover/GPUwork.git'),
                          ('ssh-target', 'gemini'), ('remote-project', remote.PROTECTED),
                          ('remote-staging', '/gemini/code/gpu-hw1-sync/incoming'), ('remote-file', ''),
                          ('input-zip', ''), ('ssh-exe', 'ssh'), ('scp-exe', 'scp'), ('ssh-config', ''),
                          ('gpu-identity', ''), ('git-ssh-command', ''), ('expected-branch', ''),
                          ('source-commit', '')]:
        p.add_argument('--' + name, default=default)
    p.add_argument('--timeout', type=int, default=300)
    p.add_argument('--source-profile', choices=remote.PROFILES, default=remote.DEFAULT_PROFILE)
    p.add_argument('--allow-legacy-rsa', action='store_true')
    return p


def main(argv=None):
    if sys.version_info < (3, 10):
        print('ERROR: Python 3.10+ is required.', file=sys.stderr)
        return 1
    previous_sigterm = signal.getsignal(signal.SIGTERM)
    def interrupt(signum, frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, interrupt)
    try:
        args = parser().parse_args(argv)
        remote.require(1 <= args.timeout <= 86400, 'invalid_timeout')
        print(json.dumps(Sync(args).execute(), ensure_ascii=True, sort_keys=True, indent=2))
        return 0
    except KeyboardInterrupt:
        print('ERROR: interrupted; operation files retained.', file=sys.stderr)
        return 130
    except Exception as exc:
        code = str(exc) if isinstance(exc, remote.GuardError) else type(exc).__name__
        print('ERROR: ' + code + '; operation files retained; no success declared.', file=sys.stderr)
        return 1
    finally:
        signal.signal(signal.SIGTERM, previous_sigterm)


if __name__ == '__main__':
    sys.exit(main())
