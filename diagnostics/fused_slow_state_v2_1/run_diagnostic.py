#!/usr/bin/env python3
"""Future separately approved one-phase experiment driver. No build, retry or chaining."""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
import pathlib
import re
import signal
import statistics
import struct
import subprocess
import sys
import tempfile
import time

# Fail before importing project helpers, parsing arguments or creating a run directory.
if sys.version_info < (3, 9):
    raise SystemExit('diagnostic driver requires Python >=3.9; no phase started')

from protocol import (BASE, RAW_MD5, REQUEST, ROOT, SCHEDULES, build_evidence,
                      check_descriptor, descriptor, environment, need, read_json,
                      sha, sources)

METRICS = ('full_path_ms', 'enqueue_ms', 'completion_wait_ms', 'process_ms')
STAGES = ('h2d', 'conv1_relu_pool', 'conv2_relu_pool', 'fc1_relu', 'fc2', 'argmax', 'd2h')


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8')


def exclusive(path, data):
    with path.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def write_snapshot(stream, data):
    stream.write(data)
    stream.flush()
    os.fsync(stream.fileno())


def save_snapshot(path, value):
    # mkstemp reserves a distinct name with exclusive creation. Never clean up an
    # orphan: partial/complete temporary bytes are evidence, not a reusable slot.
    fd, name = tempfile.mkstemp(prefix=path.name + '.next-', dir=path.parent)
    with os.fdopen(fd, 'wb') as stream:
        write_snapshot(stream, encode(value))
    os.replace(name, path)
    # File fsync + same-directory atomic replacement, NOT directory-fsync/power-
    # loss durability. Storage errors still propagate to independent finalization.


class HistoryPersistenceError(Exception):
    pass


def require_complete_history_tail(path):
    """Read only: an existing nonempty history must end in LF before any append."""
    try:
        stream = path.open('rb')
    except FileNotFoundError:
        return  # A new history file has no prior tail to damage.
    with stream:
        if stream.seek(0, os.SEEK_END):
            stream.seek(-1, os.SEEK_END)
            if stream.read(1) != b'\n':
                raise HistoryPersistenceError('history tail lacks newline; append blocked')


class HistoryJournal:
    """One run's append-only history; an uncertain tail is terminal, never repaired."""

    def __init__(self, path):
        self.path = path
        self.signatures = {}
        self.failed = False

    def append_checkpoint(self, ledger):
        if self.failed:
            # Do not even reopen a file whose last append might be incomplete.
            raise HistoryPersistenceError('history append disabled after prior failure')
        try:
            require_complete_history_tail(self.path)
            changed, pending = [], {}
            for entry in ledger:
                signature = hashlib.sha256(encode(entry)).hexdigest()
                if self.signatures.get(entry['id']) != signature:
                    changed.append(entry)
                    pending[entry['id']] = signature
            line = json.dumps({'utc': utc(), 'changed_entries': changed},
                              ensure_ascii=False, allow_nan=False) + '\n'
            with self.path.open('a', encoding='utf-8', newline='\n') as stream:
                if stream.write(line) != len(line):
                    raise OSError('short history write')
                stream.flush()
                os.fsync(stream.fileno())
            self.signatures.update(pending)
        except BaseException:
            # Covers partial write/flush/fsync/close/interruption. Even a failure
            # with apparently complete bytes is uncertain: preserve and latch.
            self.failed = True
            raise


