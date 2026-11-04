"""Synthetic unit fixtures only; never publish these as an experiment or result image."""
import copy
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import evaluate
import finalize
import pack
from preserve_v0 import preserve, sha

class FinalizationTests(unittest.TestCase):
    def test_archive_mapping_keeps_disk_original(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            original = root / 'result.png'; original.write_bytes(b'unit original')
            final = root / 'result_final.png'; final.write_bytes(b'unit final')
            self.assertEqual(pack.archive_name(final, root, False), 'result.png')
            self.assertEqual(pack.archive_name(final, root, True), 'result_final.png')
            self.assertEqual(original.read_bytes(), b'unit original')

    def test_preserve_is_write_once_and_protects_originals(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d) / 'fixture'; root.mkdir()
            for name, value in {'main.cu': b'unit fixture source', 'model/model.bin': b'unit fixture weights',
                                'result.png': b'unit fixture original', 'runs/full/metrics.json': b'{}'}.items():
                p = root / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(value)
            destination = root / 'baselines/v0'
            first = preserve(root, destination)
            self.assertTrue(first['complete'])
            self.assertEqual(preserve(root, destination), first)
            self.assertEqual((root / 'result.png').read_bytes(), b'unit fixture original')
            (root / 'model/model.bin').write_bytes(b'changed unit weights')
            with self.assertRaisesRegex(ValueError, 'differs'):
                preserve(root, destination)
            self.assertEqual((destination / 'artifacts/model/model.bin').read_bytes(), b'unit fixture weights')

    def test_missing_backup_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            with self.assertRaisesRegex(ValueError, 'absent'):
                preserve(root, root / 'backup')
            self.assertFalse((root / 'backup').exists())

    def test_selection_uses_time_only_and_requires_identical_outputs(self):
        # Fabricated timings are confined to this unit test.
        baseline = {'batch_median_ms': 80}
        rows = [dict(backend='fused', batch=2048, status='ok', identical_predictions=False, batch_median_ms=1, accuracy=1),
                dict(backend='lean', batch=1024, status='ok', identical_predictions=True, batch_median_ms=50, accuracy=.99),
                dict(backend='specialized', batch=512, status='failed', identical_predictions=True, batch_median_ms=2)]
        self.assertEqual(finalize.select_candidate(baseline, rows)['backend'], 'lean')
        rows[1]['batch_median_ms'] = 79.5
        self.assertEqual(finalize.select_candidate(baseline, rows)['backend'], 'v0')

    def test_timing_parser_rejects_invalid_values(self):
        for value in (0, -1, float('nan'), float('inf'), True):
            raw = json.dumps({'samples': 3, 'batch': 3, 'h2d_forward_d2h_ms': value}).encode()
            with self.assertRaises(ValueError):
                evaluate.timing_record(raw, 3)

    def fixture(self):
        # Structural renderer fixture, not actual network measurements.
        return {'measurement_origin': 'live_infer_subprocess', 'N': 10000, 'correct': 9894,
                'accuracy': .9894, 'passed': True, 'official_test_verified': True,
                'backend': 'v0', 'batch': 512, 'model_sha256': 'unit-model', 'images_sha256': 'unit-images',
                'labels_sha256': 'unit-labels', 'infer_sha256': 'unit-executable', 'predictions_sha256': 'unit-predictions',
                'batch_ms': [82., 83., 84.], 'test_time': {'value_ms': 83.}, 'timing_protocol': {}}

    def test_final_text_and_validation(self):
        fixture = self.fixture()
        self.assertEqual(evaluate.final_lines(fixture), ['Test Accuracy: 98.94%', 'Test Time: 83.000 ms'])
        for key, value in [('N', 9999), ('passed', False), ('official_test_verified', False), ('accuracy', .96)]:
            bad = copy.deepcopy(fixture); bad[key] = value
            with self.assertRaises(ValueError):
                evaluate.final_lines(bad)
        fixture['test_time']['value_ms'] = 1
        with self.assertRaises(ValueError):
            evaluate.final_lines(fixture)

    def test_final_renderer_is_bound_to_metrics_and_never_overwrites(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest('Pillow needed for renderer test')
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / 'unit-fixture.png'
            fixture = self.fixture()
            checksum = evaluate.render_final(fixture, path)
            self.assertEqual(checksum, sha(path))
            with Image.open(path) as image:
                self.assertEqual(image.size, (1000, 260))
                self.assertEqual(image.info['measurement_id'], evaluate.measurement_id(fixture))
            with self.assertRaisesRegex(ValueError, 'overwrite'):
                evaluate.render_final(fixture, path)
            self.assertEqual(sha(path), checksum)

if __name__ == '__main__':
    unittest.main()
