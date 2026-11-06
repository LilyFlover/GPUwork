"""Synthetic CPU-only tests for FUTURE explicit authorization. Not executed on delivery.
All numeric fixtures below are synthetic boundary cases, never experiment evidence.
"""
import hashlib
import importlib.util
import pathlib
import json
import subprocess
import sys
import tempfile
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


class SnapshotFaultTests(unittest.TestCase):
    """Source only: deterministic assertions; all filesystem effects are temporary."""

    def check_fault(self, target, effect):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / 'ledger.json'
            original = [{'synthetic_generation': 0}]
            driver.save_snapshot(path, original)
            before = path.read_bytes()
            with mock.patch(target, side_effect=effect):
                with self.assertRaises((OSError, driver.Interrupted)):
                    driver.save_snapshot(path, [{'synthetic_generation': 1}])
            self.assertEqual(path.read_bytes(), before)
            orphans = list(path.parent.glob('ledger.json.next-*'))
            self.assertEqual(len(orphans), 1)
            evidence = {p.name: p.read_bytes() for p in orphans}
            created_names = []
            real_mkstemp = driver.tempfile.mkstemp

            def record_name(*args, **kwargs):
                fd, name = real_mkstemp(*args, **kwargs)
                created_names.append(pathlib.Path(name).name)
                return fd, name

            with mock.patch.object(driver.tempfile, 'mkstemp', side_effect=record_name):
                driver.save_snapshot(path, [{'synthetic_generation': 2}])
            self.assertEqual(len(created_names), 1)
            self.assertNotIn(created_names[0], evidence)
            self.assertEqual({p.name: p.read_bytes() for p in orphans}, evidence)
            self.assertEqual(path.read_bytes(), driver.encode([{'synthetic_generation': 2}]))

    def test_interruption_after_temp_creation(self):
        self.check_fault('run_diagnostic.write_snapshot', driver.Interrupted('synthetic interruption'))

    def test_write_failure_preserves_partial_temp(self):
        def partial_write(stream, data):
            stream.write(b'synthetic partial bytes')
            stream.flush()
            raise OSError('synthetic write failure')
        self.check_fault('run_diagnostic.write_snapshot', partial_write)

    def test_fsync_failure_preserves_old_ledger(self):
        self.check_fault('run_diagnostic.os.fsync', OSError('synthetic fsync failure'))

    def test_replace_failure_preserves_old_ledger(self):
        self.check_fault('run_diagnostic.os.replace', OSError('synthetic replace failure'))

    def test_checkpoint_failure_still_attempts_other_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            run = pathlib.Path(directory)
            persist = mock.Mock(side_effect=OSError('synthetic checkpoint failure'))
            summary = mock.Mock(side_effect=lambda success: {'status': 'completed_awaiting_review'
                                                             if success else 'failed_incomplete'})
            self.assertFalse(driver.finalize_evidence(run, persist, lambda: None, summary, True, None))
            self.assertFalse((run / 'summary.json').exists())
            self.assertEqual(json.loads((run / 'partial_summary.json').read_text())['status'], 'failed_incomplete')
            self.assertEqual(json.loads((run / 'failure.json').read_text())['summary_status'], 'written')
            self.assertEqual(json.loads((run / 'partial_summary.json').read_text())['persistence'],
                             {'ledger_checkpoint': 'failed', 'history_append': 'written',
                              'errors_before_summary': [{'artifact': 'ledger_checkpoint', 'error_type': 'OSError'}]})
            summary.assert_called_once_with(False)

    def test_summary_storage_failure_still_attempts_failure_artifact(self):
        with tempfile.TemporaryDirectory() as directory:
            run = pathlib.Path(directory)
            real_exclusive = driver.exclusive

            def fail_summary(path, data):
                if path.name in ('summary.json', 'partial_summary.json'):
                    raise OSError('synthetic summary storage failure')
                return real_exclusive(path, data)

            with mock.patch.object(driver, 'exclusive', side_effect=fail_summary):
                self.assertFalse(driver.finalize_evidence(run, lambda: None, lambda: None,
                                                         lambda _: {}, True, None))
            failure = json.loads((run / 'failure.json').read_text())
            self.assertEqual(failure['summary_status'], 'failed')
            self.assertEqual([e['artifact'] for e in failure['persistence_errors']],
                             ['summary.json', 'partial_summary.json'])

    def test_failure_artifact_error_does_not_prevent_partial_summary(self):
        with tempfile.TemporaryDirectory() as directory:
            run = pathlib.Path(directory)
            real_exclusive = driver.exclusive

            def fail_failure(path, data):
                if path.name == 'failure.json':
                    raise OSError('synthetic failure artifact error')
                return real_exclusive(path, data)

            with mock.patch.object(driver, 'exclusive', side_effect=fail_failure):
                self.assertFalse(driver.finalize_evidence(run, lambda: None, lambda: None,
                                                         lambda _: {'status': 'failed_incomplete'},
                                                         False, 'Interrupted'))
            self.assertTrue((run / 'partial_summary.json').exists())


