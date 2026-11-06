"""Fixed Git-blob source selection; local fixtures and simulated transport only."""
import copy
import hashlib
import json
import unittest
from unittest import mock
import zipfile

import test_sync as legacy
import remote


class PinnedSourceTests(unittest.TestCase):
    # Reuse fixture helpers without inheriting/rerunning the legacy test suite.
    setUp = legacy.WorkflowTests.setUp
    tearDown = legacy.WorkflowTests.tearDown
    git = legacy.WorkflowTests.git
    save_config = legacy.WorkflowTests.save_config
    engine = legacy.WorkflowTests.engine
    assert_failed = legacy.WorkflowTests.assert_failed

    def commit_fixture(self):
        self.git('add', '.')
        self.git('commit', '-m', 'synthetic pinning fixture')
        sha = self.git('rev-parse', 'HEAD').decode('utf-8').strip()
        self.git('update-ref', 'refs/remotes/origin/test', sha)
        self.original_tree = self.git('rev-parse', 'HEAD^{tree}')
        return sha

    def diagnostic_fixture(self):
        contents = {name: ('synthetic runtime: ' + name + '\n').encode('utf-8')
                    for name in remote.DIAGNOSTIC_FILES}
        for name, payload in contents.items():
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        inventory = self.repo / remote.DIAGNOSTIC_INVENTORY
        inventory.parent.mkdir(parents=True, exist_ok=True)
        inventory.write_text(''.join(hashlib.sha256(data).hexdigest() + '  ' + name + '\n'
                                     for name, data in sorted(contents.items())), encoding='utf-8')
        for name in ('diagnostics/other/main.cu', remote.DIAGNOSTIC_ROOT + 'build/metrics.json',
                     remote.DIAGNOSTIC_ROOT + 'extra.py', remote.DIAGNOSTIC_ROOT + 'runs/metrics.json',
                     'model/model.bin', 'data/test_images.f32'):
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'excluded synthetic fixture\n')
        return self.commit_fixture()

    def pinned(self, commit, action='Prepare', **kwargs):
        return self.engine(action, source_commit=commit, expected_branch='test', **kwargs)

    def load_manifest(self, engine):
        return json.loads((engine.op / 'manifest.json').read_text(encoding='utf-8'))

    def assert_no_transport(self):
        self.assertFalse((self.gpu / 'calls.jsonl').exists())

    def test_historical_pin_uses_reviewed_blobs_without_moving_newer_head(self):
        original = (self.repo / 'main.cu').read_bytes()
        (self.repo / 'main.cu').write_bytes(b'newer unselected source\n')
        newer = self.commit_fixture()
        e = self.pinned(self.commit)
        self.assertEqual(e.execute()['result']['commit'], self.commit)
        manifest = self.load_manifest(e)
        self.assertEqual(manifest['commit'], self.commit)
        self.assertEqual(manifest['source_selection'], {
            'mode': 'pinned_commit', 'requested_commit': self.commit,
            'checkout_commit': newer, 'upstream_commit': newer, 'upstream_ref': 'origin/test'})
        with zipfile.ZipFile(e.op / 'source.zip') as z:
            self.assertEqual(z.read('main.cu'), original)
            self.assertIn('tests/中文.txt', z.namelist())
        self.assertEqual(self.git('rev-parse', 'HEAD').decode('utf-8').strip(), newer)
        self.assert_no_transport()

    def test_behind_checkout_stays_unchanged_and_repeated_zip_content_is_stable(self):
        e = self.pinned(self.commit)
        e.execute()
        future = self.git('commit-tree', 'HEAD^{tree}', '-p', 'HEAD', '-m', 'remote-only fixture').decode('utf-8').strip()
        self.git('update-ref', 'refs/remotes/origin/test', future)
        again = self.pinned(self.commit)
        with mock.patch.object(again, 'git', wraps=again.git) as calls:
            again.execute()
        self.assertFalse(any(call.args[0] in ('merge', 'checkout', 'reset') for call in calls.call_args_list))
        self.assertEqual((e.op / 'source.zip').read_bytes(), (again.op / 'source.zip').read_bytes())
        self.assertEqual(self.git('rev-parse', 'HEAD').decode('utf-8').strip(), self.commit)
        self.assertEqual(self.load_manifest(again)['source_selection']['upstream_commit'], future)
        self.assertNotEqual(e.op_id, again.op_id)
        self.assert_no_transport()

    def test_reject_invalid_missing_tree_and_unrelated_objects_before_transport(self):
        tree = self.git('rev-parse', 'HEAD^{tree}').decode('utf-8').strip()
        orphan = self.git('commit-tree', tree, '-m', 'unrelated fixture').decode('utf-8').strip()
        for commit in ('657ddbc', 'A' * 40, '0' * 40, tree, orphan):
            with self.subTest(commit=commit):
                self.assert_failed(self.pinned(commit, 'Push'))
        self.assert_no_transport()

    def test_pin_requires_explicit_branch_and_matching_upstream(self):
        for kwargs in ({'expected_branch': ''}, {'expected_branch': 'wrong'}):
            with self.subTest(kwargs=kwargs):
                self.assert_failed(self.engine('Push', source_commit=self.commit, **kwargs))
        self.git('update-ref', 'refs/remotes/origin/other', self.commit)
        self.git('config', 'branch.test.merge', 'refs/heads/other')
        self.assert_failed(self.pinned(self.commit, 'Push'))
        self.assert_no_transport()

    def test_ahead_and_diverged_checkout_rejected(self):
        (self.repo / 'README.md').write_bytes(b'ahead fixture\n')
        self.commit_fixture()
        self.git('update-ref', 'refs/remotes/origin/test', self.commit)
        self.assert_failed(self.pinned(self.commit, 'Push'))
        unrelated = self.git('commit-tree', 'HEAD^{tree}', '-m', 'unrelated upstream').decode('utf-8').strip()
        self.git('update-ref', 'refs/remotes/origin/test', unrelated)
        self.assert_failed(self.pinned(self.commit, 'Push'))
        self.assert_no_transport()

    def test_pinned_dirty_and_detached_checkout_rejected(self):
        dirty = self.repo / 'untracked.txt'
        dirty.write_bytes(b'synthetic dirty fixture')
        self.assert_failed(self.pinned(self.commit, 'Push'))
        dirty.unlink()
        self.git('checkout', '--detach')
        self.assert_failed(self.pinned(self.commit, 'Push'))
        self.assert_no_transport()

    def test_default_unpinned_mode_retains_fast_forward_behavior(self):
        future = self.git('commit-tree', 'HEAD^{tree}', '-p', 'HEAD', '-m', 'upstream fixture').decode('utf-8').strip()
        self.git('update-ref', 'refs/remotes/origin/test', future)
        e = self.engine('Prepare')
        self.assertEqual(e.execute()['result']['commit'], future)
        self.assertEqual(self.git('rev-parse', 'HEAD').decode('utf-8').strip(), future)
        self.assertEqual(self.load_manifest(e)['source_selection']['mode'], 'upstream_tip')
        self.assert_no_transport()

    def test_diagnostic_profile_requires_pin_and_all_25_files_plus_inventory(self):
        commit = self.diagnostic_fixture()
        self.assertEqual(len(remote.DIAGNOSTIC_FILES), 25)
        self.assert_failed(self.engine('Push', expected_branch='test', source_profile=remote.DIAGNOSTIC_PROFILE))
        e = self.pinned(commit, source_profile=remote.DIAGNOSTIC_PROFILE)
        e.execute()
        manifest = self.load_manifest(e)
        self.assertEqual(manifest['source_profile'], remote.DIAGNOSTIC_PROFILE)
        found = remote.check_zip(e.op / 'source.zip', manifest)
        required = remote.DIAGNOSTIC_FILES | {remote.DIAGNOSTIC_INVENTORY}
        self.assertEqual({p for p in found if p.startswith('diagnostics/')}, remote.DIAGNOSTIC_FILES)
        self.assertTrue(required <= set(found))
        for name in found:
            self.assertFalse(name.startswith(('tools/', 'model/')))
        self.assertNotIn('data/test_images.f32', found)
        self.assert_no_transport()

    def test_default_profile_still_excludes_diagnostics_and_inventory(self):
        commit = self.diagnostic_fixture()
        e = self.pinned(commit)
        e.execute()
        paths = {f['path'] for f in self.load_manifest(e)['files']}
        self.assertFalse(paths & remote.DIAGNOSTIC_FILES)
        self.assertNotIn(remote.DIAGNOSTIC_INVENTORY, paths)
        self.assert_no_transport()

    def test_missing_diagnostic_file_fails_before_transport(self):
        self.diagnostic_fixture()
        (self.repo / remote.DIAGNOSTIC_ROOT / 'build_manifest.example.json').unlink()
        commit = self.commit_fixture()
        e = self.pinned(commit, 'Push', source_profile=remote.DIAGNOSTIC_PROFILE)
        self.assertEqual(self.assert_failed(e)['error'], 'missing_diagnostic_source')
        self.assert_no_transport()

    def test_missing_and_stale_inventory_fail_before_transport(self):
        self.diagnostic_fixture()
        path = self.repo / remote.DIAGNOSTIC_INVENTORY
        original = path.read_bytes()
        path.unlink()
        missing = self.commit_fixture()
        self.assert_failed(self.pinned(missing, 'Push', source_profile=remote.DIAGNOSTIC_PROFILE))
        path.write_bytes(original.replace(original[:64], b'0' * 64, 1))
        stale = self.commit_fixture()
        e = self.pinned(stale, 'Push', source_profile=remote.DIAGNOSTIC_PROFILE)
        self.assertEqual(self.assert_failed(e)['error'], 'diagnostic_inventory_mismatch')
        self.assert_no_transport()

    def test_diagnostic_manifest_selection_and_profile_tampering_rejected(self):
        commit = self.diagnostic_fixture()
        e = self.pinned(commit, source_profile=remote.DIAGNOSTIC_PROFILE)
        e.execute()
        m = self.load_manifest(e)
        changes = [dict(m, source_profile='unknown'), dict(m, source_profile=remote.DEFAULT_PROFILE),
                   dict(m, source_selection=None), dict(m, commit='0' * 40)]
        for key, value in [('requested_commit', '0' * 40), ('upstream_ref', 'origin/other'),
                           ('checkout_commit', 'short'), ('mode', 'upstream_tip')]:
            changed = copy.deepcopy(m)
            changed['source_selection'][key] = value
            changes.append(changed)
        for changed in changes:
            with self.subTest(changed=changed), self.assertRaises(remote.GuardError):
                remote.check_zip(e.op / 'source.zip', changed)

    def test_inventory_rejects_duplicate_foreign_oversized_and_invalid_utf8(self):
        commit = self.diagnostic_fixture()
        e = self.pinned(commit, source_profile=remote.DIAGNOSTIC_PROFILE)
        e.execute()
        m = self.load_manifest(e)
        files = {f['path']: f for f in m['files']}
        data = (self.repo / remote.DIAGNOSTIC_INVENTORY).read_bytes()
        for invalid in (data + data.splitlines(keepends=True)[0], b'0' * (remote.MAX_INVENTORY + 1),
                        b'\xff', data.replace(b'diagnostics/', b'other/', 1)):
            with self.subTest(invalid=invalid[:40]), self.assertRaises(remote.GuardError):
                remote.verify_diagnostic_inventory(invalid, files)

    def test_simulated_pinned_diagnostic_push_nonzero_verified_end_to_end(self):
        commit = self.diagnostic_fixture()
        self.config.update(scp_exit=1)
        self.save_config()
        e = self.pinned(commit, 'Push', source_profile=remote.DIAGNOSTIC_PROFILE)
        state = e.execute()
        self.assertEqual(state['state'], 'complete')
        self.assertEqual(state['warnings'], 2)
        complete = json.loads((e.op / 'REMOTE_COMPLETE.json').read_text(encoding='utf-8'))
        self.assertEqual(complete['commit'], commit)
        self.assertEqual(complete['source_profile'], remote.DIAGNOSTIC_PROFILE)
        stage = self.gpu / 'fixture/staging' / e.op_id / 'source'
        for name in remote.DIAGNOSTIC_FILES | {remote.DIAGNOSTIC_INVENTORY}:
            self.assertEqual((stage / name).read_bytes(), (self.repo / name).read_bytes())

    def test_false_remote_completion_profile_is_rejected(self):
        commit = self.diagnostic_fixture()
        e = self.pinned(commit, 'Push', source_profile=remote.DIAGNOSTIC_PROFILE)
        original = e.remote
        def changed(action, **kwargs):
            response = original(action, **kwargs)
            if action == 'finish':
                response['source_profile'] = remote.DEFAULT_PROFILE
            return response
        with mock.patch.object(e, 'remote', side_effect=changed):
            self.assertEqual(self.assert_failed(e)['error'], 'remote_completion_mismatch')


if __name__ == '__main__':
    unittest.main()