def finalize_evidence(run, snapshot, append_history, make_summary, completed, phase_error):
    """Attempt independent artifacts even if a checkpoint or another write fails."""
    errors = []

    def attempt(artifact, action):
        try:
            action()
            return True
        except (Exception, KeyboardInterrupt) as error:
            errors.append({'artifact': artifact, 'error_type': type(error).__name__})
            return False

    ledger_ok = attempt('ledger_checkpoint', snapshot)
    history_ok = attempt('ledger_history', append_history)
    persistence = {'ledger_checkpoint': 'written' if ledger_ok else 'failed',
                   'history_append': 'written' if history_ok else 'failed'}
    completed = completed and phase_error is None and ledger_ok and history_ok

    def summary_write(name, success):
        summary = make_summary(success)
        summary['persistence'] = dict(persistence, errors_before_summary=list(errors))
        exclusive(run / name, encode(summary))

    summary_ok = attempt('summary.json' if completed else 'partial_summary.json',
                         lambda: summary_write('summary.json' if completed else 'partial_summary.json', completed))
    if not summary_ok and completed:
        completed = False
        summary_ok = attempt('partial_summary.json', lambda: summary_write('partial_summary.json', False))
    if phase_error is not None or errors:
        # This attempt is independent of both checkpoint and summary persistence.
        attempt('failure.json', lambda: exclusive(run / 'failure.json', encode({
            'status': 'failed_incomplete', 'error_type': phase_error or 'PersistenceFailure',
            'utc': utc(), 'automatic_retry': False, 'persistence_errors': list(errors),
            'persistence': persistence,
            'summary_status': 'written' if summary_ok else 'failed'})))
    if errors:
        print('evidence persistence incomplete; inspect surviving artifacts; no retry', file=sys.stderr)
    return completed and summary_ok and not errors


def number(value, nonnegative=True):
    need(type(value) in (float, int) and math.isfinite(value), 'invalid numeric timing/property')
    if nonnegative:
        need(value >= 0, 'negative duration/property')
    return value


def optional_identity(item, policy):
    need(isinstance(item, dict) and type(item.get('return_code')) is int, 'missing optional query result')
    if item.get('status') == 'available':
        need(item['return_code'] == 0 and isinstance(item.get('value'), str) and item['value'],
             'invalid available device identity')
    else:
        need(item.get('status') == 'unavailable' and item.get('value') is None and
             policy == 'allow_unavailable_with_explicit_review', 'optional identity unavailable/unapproved')


