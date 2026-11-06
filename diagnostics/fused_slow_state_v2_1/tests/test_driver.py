"""Synthetic CPU-only tests for FUTURE explicit authorization. Not executed on delivery.
All numeric fixtures below are synthetic boundary cases, never experiment evidence.
"""
import hashlib
import importlib.util
import pathlib
import subprocess
import sys
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import protocol
import run_diagnostic as driver


class ProtocolTests(unittest.TestCase):
    def test_literal_schedules(self):
        for phase, pairs, count_ab in (('pilot', 12, 6), ('window1', 101, 51), ('window2', 101, 50)):
            csv, expected = protocol.SCHEDULES[phase]
            self.assertEqual(hashlib.sha256(csv.encode('ascii')).hexdigest(), expected)
            self.assertEqual(len(csv.strip().split(',')), pairs)
            self.assertEqual(csv.strip().split(',').count('AB'), count_ab)
            self.assertTrue(csv.endswith('\n') and not csv.endswith('\n\n'))

    def test_state_boundaries_and_quantiles(self):
        self.assertEqual([driver.classify(x) for x in (4.99, 5, 20, 20.01)], list('FMMS'))
        result = driver.distribution([1, 2, 3, 4])
        self.assertEqual((result['q1'], result['q3'], result['p95']), (1, 3, 4))
        self.assertIsNone(driver.distribution([1])['sample_sd'])

    def test_zero_denominator(self):
        result = driver.paired_values(dict.fromkeys(driver.METRICS, 0), dict.fromkeys(driver.METRICS, 2))
        for entry in result.values():
            self.assertIsNone(entry['B_over_A'])
            self.assertEqual(entry['ratio_status'], 'zero_denominator')
            self.assertEqual(entry['B_minus_A'], 2)

    def test_nonfinite_rejected(self):
        for value in (float('nan'), float('inf'), -1, True, None):
            with self.assertRaises(ValueError):
                driver.number(value)
        self.assertEqual(driver.number(-1, nonnegative=False), -1)

    def test_environment_redaction_and_blocking(self):
        value = protocol.environment({'CUDA_CACHE_PATH': '/synthetic/private/path', 'CUDA_VISIBLE_DEVICES': ''})
        self.assertEqual(value['CUDA_CACHE_PATH'], {'state': 'set', 'value': None})
        self.assertEqual(value['CUDA_VISIBLE_DEVICES']['state'], 'set_empty')
        with self.assertRaises(ValueError):
            protocol.environment({'CUDA_LAUNCH_BLOCKING': '1'})
        with self.assertRaisesRegex(ValueError, 'redacted'):
            protocol.environment({'CUDA_MODULE_LOADING': 'SYNTHETIC_SECRET'})

    def test_invalid_predictions_never_accepted(self):
        for out in (b'', b'0\n' * 9999, b'0\n' * 10001, b'10\n' * 10000, b'x\n' * 10000):
            with self.assertRaises(ValueError):
                driver.validate_output(out, b'{}', 'A', {}, {}, [0] * 10000)

    def test_optional_identity_policy(self):
        missing = {'status': 'unavailable', 'value': None, 'return_code': 1}
        driver.optional_identity(missing, 'allow_unavailable_with_explicit_review')
        with self.assertRaises(ValueError):
            driver.optional_identity(missing, 'require_available')

    @mock.patch.object(driver.subprocess, 'Popen')
    def test_nonzero_exit_keeps_raw(self, popen):
        child = popen.return_value
        child.communicate.return_value = (b'partial output', b'synthetic error')
        child.returncode = 7
        entry = {}
        out, err = driver.invoke(entry, ['synthetic_infer'], {})
        self.assertEqual((out, err), (b'partial output', b'synthetic error'))
        self.assertEqual(entry['status'], 'failed')
        self.assertEqual(entry['return_code'], 7)
        self.assertEqual(popen.call_args.kwargs['start_new_session'], True)
        self.assertEqual(child.communicate.call_args.kwargs['timeout'], 180)
        self.assertEqual(popen.call_count, 1)

    @mock.patch.object(driver, 'terminate_child', return_value=(b'partial', b'timeout'))
    @mock.patch.object(driver.subprocess, 'Popen')
    def test_timeout_no_retry(self, popen, terminate):
        child = popen.return_value
        child.communicate.side_effect = subprocess.TimeoutExpired('synthetic', 180)
        child.returncode = -15
        entry = {}
        self.assertEqual(driver.invoke(entry, ['synthetic_infer'], {})[0], b'partial')
        self.assertEqual(entry['failure'], 'timeout_180_seconds')
        self.assertEqual(entry['status'], 'failed')
        self.assertEqual(popen.call_count, 1)
        terminate.assert_called_once_with(child)


if __name__ == '__main__':
    unittest.main()