class HistoryFaultTests(unittest.TestCase):
    """FDR-04 synthetic source only. No runtime, GPU or actual experiment data."""

    def test_partial_history_then_finalizer_preserves_tail_and_reports_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            run = pathlib.Path(directory)
            history_path = run / 'ledger_history.jsonl'
            history = driver.HistoryJournal(history_path)
            ledger = [{'id': 'synthetic-entry', 'generation': 0}]
            driver.save_snapshot(run / 'ledger.json', ledger)
            history.append_checkpoint(ledger)
            complete_prefix = history_path.read_bytes()
            saved_signatures = dict(history.signatures)
            ledger[0]['generation'] = 1
            real_open = pathlib.Path.open

            class TornAppend:
                def __enter__(self):
                    self.stream = real_open(history_path, 'a', encoding='utf-8', newline='\n')
                    return self

                def write(self, line):
                    # No newline: emulate a prefix reaching storage before failure.
                    self.stream.write(line[:len(line) // 2])
                    self.stream.flush()
                    raise OSError('synthetic torn history write')

                def __exit__(self, *args):
                    self.stream.close()

            def open_with_torn_history(path, *args, **kwargs):
                if path == history_path and args and args[0] == 'a':
                    return TornAppend()
                return real_open(path, *args, **kwargs)

            with mock.patch.object(pathlib.Path, 'open', new=open_with_torn_history):
                with self.assertRaises(OSError):
                    history.append_checkpoint(ledger)
            torn_bytes = history_path.read_bytes()
            self.assertTrue(torn_bytes.startswith(complete_prefix))
            self.assertGreater(len(torn_bytes), len(complete_prefix))
            self.assertFalse(torn_bytes.endswith(b'\n'))
            self.assertTrue(history.failed)
            self.assertEqual(history.signatures, saved_signatures)
            ledger[0]['generation'] = 2

            def forbid_history_reopen(path, *args, **kwargs):
                if path == history_path:
                    self.fail('latched history must not be reopened by finalizer')
                return real_open(path, *args, **kwargs)

            def summary(success):
                return {'status': 'completed_awaiting_review' if success else 'failed_incomplete'}

            with mock.patch.object(pathlib.Path, 'open', new=forbid_history_reopen):
                self.assertFalse(driver.finalize_evidence(
                    run, lambda: driver.save_snapshot(run / 'ledger.json', ledger),
                    lambda: history.append_checkpoint(ledger), summary, False, 'OSError'))
            self.assertEqual(history_path.read_bytes(), torn_bytes)
            self.assertEqual((run / 'ledger.json').read_bytes(), driver.encode(ledger))
            self.assertFalse((run / 'summary.json').exists())
            partial = json.loads((run / 'partial_summary.json').read_text(encoding='utf-8'))
            failure = json.loads((run / 'failure.json').read_text(encoding='utf-8'))
            self.assertEqual(partial['status'], 'failed_incomplete')
            for outcome in (partial['persistence'], failure['persistence']):
                self.assertEqual(outcome['ledger_checkpoint'], 'written')
                self.assertEqual(outcome['history_append'], 'failed')
            self.assertEqual(failure['summary_status'], 'written')
            self.assertEqual(failure['persistence_errors'],
                             [{'artifact': 'ledger_history', 'error_type': 'HistoryPersistenceError'}])

    def test_fsync_failure_latches_even_with_newline_terminated_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / 'ledger_history.jsonl'
            history = driver.HistoryJournal(path)
            ledger = [{'id': 'synthetic-entry'}]
            with mock.patch.object(driver.os, 'fsync', side_effect=OSError('synthetic fsync failure')):
                with self.assertRaises(OSError):
                    history.append_checkpoint(ledger)
            original = path.read_bytes()
            self.assertTrue(history.failed)
            with mock.patch.object(pathlib.Path, 'open', side_effect=AssertionError('must not reopen')):
                with self.assertRaises(driver.HistoryPersistenceError):
                    history.append_checkpoint(ledger)
            self.assertEqual(path.read_bytes(), original)

    def test_existing_incomplete_tail_blocks_append_before_write_and_finalizer(self):
        with tempfile.TemporaryDirectory() as directory:
            run = pathlib.Path(directory)
            path = run / 'ledger_history.jsonl'
            original = b'{"synthetic_complete":true}\n{"synthetic_partial":'
            path.write_bytes(original)
            history = driver.HistoryJournal(path)
            ledger = [{'id': 'synthetic-entry', 'generation': 1}]
            real_open = pathlib.Path.open

            def forbid_append_open(target, *args, **kwargs):
                if target == path and args and args[0] == 'a':
                    self.fail('incomplete tail must be rejected before append-mode open')
                return real_open(target, *args, **kwargs)

            def summary(success):
                return {'status': 'completed_awaiting_review' if success else 'failed_incomplete'}

            with mock.patch.object(pathlib.Path, 'open', new=forbid_append_open):
                with self.assertRaises(driver.HistoryPersistenceError):
                    history.append_checkpoint(ledger)
                self.assertTrue(history.failed)
                self.assertEqual(history.signatures, {})
                self.assertFalse(driver.finalize_evidence(
                    run, lambda: driver.save_snapshot(run / 'ledger.json', ledger),
                    lambda: history.append_checkpoint(ledger), summary, False, 'HistoryPersistenceError'))
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual((run / 'ledger.json').read_bytes(), driver.encode(ledger))
            self.assertFalse((run / 'summary.json').exists())
            for name in ('partial_summary.json', 'failure.json'):
                record = json.loads((run / name).read_text(encoding='utf-8'))
                self.assertEqual(record['status'], 'failed_incomplete')
                self.assertEqual(record['persistence']['ledger_checkpoint'], 'written')
                self.assertEqual(record['persistence']['history_append'], 'failed')

    def test_missing_or_empty_history_and_complete_lf_record_allow_append(self):
        for initial in ('missing', 'empty'):
            with self.subTest(initial=initial), tempfile.TemporaryDirectory() as directory:
                path = pathlib.Path(directory) / 'ledger_history.jsonl'
                if initial == 'empty':
                    path.write_bytes(b'')
                history = driver.HistoryJournal(path)
                ledger = [{'id': 'synthetic-entry', 'generation': 0}]
                history.append_checkpoint(ledger)
                first = path.read_bytes()
                first_signatures = dict(history.signatures)
                self.assertTrue(first.endswith(b'\n'))
                ledger[0]['generation'] = 1
                history.append_checkpoint(ledger)
                combined = path.read_bytes()
                self.assertTrue(combined.startswith(first))
                self.assertEqual(combined.count(b'\n'), 2)
                self.assertTrue(combined.endswith(b'\n'))
                self.assertFalse(history.failed)
                self.assertNotEqual(history.signatures, first_signatures)


if __name__ == '__main__':
    unittest.main()
