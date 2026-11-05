"""Synthetic ZIP/manifest fixtures; no MNIST, GPU, SSH or real remote paths."""
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import struct
import sys
import tempfile
import unittest
from unittest import mock
import warnings
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import remote


def source_bundle(directory, op_id='op-fixture-0123456789', extras=None):
    contents = {name: ('fixture:' + name + '\n').encode('utf-8') for name in remote.REQUIRED}
    contents.update(extras or {})
    archive = Path(directory) / 'fixture.zip'
    with zipfile.ZipFile(archive, 'x') as z:
        for name, data in sorted(contents.items()):
            z.writestr(name, data)
    manifest = {'schema': 2, 'kind': 'source', 'repository': 'LilyFlover/GPUwork',
                'operation_id': op_id, 'commit': 'a' * 40,
                'zip': remote.file_info(archive), 'files': [
                    {'path': name, 'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
                    for name, data in sorted(contents.items())]}
    return archive, manifest


class ZipGuards(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def zip_entries(self, entries):
        target = self.root / 'entries.zip'
        with zipfile.ZipFile(target, 'x') as z:
            for name, payload in entries:
                z.writestr(name, payload)
        return target

    def test_complete_source_manifest(self):
        z, m = source_bundle(self.root)
        self.assertEqual(set(remote.check_zip(z, m)), remote.REQUIRED)

    def test_exact_inventory_rule_excludes_tools_and_arbitrary_tsv(self):
        self.assertTrue(remote.allowed(remote.INVENTORY))
        for name in ('tests/table.tsv', 'tools/windows-sync/gpu-sync.ps1',
                     'tools/windows-sync/sync.py', 'scripts/password.txt', 'model/model.bin',
                     'data/test_images.f32', 'codex_work/phase1_dense_argmax/main.cu'):
            self.assertFalse(remote.allowed(name), name)

    def test_path_traversal_and_windows_aliases(self):
        for name in ('../escape', '/absolute', 'a/../b', 'a//b', './a', 'a\\b',
                     'C:/escape', 'a:stream', 'a/NUL.txt', 'a./x', 'a/space ', 'a/\x00bad'):
            with self.subTest(name=name), self.assertRaises(remote.GuardError):
                remote.relative(name)

    def test_duplicate_and_case_collision(self):
        for entries in [[('a', b'1'), ('a', b'2')], [('a', b'1'), ('A', b'2')]]:
            with tempfile.TemporaryDirectory() as d:
                p = Path(d) / 'd.zip'
                with warnings.catch_warnings(), zipfile.ZipFile(p, 'w') as z:
                    warnings.simplefilter('ignore', UserWarning)
                    for name, data in entries:
                        z.writestr(name, data)
                with self.assertRaises(remote.GuardError):
                    remote.check_zip(p)

    def test_parent_file_collision(self):
        p = self.zip_entries([('logs', b'file'), ('logs/x', b'child')])
        with self.assertRaises(remote.GuardError):
            remote.check_zip(p)

    def test_symlink_zip_entry(self):
        entry = zipfile.ZipInfo('link')
        entry.create_system = 3
        entry.external_attr = (stat.S_IFLNK | 0o777) << 16
        p = self.zip_entries([(entry, b'/outside')])
        with self.assertRaises(remote.GuardError):
            remote.check_zip(p)

    def test_crc_reads_payload_not_just_directory(self):
        p = self.zip_entries([('metrics.json', b'UNIQUE_PAYLOAD_FOR_CRC')])
        data = bytearray(p.read_bytes())
        with zipfile.ZipFile(p) as z:
            offset = z.infolist()[0].header_offset
        name_len, extra_len = struct.unpack_from('<HH', data, offset + 26)
        data[offset + 30 + name_len + extra_len] ^= 1
        p.write_bytes(data)
        with self.assertRaises(zipfile.BadZipFile):
            remote.check_zip(p)

    def test_same_count_different_path_or_hash_rejected(self):
        p, m = source_bundle(self.root)
        for field, value in [('path', 'scripts/unexpected.py'), ('sha256', '0' * 64), ('size', 0)]:
            altered = copy.deepcopy(m)
            altered['files'][0][field] = value
            with self.subTest(field=field), self.assertRaises(remote.GuardError):
                remote.check_zip(p, altered)

    def test_missing_required_and_limits(self):
        p, m = source_bundle(self.root)
        m['files'].pop()
        with self.assertRaises(remote.GuardError):
            remote.check_zip(p, m)
        with unittest.mock.patch.object(remote, 'MAX_EXPANDED', 1):
            with self.assertRaises(remote.GuardError):
                remote.check_zip(p)

    def test_result_directory_entries_supported(self):
        p = self.zip_entries([('logs/', b''), ('logs/metrics.json', b'{}')])
        self.assertEqual(list(remote.check_zip(p)), ['logs/metrics.json'])


@unittest.skipUnless(os.name == 'posix', 'Real Linux path semantics require POSIX; run on cloud/Linux')
class RealPathGuards(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = self.root / 'original'
        self.project.mkdir()
        self.sentinel = self.project / 'sentinel'
        self.sentinel.write_bytes(b'original must remain unchanged')
        self.req = {'project': str(self.project), 'staging': str(self.root / 'staging'),
                    'operation_id': 'op-fixture-0123456789'}

    def tearDown(self):
        self.assertEqual(self.sentinel.read_bytes(), b'original must remain unchanged')

    def test_trailing_slash_dot_and_double_slash_cannot_bypass(self):
        for suffix in ('', '/', '/.', '//'):
            with self.subTest(suffix=suffix), self.assertRaises(remote.GuardError):
                remote.operation(dict(self.req, project=str(self.project) + '/',
                                      staging=str(self.project) + suffix), create=True)

    def test_staging_symlink_into_project_rejected(self):
        alias = self.root / 'alias'
        alias.symlink_to(self.project, target_is_directory=True)
        with self.assertRaises(remote.GuardError):
            remote.operation(dict(self.req, staging=str(alias)), create=True)

    def test_fixed_original_protection_survives_project_override(self):
        with unittest.mock.patch.object(remote, 'PROTECTED', str(self.project)):
            other = self.root / 'other'
            other.mkdir()
            with self.assertRaises(remote.GuardError):
                remote.operation(dict(self.req, project=str(other), staging=str(self.project / 'new')), create=True)

    def test_exclusive_reservation_and_no_clobber(self):
        operation = remote.operation(self.req, create=True)
        marker = operation / 'keep'
        marker.write_bytes(b'old')
        with self.assertRaises(FileExistsError):
            remote.operation(self.req, create=True)
        self.assertEqual(marker.read_bytes(), b'old')

    def test_finish_validates_then_completes_and_rejects_repeat(self):
        root = remote.operation(self.req, create=True)
        archive, manifest = source_bundle(self.root)
        (root / 'source.zip.partial').write_bytes(archive.read_bytes())
        remote.exclusive_json(root / 'manifest.json.partial', manifest)
        req = dict(self.req, action='finish', zip=remote.file_info(root / 'source.zip.partial'),
                   manifest=remote.file_info(root / 'manifest.json.partial'))
        result = remote.dispatch(req)
        self.assertEqual(result['state'], 'complete')
        self.assertTrue((root / 'COMPLETE.json').is_file())
        for entry in manifest['files']:
            self.assertEqual(remote.file_info(root / 'source' / entry['path']),
                             {k: entry[k] for k in ('size', 'sha256')})
        with self.assertRaises(FileExistsError):
            remote.dispatch(req)

    def test_failed_preflight_preserves_files_without_extraction(self):
        root = remote.operation(self.req, create=True)
        archive, manifest = source_bundle(self.root)
        manifest['files'][0]['sha256'] = '0' * 64
        (root / 'source.zip.partial').write_bytes(archive.read_bytes())
        remote.exclusive_json(root / 'manifest.json.partial', manifest)
        with self.assertRaises(remote.GuardError):
            remote.dispatch(dict(self.req, action='finish', zip=remote.file_info(root / 'source.zip.partial'),
                                 manifest=remote.file_info(root / 'manifest.json.partial')))
        self.assertTrue((root / 'source.zip.partial').exists())
        self.assertTrue((root / 'FINISH.lock').exists())
        self.assertFalse((root / 'source.partial').exists())
        self.assertFalse((root / 'COMPLETE.json').exists())


if __name__ == '__main__':
    unittest.main()