def validate_output(out, err, variant, expected_env, approval, labels):
    need(len(out) > 0 and all(c in b'0123456789 \t\r\n' for c in out), 'non-integer stdout')
    tokens = out.split()
    need(len(tokens) == 10000 and all(len(t) == 1 and b'0' <= t <= b'9' for t in tokens),
         'prediction count/range wrong')
    predictions = [int(t) for t in tokens]
    correct = sum(a == b for a, b in zip(predictions, labels))
    need(correct == 9894 and correct / 10000 >= .96, 'accuracy differs from 9894/10000')
    # Success stderr is exactly one JSON record. CUDA failure stderr/extra logs fail closed.
    record = json.loads(err.decode('utf-8'), parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite JSON')))
    need(isinstance(record, dict), 'missing structured diagnostic record')
    fixed = {'record_type': 'fused_diagnostic', 'schema_version': 1, 'variant': variant,
             'source_base_commit': BASE, 'backend': 'fused', 'N': 10000, 'batch': 512,
             'warmup_samples': 512, 'measured_batches': 20, 'tail_batch_size': 272,
             'stream_count': 1, 'stream_flags': 'cudaStreamNonBlocking',
             'event_flags': 'cudaEventDefault', 'total_event_count': 2,
             'stage_count': 0 if variant == 'A' else 160, 'shared_host_timestamps': True}
    for key, value in fixed.items():
        need(record.get(key) == value and type(record.get(key)) == type(value), 'runtime identity mismatch: ' + key)
    for key in METRICS[:-1]:
        number(record.get(key))
    need(record['full_path_ms'] > 0 and record.get('h2d_forward_d2h_ms') == record['full_path_ms'],
         'total metric/alias mismatch')
    need(record.get('environment') == expected_env, 'child/parent environment mismatch')
    device = record.get('device')
    need(isinstance(device, dict), 'missing device metadata')
    for key in ('logical_ordinal', 'visible_device_count', 'cc_major', 'cc_minor', 'sm_count',
                'total_global_memory_bytes', 'async_engine_count', 'concurrent_kernels',
                'unified_addressing', 'compute_mode', 'cuda_runtime_version', 'cuda_driver_api_version'):
        need(type(device.get(key)) is int, 'missing/inexact device property: ' + key)
        number(device[key])
    need(device['logical_ordinal'] < device['visible_device_count'] and device['sm_count'] > 0 and
         device['total_global_memory_bytes'] > 0 and device['cuda_runtime_version'] > 0 and
         device['cuda_driver_api_version'] > 0, 'invalid device/runtime identity')
    need(device.get('nvidia_package_release') is None and
         device.get('nvidia_package_release_status') == 'not_queried', 'package/API version confused')
    for key, value in approval['expected_device'].items():
        need(device.get(key) == value, 'device differs from owner-approved constraint: ' + key)
    for key in ('uuid', 'pci_bus_id'):
        optional_identity(device.get(key), approval['optional_identity_policy'])
    if variant == 'A':
        need(all(record.get(key) is None for key in ('stage_times', 'stage_sum_ms', 'timeline_residual_ms')),
             'A contains stage instrumentation')
    else:
        stages = record.get('stage_times')
        need(isinstance(stages, list) and len(stages) == 140, 'missing stage intervals')
        total = 0.0
        for i, stage in enumerate(stages):
            batch, position = divmod(i, 7)
            need(stage.get('batch_index') == batch and stage.get('batch_size') == (272 if batch == 19 else 512)
                 and stage.get('stage') == STAGES[position], 'stage boundary/order/tail mismatch')
            total += number(stage.get('ms'))
        number(record.get('stage_sum_ms'))
        number(record.get('timeline_residual_ms'), nonnegative=False)
        need(math.isclose(record['stage_sum_ms'], total, rel_tol=1e-9, abs_tol=1e-9) and
             math.isclose(record['timeline_residual_ms'], record['full_path_ms'] - total,
                          rel_tol=1e-9, abs_tol=1e-9), 'stage sum/signed residual mismatch')
    return record, {'count': 10000, 'correct': correct, 'accuracy_percent': correct / 100,
                    'vector_sha256': hashlib.sha256(struct.pack('<10000i', *predictions)).hexdigest(),
                    'stdout_sha256': hashlib.sha256(out).hexdigest()}


def classify(value):
    return 'F' if value < 5 else ('S' if value > 20 else 'M')


def distribution(values):
    if not values:
        return {'n': 0}
    ordered = sorted(values)
    def quantile(p):
        return ordered[max(0, math.ceil(p * len(ordered)) - 1)]
    q1, q3 = quantile(.25), quantile(.75)
    return {'n': len(values), 'mean': statistics.mean(values), 'median': statistics.median(values),
            'sample_sd': statistics.stdev(values) if len(values) > 1 else None,
            'q1': q1, 'q3': q3, 'iqr': q3 - q1, 'p90': quantile(.90), 'p95': quantile(.95),
            'min': ordered[0], 'max': ordered[-1], 'quantile_method': 'nearest_rank'}


def paired_values(a, b):
    return {key: {'A': a[key], 'B': b[key], 'B_minus_A': b[key] - a[key],
                  'B_over_A': b[key] / a[key] if a[key] != 0 else None,
                  'ratio_status': 'available' if a[key] != 0 else 'zero_denominator'} for key in METRICS}


def summarize(ledger, phase, completed, approval):
    recorded = [entry for entry in ledger if entry['role'] == 'measurement' and entry['status'] == 'valid']
    counts = {state: sum(entry['status'] == state for entry in ledger)
              for state in ('not_started', 'started', 'completed', 'valid', 'failed')}
    variants = {}
    for variant in ('A', 'B'):
        entries = [entry for entry in recorded if entry['variant'] == variant]
        variants[variant] = {key: distribution([entry['timing'][key] for entry in entries]) for key in METRICS}
        variants[variant]['full_path_states'] = {state: sum(classify(entry['timing']['full_path_ms']) == state
                                                           for entry in entries) for state in 'FMS'}
        variants[variant]['full_path_state_proportions'] = {
            state: variants[variant]['full_path_states'][state] / len(entries) if entries else None for state in 'FMS'}
    table = {a + b: 0 for a in 'FMS' for b in 'FMS'}
    pairs = []
    for pair in sorted({entry['pair'] for entry in ledger}):
        entries = [entry for entry in ledger if entry['pair'] == pair]
        if len(entries) != 4 or any(entry['status'] != 'valid' for entry in entries):
            continue
        measures = {entry['variant']: entry for entry in entries if entry['role'] == 'measurement'}
        a, b = measures['A'], measures['B']
        state = classify(a['timing']['full_path_ms']) + classify(b['timing']['full_path_ms'])
        table[state] += 1
        pairs.append({'pair': pair, 'order': a['order'], 'state': state,
                      'metrics': paired_values(a['timing'], b['timing']),
                      'process_sequence': [entry['id'] for entry in entries],
                      'sequence_gaps_ms': [(entries[i]['start_monotonic_ns'] - entries[i-1]['end_monotonic_ns']) / 1e6
                                           for i in range(1, 4)],
                      'A_start_utc': a['start_utc'], 'A_end_utc': a['end_utc'],
                      'B_start_utc': b['start_utc'], 'B_end_utc': b['end_utc']})
    discrepancy = any(p['state'][0] != p['state'][1] or
                      abs(p['metrics']['full_path_ms']['B_minus_A']) >
                      approval['pilot_relative_difference_threshold'] * p['metrics']['full_path_ms']['A']
                      for p in pairs)
    pair_distributions = {key: {
        'B_minus_A': distribution([p['metrics'][key]['B_minus_A'] for p in pairs]),
        'B_over_A': distribution([p['metrics'][key]['B_over_A'] for p in pairs
                                  if p['metrics'][key]['B_over_A'] is not None]),
        'zero_denominator_count': sum(p['metrics'][key]['B_over_A'] is None for p in pairs)} for key in METRICS}
    return {'schema_version': 1, 'phase': phase,
            'status': 'completed_awaiting_review' if completed else 'failed_incomplete',
            'pilot_feasibility_status': ('feasibility_complete' if completed else 'incomplete') if phase == 'pilot' else None,
            'pilot_observation': ('observed_discrepancy' if discrepancy else
                                  ('no_obvious_discrepancy_observed_in_pilot' if completed else
                                   'incomplete_pilot_no_acceptance')) if phase == 'pilot' else None,
            'slow_state_observed': any(classify(e['timing']['full_path_ms']) == 'S' for e in recorded),
            'ledger_counts': counts, 'valid_recorded_count': len(recorded),
            'complete_pair_count': len(pairs), 'incomplete_pair_count': len(ledger) // 4 - len(pairs),
            'warmups_in_statistics': False, 'per_variant': variants, 'states_A_rows_B_columns': table,
            'both_fast': table['FF'], 'both_slow': table['SS'],
            'A_only_slow': table['SF'] + table['SM'], 'B_only_slow': table['FS'] + table['MS'],
            'middle_cells': {key: value for key, value in table.items() if 'M' in key},
            'paired': pairs, 'paired_distributions': pair_distributions,
            'interpretation': 'Feasibility/observations only. No causal cost, unbiasedness, historical-root-cause or next-phase approval.'}


class Interrupted(Exception):
    pass


def interrupted(signum, frame):
    raise Interrupted('driver interruption')


def terminate_child(child):
    # Own process session only. No GPU reset, pkill, global process termination or cleanup.
    if child.poll() is None:
        try:
            os.killpg(child.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    try:
        return child.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        return child.communicate()


def invoke(entry, command, env):
    entry.update(status='started', command=command, start_utc=utc(), start_monotonic_ns=time.perf_counter_ns())
    child = None
    out, err = b'', b''
    try:
        child = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, env=env, start_new_session=True)
        try:
            out, err = child.communicate(timeout=180)
            entry['end_monotonic_ns'] = time.perf_counter_ns()
            entry['status'] = 'completed'
        except subprocess.TimeoutExpired:
            entry['failure'] = 'timeout_180_seconds'
            out, err = terminate_child(child)
            entry['status'] = 'failed'
        except (KeyboardInterrupt, Interrupted):
            entry['failure'] = 'interrupted'
            out, err = terminate_child(child)
            entry['status'] = 'failed'
        entry['return_code'] = child.returncode
        if child.returncode != 0:
            entry.update(status='failed', failure=entry.get('failure', 'nonzero_exit'))
    except (OSError, KeyboardInterrupt, Interrupted):
        if child is not None:
            out, err = terminate_child(child)
            entry['return_code'] = child.returncode
        entry.update(status='failed', failure='spawn_or_interruption')
    finally:
        if 'end_monotonic_ns' not in entry:
            entry['end_monotonic_ns'] = time.perf_counter_ns()
        entry['end_utc'] = utc()
        entry['process_ms'] = (entry['end_monotonic_ns'] - entry['start_monotonic_ns']) / 1e6
        entry['captured_stdout_sha256'] = hashlib.sha256(out).hexdigest()
        entry['captured_stderr_sha256'] = hashlib.sha256(err).hexdigest()
    return out, err


def validate_assets(manifest, args):
    actual = {'images': descriptor(args.images), 'labels': descriptor(args.labels),
              'model': descriptor(args.model_dir / 'model.bin'),
              'official_manifest': descriptor(args.official_manifest)}
    need(actual == manifest['assets'], 'asset identity differs from approved build manifest')
    need(actual['images']['size'] == 31360000 and actual['labels']['size'] == 40000 and
         actual['model']['size'] == 82108, 'asset lengths do not match full official test/model')
    official = read_json(args.official_manifest)
    test = official['splits']['test']
    need(official.get('raw_md5') == RAW_MD5, 'official raw provenance manifest missing/mismatched')
    need(all(test.get(key) == value for key, value in {'N': 10000, 'C': 1, 'H': 28, 'W': 28, 'K': 10}.items()),
         'official test shape mismatch')
    need(test['images_sha256'] == actual['images']['sha256'] and
         test['labels_sha256'] == actual['labels']['sha256'], 'official converted file hash mismatch')
    labels = struct.unpack('<10000i', args.labels.read_bytes())
    need(all(0 <= x <= 9 for x in labels), 'invalid label vector')
    return labels


def verify_stable(manifest, args):
    need(sources() == manifest['diagnostic_sources'], 'source changed')
    validate_assets(manifest, args)
    for item in manifest['executables'].values():
        check_descriptor(item)
    check_descriptor(manifest['toolchain_attestation'])
    need(build_evidence(manifest['build_directory'], manifest['toolchain']) == manifest['build_evidence'],
         'build evidence changed')
    need(sha(args.build_manifest) == args.build_manifest_sha and sha(args.approval_file) == args.approval_sha,
         'build manifest/approval changed during phase')


def preflight(args):
    need(os.name == 'posix', 'future approved Linux run required')
    manifest = read_json(args.build_manifest)
    need(manifest.get('schema_version') == 1 and manifest.get('kind') == 'fused_diagnostic_build' and
         manifest.get('request_id') == REQUEST and manifest.get('source_base_commit') == BASE and
         manifest.get('status') == 'captured_awaiting_independent_review', 'invalid build manifest')
    need(re.fullmatch(r'[0-9a-f]{40}', manifest.get('implementation_commit', '')) and
         manifest.get('source_review_reference'), 'missing implementation revision/review reference')
    need(manifest.get('settings') == {'N': 10000, 'batch': 512, 'backend': 'fused', 'warmup_samples': 512},
         'runtime settings mismatch')
    for variant, path in (('A', args.a), ('B', args.b)):
        need(descriptor(path) == manifest['executables'][variant] and os.access(path, os.X_OK), 'executable mismatch')
        need(path.resolve().parent == pathlib.Path(manifest['build_directory']), 'executable outside isolated build')
    need(manifest['executables']['A']['sha256'] != manifest['executables']['B']['sha256'], 'identical A/B executable bytes')
    env = os.environ.copy()
    env.update(CNN_BACKEND='fused', CNN_INFER_BATCH='512', COURSE_MODEL_DIR=str(args.model_dir.resolve(strict=True)))
    expected_env = environment(env)
    need(expected_env == manifest['environment'], 'CUDA environment changed since manifest capture')
    approval = read_json(args.approval_file)
    args.build_manifest_sha, args.approval_sha = sha(args.build_manifest), sha(args.approval_file)
    order_csv, order_sha = SCHEDULES[args.phase]
    need(hashlib.sha256(order_csv.encode('ascii')).hexdigest() == order_sha, 'pre-registered order corrupt')
    need(approval.get('status') == 'owner_approved' and approval.get('phase') == args.phase and
         approval.get('build_manifest_sha256') == args.build_manifest_sha and
         approval.get('order_csv_sha256') == order_sha and approval.get('review_reference'),
         'explicit phase-specific owner approval and independent build review required')
    need(approval.get('run_id') == args.run_dir.name and approval.get('approved_environment') == expected_env,
         'approval run/environment binding mismatch')
    need(approval.get('optional_identity_policy') in ('require_available', 'allow_unavailable_with_explicit_review'),
         'explicit optional-identity policy required')
    if approval['optional_identity_policy'] == 'allow_unavailable_with_explicit_review':
        need(approval.get('optional_identity_unavailability_review'), 'missing optional-identity review reference')
    need(isinstance(approval.get('expected_device'), dict) and approval['expected_device'].get('name') == 'NVIDIA H20'
         and approval['expected_device'].get('cc_major') == 9 and approval['expected_device'].get('cc_minor') == 0,
         'explicit H20 device constraints required')
    threshold = approval.get('pilot_relative_difference_threshold')
    need(type(threshold) in (int, float) and math.isfinite(threshold) and threshold > 0,
         'predeclared descriptive paired-difference threshold required (not acceptance threshold)')
    if args.phase != 'pilot':
        need(approval.get('prior_phase') == ('pilot' if args.phase == 'window1' else 'window1') and
             approval.get('prior_phase_review_reference'), 'prior phase separate review required')
        check_descriptor(approval['prior_summary'])
        prior = read_json(approval['prior_summary']['path'])
        need(prior['phase'] == approval['prior_phase'] and prior['status'] == 'completed_awaiting_review' and
             prior.get('build_manifest_sha256') == args.build_manifest_sha and
             prior.get('complete_pair_count') == (12 if args.phase == 'window1' else 101) and
             prior.get('order_csv_sha256') == SCHEDULES[approval['prior_phase']][1],
             'prior phase not complete/reviewable or frozen build differs')
    verify_stable(manifest, args)
    return manifest, approval, env, expected_env, validate_assets(manifest, args), order_csv, order_sha



def verify_logs(run, ledger):
    for entry in ledger:
        if 'captured_stdout_sha256' in entry:
            try:
                need(sha(run / (entry['id'] + '.stdout')) == entry['captured_stdout_sha256'] and
                     sha(run / (entry['id'] + '.stderr')) == entry['captured_stderr_sha256'],
                     'raw log lost/changed')
            except BaseException:
                entry.update(status='failed', failure='raw_log_missing_or_changed')
                raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--phase', required=True, choices=tuple(SCHEDULES))
    for name in ('a', 'b', 'build-manifest', 'approval-file', 'images', 'labels', 'model-dir', 'official-manifest', 'run-dir'):
        p.add_argument('--' + name, required=True, type=pathlib.Path)
    args = p.parse_args()
    # No subprocess is used by preflight; no device probing, compilation or hidden inference.
    manifest, approval, env, expected_env, labels, order_csv, order_sha = preflight(args)
    run = args.run_dir.absolute()
    need(run.parent.resolve() == ROOT / 'runs' and run.name not in ('.', '..') and not run.is_symlink(),
         'new run must be a direct child of isolated runs directory')
    run.parent.mkdir(exist_ok=True)
    run.mkdir()  # exclusive; existing file/directory always fails, no resume
    ledger = []
    for pair, order in enumerate(order_csv.strip().split(','), 1):
        for variant in order:
            for role in ('external_warmup', 'measurement'):
                index = len(ledger) + 1
                ledger.append({'id': f'p{pair:03d}-{variant}-{role}', 'sequence': index,
                               'pair': pair, 'variant': variant, 'role': role, 'order': order,
                               'status': 'not_started', 'return_code': None})
    exclusive(run / 'order.csv', order_csv.encode('ascii'))
    exclusive(run / 'build_manifest.json', encode(manifest))
    exclusive(run / 'approval.json', encode(approval))
    exclusive(run / 'run_manifest.json', encode({'schema_version': 1, 'kind': 'fused_diagnostic_run',
        'request_id': REQUEST, 'phase': args.phase, 'run_id': run.name, 'start_utc': utc(),
        'order_csv_sha256': order_sha, 'source_base_commit': BASE, 'build_manifest_sha256': args.build_manifest_sha,
        'approval_sha256': args.approval_sha, 'planned_processes': len(ledger),
        'environment': expected_env, 'timeout_seconds': 180, 'no_retry': True,
        'timing_scope': {'full_path_ms': 'CUDA events: all 10000 H2D -> five kernels/batch -> D2H, excludes inner warmup',
                         'enqueue_ms': 'steady_clock after total-begin record through total-end record return',
                         'completion_wait_ms': 'steady_clock immediately around final total-end event synchronize',
                         'process_ms': 'parent perf_counter before Popen through communicate, includes startup/init/model/I-O/inner warmup/output; excludes validation/log persistence'},
        'historical_scope': 'new frozen source/profile/binaries/environment only; historical Cohort B binary not recovered'}))
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, interrupted)
    completed = False
    baseline_prediction = None
    baseline_device = None
    history = HistoryJournal(run / 'ledger_history.jsonl')
    phase_error = None

    def snapshot():
        save_snapshot(run / 'ledger.json', ledger)

    def append_history():
        history.append_checkpoint(ledger)

    def persist():
        snapshot()
        append_history()

    try:
        persist()
        for offset in range(0, len(ledger), 2):
            # No file hashing/log I/O between a target's full-N warmup and measurement.
            if offset % 4 == 0:
                verify_logs(run, ledger)
                verify_stable(manifest, args)
            buffered = []
            try:
                for entry in ledger[offset:offset+2]:
                    executable = args.a if entry['variant'] == 'A' else args.b
                    command = [str(executable.resolve()), str(args.images.resolve()), '10000', '1', '28', '28', '10']
                    out, err = invoke(entry, command, env)
                    buffered.append((entry, out, err))
                    if entry['status'] != 'failed':
                        try:
                            record, pred = validate_output(out, err, entry['variant'], expected_env, approval, labels)
                            signature = (pred['vector_sha256'], pred['stdout_sha256'])
                            need(baseline_prediction is None or signature == baseline_prediction, 'phase prediction disagreement')
                            need(baseline_device is None or record['device'] == baseline_device, 'device/runtime identity changed')
                            baseline_prediction, baseline_device = signature, record['device']
                            entry.update(status='valid', prediction=pred, runtime=record,
                                         timing={key: record[key] for key in METRICS[:-1]} | {'process_ms': entry['process_ms']})
                        except (ValueError, KeyError, TypeError, UnicodeError):
                            entry.update(status='failed', failure='mandatory_output_or_identity_validation')
                    if entry['status'] == 'failed':
                        break
            finally:
                # Also flush a partial slot on interruption during validation.
                for entry, out, err in buffered:
                    try:
                        exclusive(run / (entry['id'] + '.stdout'), out)
                        exclusive(run / (entry['id'] + '.stderr'), err)
                        need(sha(run / (entry['id'] + '.stdout')) == entry['captured_stdout_sha256'] and
                             sha(run / (entry['id'] + '.stderr')) == entry['captured_stderr_sha256'],
                             'persisted raw log mismatch')
                    except BaseException:
                        entry.update(status='failed', failure='raw_log_persistence_failure')
                        raise
            if all(entry['status'] == 'valid' for entry, _, _ in buffered):
                try:
                    verify_stable(manifest, args)
                    for entry, _, _ in buffered:
                        entry['integrity_status'] = 'slot_postcheck_passed'
                except BaseException:
                    for entry, _, _ in buffered:
                        entry.update(status='failed', failure='slot_postrun_integrity_failure')
                    raise
            persist()
            need(all(entry['status'] == 'valid' for entry, _, _ in buffered) and len(buffered) == 2,
                 'phase stopped at first failed process; no replacement')
        verify_logs(run, ledger)
        completed = True
    except (Exception, KeyboardInterrupt) as error:
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, signal.SIG_IGN)
        for entry in ledger:
            if entry['status'] in ('started', 'completed'):
                entry.update(status='failed', failure='phase_interrupted_before_validation')
        # Preserve category only, and defer writes so a storage error cannot skip
        # the other independent finalization artifacts.
        phase_error = type(error).__name__
    finally:
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, signal.SIG_IGN)

        def make_summary(success):
            summary = summarize(ledger, args.phase, success, approval)
            summary.update(run_id=run.name, build_manifest_sha256=args.build_manifest_sha,
                           source_base_commit=BASE, order_csv_sha256=order_sha)
            return summary

        completed = finalize_evidence(run, snapshot, append_history, make_summary, completed, phase_error)
    print('completed_awaiting_review' if completed else 'failed_incomplete', file=sys.stderr)
    return 0 if completed else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (Exception, KeyboardInterrupt):
        print('diagnostic driver stopped; no automatic retry; inspect preserved run evidence if created', file=sys.stderr)
        sys.exit(1)
