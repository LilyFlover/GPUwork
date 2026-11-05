"""CPU-only tests. Timing literals below are synthetic unit fixtures, not GPU results."""
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from statistics_tools import describe, compare, pair_order, percentile
from run_experiment import parse_predictions, parse_timing, verify_pins, captured_process
from export import source_bundle, PREFIX

EXP = pathlib.Path(__file__).resolve().parent

class Phase1Tests(unittest.TestCase):
    def test_statistics_keep_slow_samples(self):
        s = describe([1., 1., 1., 26., 33.], [100.] * 5)
        self.assertEqual(s['median_ms'], 1.)
        self.assertEqual(s['mean_ms'], 12.4)
        self.assertEqual(s['p95_ms'], 33.)
        self.assertEqual(s['gt_5_ms'], 2)
        self.assertEqual(s['gt_20_ms'], 2)
        self.assertEqual(len(s['gpu_ms']), 5)

    def test_statistics_reject_invalid_or_unpaired_values(self):
        for x in ([], [0], [-1], [True], [float('nan')], [float('inf')]):
            with self.assertRaises(ValueError):
                describe(x, [1] * len(x))
        with self.assertRaises(ValueError):
            describe([1], [1, 2])
        with self.assertRaises(ValueError):
            percentile([1], 0)

    def test_tail_regression_not_accepted(self):
        a = describe([2.] * 90 + [26.] * 11, [100.] * 101)
        b = describe([1.] * 90 + [33.] * 11, [100.] * 101)
        verdict = compare(a, b)
        self.assertTrue(verdict['median_improved'])
        self.assertFalse(verdict['tail_not_worse'])
        self.assertFalse(verdict['automatic_merge'])
        self.assertIn('do_not_merge', verdict['status'])
        small = describe([1., 2., 3.], [100.] * 3)
        self.assertIn('screening_only', compare(small, small)['status'])

    def test_interleaved_order_balanced(self):
        self.assertEqual(pair_order(0), ('reference', 'dense_argmax'))
        self.assertEqual(pair_order(1), ('dense_argmax', 'reference'))
        order = [x for i in range(101) for x in pair_order(i)]
        self.assertEqual(order.count('reference'), 101)
        self.assertEqual(order.count('dense_argmax'), 101)

    def test_stdout_contract(self):
        self.assertEqual(len(parse_predictions(b'0\n' * 10000)), 10000)
        for raw in (b'0\n' * 9999, b'0\n' * 10001, b'10\n' * 10000, b'log\n' + b'0\n' * 9999):
            with self.assertRaises(ValueError):
                parse_predictions(raw)

    def test_mean_and_max_regression_cannot_hide_behind_p95(self):
        a = describe([2.] * 100 + [30.], [100.] * 101)
        b = describe([1.] * 100 + [3000.], [100.] * 101)
        verdict = compare(a, b)
        self.assertTrue(verdict['median_improved'])
        self.assertTrue(verdict['tail_not_worse'])
        self.assertFalse(verdict['distribution_not_worse'])
        self.assertIn('do_not_merge', verdict['status'])

    def test_metadata_rejects_wrong_configuration(self):
        # Structural metadata fixture only; no executable benchmark is simulated.
        r = dict(samples=10000, batch=1024, backend='fused', variant='dense_argmax', phase1_schema=1,
                 warmup_samples=512, h2d_forward_d2h_ms=1., device_name='NVIDIA H20', kernels_per_batch=4)
        self.assertEqual(parse_timing(json.dumps(r).encode(), 'dense_argmax')['batch'], 1024)
        for key, value in [('samples', 9999), ('batch', 512), ('warmup_samples', 1024), ('variant', 'reference'),
                           ('device_name', 'unavailable'), ('kernels_per_batch', 5), ('h2d_forward_d2h_ms', float('nan'))]:
            bad = dict(r); bad[key] = value
            with self.assertRaises(ValueError):
                parse_timing(json.dumps(bad).encode(), 'dense_argmax')

    def test_missing_assets_fail_before_experiment(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                verify_pins(pathlib.Path(d))
            self.assertEqual(list(pathlib.Path(d).iterdir()), [])

    def test_process_time_and_raw_logs_are_real(self):
        # Run a harmless real CPU subprocess; do not manufacture GPU telemetry.
        with tempfile.TemporaryDirectory() as d:
            folder = pathlib.Path(d) / 'cpu-child'
            rc, out, err, elapsed = captured_process([sys.executable, '-c', 'print("unit child")'],
                                                    pathlib.Path(d), folder)
            self.assertEqual(rc, 0)
            self.assertEqual(out, b'unit child\n')
            self.assertEqual((folder / 'stdout.txt').read_bytes(), out)
            self.assertEqual(json.loads((folder / 'process.json').read_text())['process_ms'], elapsed)
            self.assertGreater(elapsed, 0)

    def test_timeout_terminates_child_and_keeps_failure_logs(self):
        with tempfile.TemporaryDirectory() as d:
            folder = pathlib.Path(d) / 'timed-out-unit-child'
            with self.assertRaises(subprocess.TimeoutExpired):
                captured_process([sys.executable, '-c', 'import time; time.sleep(30)'],
                                 pathlib.Path(d), folder, timeout=.1)
            record = json.loads((folder / 'process.json').read_text())
            self.assertNotEqual(record['returncode'], 0)
            self.assertIsNotNone(record['returncode'])
            self.assertTrue((folder / 'stdout.txt').is_file())
            self.assertTrue((folder / 'stderr.log').is_file())

    def test_source_bundle_is_additive_and_self_contained(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / 'unit-source.zip'
            result = source_bundle(p)
            self.assertFalse(result['contains_model_data_build_or_results'])
            with zipfile.ZipFile(p) as z:
                self.assertIsNone(z.testzip())
                self.assertTrue(all(name.startswith(PREFIX) for name in z.namelist()))
                self.assertIn(PREFIX + 'changes.patch', z.namelist())
                for line in z.read(PREFIX + 'SOURCE_SHA256SUMS').decode().splitlines():
                    expected, name = line.split('  ', 1)
                    self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(), expected)
                patch = pathlib.Path(d) / 'unit.patch'; patch.write_bytes(z.read(PREFIX + 'changes.patch'))
            # Verify the supplied additive patch can apply to an empty workspace.
            subprocess.run(['git', 'apply', '--check', str(patch)], cwd=d, check=True, capture_output=True)
            with self.assertRaises(ValueError):
                source_bundle(p)

if __name__ == '__main__':
    unittest.main()
