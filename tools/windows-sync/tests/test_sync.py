"""End-to-end engine tests with real local Git and fake SSH/SCP child processes."""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import remote
import sync
from test_remote import source_bundle

HERE = Path(__file__).resolve().parent


class NoNetworkRunner(sync.Runner):
    def run(self, command, **kwargs):
        if command[0] == 'git':
            # Fixtures must not run a user's global filters/hooks/fsmonitor or
            # consult their personal Git configuration.
            kwargs['env'] = dict(kwargs.get('env') or os.environ,
                                 GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
            if command[1:2] != ['-C']:
                raise AssertionError('Network Git command forbidden in tests')
            if command[3:5] == ['fetch', 'origin']:
                return sync.Result(0)
            # All other Git commands operate exclusively on the temporary repo.
            if len(command) > 3 and command[3] not in (
                'rev-parse', 'remote', 'status', 'branch', 'merge-base', 'merge',
                'ls-tree', 'cat-file', 'rev-list'
            ):
                raise AssertionError('Network Git command forbidden in tests')
        elif command[:2] != [sys.executable, str(HERE / 'fake_transport.py')]:
            raise AssertionError('Only fixture subprocesses are allowed')
        return super().run(command, **kwargs)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        self.workspace = self.root / 'workspace with spaces'
        self.gpu = self.root / 'fake-gpu'
        (self.gpu / 'fixture/project').mkdir(parents=True)
        self.sentinel = self.gpu / 'fixture/project/sentinel'
        self.sentinel.write_bytes(b'original project unchanged')
        self.config_path = self.root / 'mock.json'
        self.config = {'root': str(self.gpu)}
        self.save_config()
        self.git('init', '-b', 'test')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'core.autocrlf', 'false')
        for name in remote.REQUIRED | {'v0/main.cu', remote.INVENTORY,
                                      'codex_work/phase_a_review/CODE_REVIEW.md',
                                      'tools/windows-sync/gpu-sync.ps1', 'tests/arbitrary.tsv', 'tests/中文.txt'}:
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(('fixture ' + name + '\n').encode('utf-8'))
        self.git('add', '.')
        self.git('commit', '-m', 'synthetic source fixture')
        self.commit = self.git('rev-parse', 'HEAD').decode('utf-8').strip()
        self.git('remote', 'add', 'origin', 'https://github.com/LilyFlover/GPUwork.git')
        self.git('update-ref', 'refs/remotes/origin/test', self.commit)
        self.git('config', 'branch.test.remote', 'origin')
        self.git('config', 'branch.test.merge', 'refs/heads/test')
        self.original_tree = self.git('rev-parse', 'HEAD^{tree}')

    def tearDown(self):
        self.assertEqual(self.sentinel.read_bytes(), b'original project unchanged')
        self.assertEqual(self.git('rev-parse', 'HEAD^{tree}'), self.original_tree)

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.repo), *args], stderr=subprocess.DEVNULL,
                                       env=dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1'))

    def save_config(self):
        self.config_path.write_text(json.dumps(self.config), encoding='utf-8')

    def engine(self, action='Push', **kwargs):
        args = sync.parser().parse_args([action, '--repo', str(self.repo), '--workspace', str(self.workspace),
                                        '--ssh-target', 'fixture', '--remote-project', '/fixture/project',
                                        '--remote-staging', '/fixture/staging'])
        for key, value in kwargs.items():
            setattr(args, key, value)
        return sync.Sync(args, runner=NoNetworkRunner(),
                         ssh_command=[sys.executable, str(HERE / 'fake_transport.py'), 'ssh', str(self.config_path)],
                         scp_command=[sys.executable, str(HERE / 'fake_transport.py'), 'scp', str(self.config_path)])

    def assert_failed(self, engine):
        with self.assertRaises(Exception):
            engine.execute()
        status = json.loads((engine.op / 'STATUS.json').read_text(encoding='utf-8'))
        self.assertEqual(status['state'], 'failed')
        self.assertFalse((engine.op / 'REMOTE_COMPLETE.json').exists())
        return status

    def result_zip(self):
        p = self.gpu / 'fixture/results.zip'
        with zipfile.ZipFile(p, 'w') as z:
            z.writestr('metrics.json', '{"fixture":true}')
            z.writestr('logs/infer.log', 'synthetic test log\n')
        return p

    def test_push_zero_and_nonzero_complete_and_manifest_independent_proof(self):
        for code in (0, 1, 255):
            with self.subTest(code=code):
                self.config.update(scp_exit=code, banner=True)
                self.save_config()
                e = self.engine()
                state = e.execute()
                self.assertEqual(state['state'], 'complete')
                self.assertEqual(state['warnings'], 0 if code == 0 else 2)
                manifest = json.loads((e.op / 'manifest.json').read_text(encoding='utf-8'))
                paths = {x['path'] for x in manifest['files']}
                self.assertIn(remote.INVENTORY, paths)
                self.assertIn('tests/中文.txt', paths)
                self.assertNotIn('tests/arbitrary.tsv', paths)
                self.assertNotIn('tools/windows-sync/gpu-sync.ps1', paths)
                gpu_op = self.gpu / 'fixture/staging' / e.op_id
                self.assertTrue((gpu_op / 'COMPLETE.json').exists())
                self.assertEqual(remote.file_info(gpu_op / 'manifest.json'), remote.file_info(e.op / 'manifest.json'))
                events = (e.op / 'events.jsonl').read_text(encoding='utf-8')
                self.assertNotIn('SYNTHETIC_SECRET', events)
                self.assertIn('"kind": "ssh_probe_upload"', events)

    def test_push_missing_truncated_wrong_hash_disconnect_for_both_exit_codes(self):
        for behavior in ('missing', 'truncated', 'corrupt', 'disconnect'):
            for code in (0, 1):
                with self.subTest(behavior=behavior, code=code):
                    self.config.update(behavior=behavior, scp_exit=code)
                    self.save_config()
                    e = self.engine()
                    self.assert_failed(e)
                    gpu_op = self.gpu / 'fixture/staging' / e.op_id
                    self.assertTrue(gpu_op.exists())
                    self.assertFalse((gpu_op / 'COMPLETE.json').exists())
                    self.assertFalse((gpu_op / 'source').exists())
                    self.assertTrue((e.op / 'source.zip').exists())

    def test_manifest_failure_retains_verified_zip(self):
        self.config.update(manifest_behavior='truncated', scp_exit=1)
        self.save_config()
        e = self.engine()
        self.assert_failed(e)
        gpu_op = self.gpu / 'fixture/staging' / e.op_id
        self.assertEqual(remote.file_info(gpu_op / 'source.zip.partial'), remote.file_info(e.op / 'source.zip'))
        self.assertTrue((gpu_op / 'manifest.json.partial').exists())

    def test_independent_ssh_failure_never_accepts_complete_scp(self):
        self.config.update(ssh_failure='probe_upload', scp_exit=0)
        self.save_config()
        e = self.engine()
        self.assert_failed(e)
        self.assertNotIn('SYNTHETIC_SECRET', (e.op / 'events.jsonl').read_text(encoding='utf-8'))

    def test_disconnect_after_remote_finish_never_reports_local_success(self):
        self.config.update(disconnect_after='finish')
        self.save_config()
        e = self.engine()
        self.assert_failed(e)
        self.assertTrue((self.gpu / 'fixture/staging' / e.op_id / 'COMPLETE.json').exists())

    def test_response_request_id_mismatch_rejected(self):
        self.config.update(bad_request_id=True)
        self.save_config()
        self.assert_failed(self.engine())

    def test_timeout_after_full_copy_verified_but_logged(self):
        self.config.update(behavior='timeout_complete')
        self.save_config()
        e = self.engine(timeout=1)
        state = e.execute()
        self.assertEqual(state['state'], 'complete')
        self.assertEqual(state['warnings'], 2)
        self.assertIn('"timed_out": true', (e.op / 'events.jsonl').read_text(encoding='utf-8'))

    def test_pull_zero_and_nonzero_complete(self):
        result = self.result_zip()
        expected = remote.file_info(result)
        for code in (0, 1, 255):
            with self.subTest(code=code):
                self.config.update(scp_exit=code)
                self.save_config()
                e = self.engine('Pull', remote_file='/fixture/results.zip')
                self.assertEqual(e.execute()['state'], 'complete')
                self.assertEqual(remote.file_info(e.op / 'result.zip'), expected)
                archived = self.workspace / 'archives' / e.op_id
                self.assertEqual(remote.file_info(archived / 'result.zip'), expected)
                self.assertTrue((archived / 'ARCHIVE_MANIFEST.json').exists())

    def test_pull_bad_transfers_for_both_exit_codes(self):
        self.result_zip()
        for behavior in ('missing', 'truncated', 'corrupt', 'disconnect'):
            for code in (0, 1):
                with self.subTest(behavior=behavior, code=code):
                    self.config.update(behavior=behavior, scp_exit=code)
                    self.save_config()
                    e = self.engine('Pull', remote_file='/fixture/results.zip')
                    self.assert_failed(e)
                    self.assertFalse((e.op / 'result.zip').exists())
                    self.assertFalse((self.workspace / 'archives' / e.op_id).exists())

    def test_pull_source_changed_during_download(self):
        self.result_zip()
        self.config.update(mutate_remote_after_download=True)
        self.save_config()
        self.assert_failed(self.engine('Pull', remote_file='/fixture/results.zip'))

    def test_repeated_and_colliding_operation_ids_do_not_overwrite(self):
        e = self.engine()
        e.execute()
        original = {p.relative_to(e.op).as_posix(): p.read_bytes() for p in e.op.rglob('*') if p.is_file()}
        with mock.patch.object(sync, 'operation_id', return_value=e.op_id):
            with self.assertRaises(FileExistsError):
                self.engine().execute()
        self.assertEqual(original, {p.relative_to(e.op).as_posix(): p.read_bytes() for p in e.op.rglob('*') if p.is_file()})
        again = self.engine()
        self.assertEqual(again.execute()['state'], 'complete')
        self.assertNotEqual(e.op_id, again.op_id)

    def test_concurrent_remote_reservation_has_one_winner(self):
        request = {'action': 'setup', 'project': '/fixture/project', 'staging': '/fixture/staging',
                   'operation_id': 'op-concurrent-0123456789', 'request_id': 'fixture'}
        payload = json.dumps({'request': request, 'helper': (
            HERE.parent / 'remote.py').read_text(encoding='utf-8')}).encode('utf-8')
        command = [sys.executable, str(HERE / 'fake_transport.py'), 'ssh', str(self.config_path)]
        processes = [subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE) for _ in range(2)]
        # Both helpers run independently; reservation is performed by the actual
        # remote mkdir, not an in-memory mock lock.
        for p in processes:
            p.stdin.write(payload)
            p.stdin.close()
            p.stdin = None
        for p in processes:
            p.communicate(timeout=15)
        self.assertEqual(sorted(p.returncode for p in processes), [0, 1])

    @unittest.skipUnless(os.name == 'posix', 'Symlink fixture requires POSIX privileges')
    def test_local_output_symlink_cannot_redirect_into_repository(self):
        self.workspace.mkdir()
        (self.workspace / 'outgoing').symlink_to(self.repo, target_is_directory=True)
        with self.assertRaises(remote.GuardError):
            self.engine().execute()
        self.assertFalse(any(self.repo.glob('op-*')))

    def test_git_blob_packaging_ignores_worktree_crlf(self):
        e = self.engine('Prepare')
        state = e.execute()
        original = (e.op / 'source.zip').read_bytes()
        # Direct bundle inspection bypasses dirty check deliberately to prove
        # snapshot provenance, not to permit dirty repos through Prepare.
        path = self.repo / 'main.cu'
        path.write_bytes(path.read_bytes().replace(b'\n', b'\r\n'))
        other = self.engine('Prepare')
        other.op_id = sync.operation_id()
        other.op = self.workspace / 'outgoing' / other.op_id
        other.op.mkdir(parents=True)
        other.bundle({'commit': self.commit, 'branch': 'test'})
        self.assertEqual((other.op / 'source.zip').read_bytes(), original)
        self.assert_failed(self.engine('Prepare'))
        self.assertEqual(state['result']['commit'], self.commit)

    def test_dirty_detached_and_wrong_upstream_rejected(self):
        (self.repo / 'untracked.txt').write_bytes(b'fixture')
        self.assert_failed(self.engine('Prepare'))
        (self.repo / 'untracked.txt').unlink()
        self.git('checkout', '--detach')
        self.assert_failed(self.engine('Prepare'))
        self.git('checkout', 'test')
        self.git('config', 'branch.test.remote', 'not-origin')
        self.assert_failed(self.engine('Prepare'))

    def test_status_is_read_only_and_marks_stale_refs(self):
        before = set(self.root.rglob('*'))
        result = self.engine('Status').execute()
        self.assertEqual(result['ahead'], 0)
        self.assertEqual(result['behind'], 0)
        self.assertTrue(result['upstream_may_be_stale'])
        self.assertFalse(result['remote_checked'])
        self.assertEqual(before, set(self.root.rglob('*')))
        self.assertFalse((self.gpu / 'calls.jsonl').exists())

    def test_archive_and_corrupt_archive_preservation(self):
        result = self.result_zip()
        original = result.read_bytes()
        e = self.engine('Archive', input_zip=str(result))
        self.assertEqual(e.execute()['state'], 'complete')
        self.assertEqual(result.read_bytes(), original)
        result.write_bytes(b'not a ZIP fixture')
        failed = self.engine('Archive', input_zip=str(result))
        self.assert_failed(failed)
        self.assertEqual(result.read_bytes(), b'not a ZIP fixture')
        self.assertFalse((self.workspace / 'archives' / failed.op_id / 'ARCHIVE_MANIFEST.json').exists())

    def test_default_paths_and_separate_identities_without_home_change(self):
        args = sync.parser().parse_args(['Status'])
        e = sync.Sync(args)
        self.assertEqual(e.repo, Path(sync.__file__).resolve().parents[2])
        self.assertEqual(e.workspace, e.repo.parent)
        before = dict(os.environ)
        configured = self.engine('Status', ssh_config='fixture config', gpu_identity='fixture identity',
                                 git_ssh_command='fixture Git SSH command')
        options = configured.ssh_options()
        self.assertIn('fixture config', options)
        self.assertIn('fixture identity', options)
        self.assertNotIn('fixture Git SSH command', options)
        self.assertNotIn('PubkeyAcceptedAlgorithms=+ssh-rsa', options)
        self.assertEqual(dict(os.environ), before)

    def test_invalid_target_and_workspace_inside_repo(self):
        for kwargs in ({'ssh_target': '-oProxyCommand=bad'}, {'workspace': str(self.repo)}):
            with self.subTest(kwargs=kwargs), self.assertRaises(remote.GuardError):
                self.engine('Status', **kwargs)

    def test_interrupt_marks_incomplete_and_keeps_source(self):
        e = self.engine()
        with mock.patch.object(e, 'upload', side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                e.execute()
        self.assertEqual(json.loads((e.op / 'STATUS.json').read_text(encoding='utf-8'))['state'], 'interrupted')
        self.assertTrue((e.op / 'source.zip').exists())


if __name__ == '__main__':
    unittest.main()
