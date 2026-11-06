"""Stage A CPU-only validator. All generated instances are SYNTHETIC, not observations.
No process launch, CUDA, dataset, model, SSH, network resolver or build is used.
"""
import copy
import importlib.metadata
import json
import pathlib
import sys

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

SOURCE = pathlib.Path('/workspace/GPUwork-stage-a-657ddbc-20261106/diagnostics/fused_slow_state_v2_1')
EVIDENCE = pathlib.Path(__file__).resolve().parent
NAMES = ('manifest', 'run', 'ledger', 'runtime', 'history', 'failure', 'summary', 'approval')
FIXTURES = EVIDENCE / 'synthetic_schema_fixtures'
FIXTURES.mkdir(exist_ok=False)
print('VALIDATOR jsonschema=' + importlib.metadata.version('jsonschema'), flush=True)
print('NOTICE: every instance below is a synthetic schema fixture, never H20/build/Pilot evidence.', flush=True)

schemas = {}
registry = Registry()
for name in NAMES:
    path = SOURCE / (name + '.schema.json')
    schema = json.loads(path.read_text(encoding='utf-8'), parse_constant=lambda token: (_ for _ in ()).throw(ValueError(token)))
    Draft202012Validator.check_schema(schema)
    schemas[name] = schema
    registry = registry.with_resource(path.as_uri(), Resource.from_contents(schema, default_specification=DRAFT202012))
    print('CHECK_SCHEMA PASS ' + path.name, flush=True)

references = 0

def check_refs(node, base_uri):
    global references
    if isinstance(node, dict):
        if '$ref' in node:
            ref = node['$ref']
            if '://' in ref or ref.startswith('urn:'):
                raise ValueError('nonlocal schema reference is forbidden: ' + ref)
            registry.resolver(base_uri).lookup(ref)
            references += 1
        for value in node.values():
            check_refs(value, base_uri)
    elif isinstance(node, list):
        for value in node:
            check_refs(value, base_uri)

for name, schema in schemas.items():
    check_refs(schema, (SOURCE / (name + '.schema.json')).as_uri())
print('LOCAL_REFERENCES PASS count=' + str(references), flush=True)

validators = {name: Draft202012Validator({'$ref': (SOURCE / (name + '.schema.json')).as_uri()},
                                       registry=registry, format_checker=FormatChecker()) for name in NAMES}
results = []

def case(label, name, instance, valid=True):
    path = FIXTURES / (label + '.json')
    path.write_text(json.dumps(instance, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    errors = list(validators[name].iter_errors(instance))
    result = {'label': label, 'schema': name + '.schema.json', 'synthetic': True,
              'expected_valid': valid, 'observed_valid': not errors,
              'errors': [{'path': list(e.absolute_path), 'schema_path': list(e.absolute_schema_path), 'message': e.message}
                         for e in errors]}
    results.append(result)
    print('INSTANCE ' + ('PASS' if (not errors) == valid else 'FAIL') + ' ' + label +
          (' accepted' if not errors else ' rejected'), flush=True)
    (EVIDENCE / 'schema_validation.json').write_text(json.dumps({
        'kind': 'CPU_SCHEMA_VALIDATION_NOT_GPU_EVIDENCE', 'source_commit': '657ddbceb54780c87ac49da7dedf53e5045807fc',
        'schema_count': len(schemas), 'local_reference_count': references, 'instances': results},
        ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    if (not errors) != valid:
        for error in errors:
            print(error, file=sys.stderr)
        raise AssertionError('unexpected schema acceptance/rejection: ' + label)

# Only pure host helpers are imported; no preflight/run/child/device function is called.
sys.path.insert(0, str(SOURCE))
import protocol
import run_diagnostic as driver

ZERO = '0' * 64
UTC = '2020-01-01T00:00:00+00:00'  # Deliberately synthetic timestamp.
env = protocol.environment({})
descriptor = {'path': '/synthetic/NOT_A_REAL_INPUT', 'size': 0, 'sha256': ZERO}
persistence = {'ledger_checkpoint': 'written', 'history_append': 'written'}
metadata = {'run_id': 'synthetic-schema-only-never-run', 'build_manifest_sha256': ZERO,
            'source_base_commit': protocol.BASE, 'order_csv_sha256': protocol.SCHEDULES['pilot'][1]}

device = {'logical_ordinal': 0, 'visible_device_count': 1, 'name': 'SYNTHETIC_DEVICE_NOT_QUERIED',
          'cc_major': 9, 'cc_minor': 0, 'sm_count': 1, 'total_global_memory_bytes': 1,
          'async_engine_count': 0, 'concurrent_kernels': 0, 'unified_addressing': 0, 'compute_mode': 0,
          'cuda_runtime_version': 1, 'cuda_driver_api_version': 1,
          'uuid': {'status': 'available', 'return_code': 0, 'value': '1' * 32, 'query': 'cudaGetDeviceProperties.uuid'},
          'pci_bus_id': {'status': 'available', 'return_code': 0, 'value': '0000:00:00.0'},
          'nvidia_package_release': None, 'nvidia_package_release_status': 'not_queried'}
runtime_a = {'record_type': 'fused_diagnostic', 'schema_version': 1, 'variant': 'A',
             'source_base_commit': protocol.BASE, 'backend': 'fused', 'N': 10000, 'batch': 512,
             'warmup_samples': 512, 'measured_batches': 20, 'tail_batch_size': 272,
             'stream_count': 1, 'stream_flags': 'cudaStreamNonBlocking', 'event_flags': 'cudaEventDefault',
             'total_event_count': 2, 'stage_count': 0, 'shared_host_timestamps': True,
             'full_path_ms': 1.25, 'h2d_forward_d2h_ms': 1.25, 'enqueue_ms': .5, 'completion_wait_ms': .2,
             'stage_times': None, 'stage_sum_ms': None, 'timeline_residual_ms': None,
             'device': device, 'environment': env}
runtime_b = copy.deepcopy(runtime_a)
stages = [{'batch_index': batch, 'batch_size': 272 if batch == 19 else 512, 'stage': stage, 'ms': .01}
          for batch in range(20) for stage in driver.STAGES]
stage_sum = sum(stage['ms'] for stage in stages)
runtime_b.update(variant='B', stage_count=160, stage_times=stages, stage_sum_ms=stage_sum,
                 timeline_residual_ms=runtime_b['full_path_ms'] - stage_sum)
case('synthetic_runtime_A', 'runtime', runtime_a)
case('synthetic_runtime_B_signed_residual', 'runtime', runtime_b)

run = {'schema_version': 1, 'kind': 'fused_diagnostic_run', 'request_id': protocol.REQUEST,
       'phase': 'pilot', **metadata, 'start_utc': UTC, 'approval_sha256': ZERO, 'planned_processes': 48,
       'environment': env, 'timeout_seconds': 180, 'no_retry': True,
       'timing_scope': {key: 'SYNTHETIC schema fixture; see source for actual timing boundaries' for key in driver.METRICS},
       'historical_scope': 'new frozen source/profile/binaries/environment only; historical Cohort B binary not recovered'}
case('synthetic_run_header', 'run', run)

ledger = []
for pair, order in enumerate(protocol.SCHEDULES['pilot'][0].strip().split(','), 1):
    for variant in order:
        for role in ('external_warmup', 'measurement'):
            ledger.append({'id': f'p{pair:03d}-{variant}-{role}', 'sequence': len(ledger) + 1,
                           'pair': pair, 'variant': variant, 'role': role, 'order': order,
                           'status': 'not_started', 'return_code': None})
case('synthetic_ledger_planned', 'ledger', ledger)
case('synthetic_history_line', 'history', {'utc': UTC, 'changed_entries': ledger})

complete = copy.deepcopy(ledger)
for entry in complete:
    sequence = entry['sequence']
    runtime = runtime_a if entry['variant'] == 'A' else runtime_b
    entry.update(status='valid', return_code=0,
                 command=['/synthetic/NOT_AN_EXECUTABLE', '/synthetic/NOT_IMAGES', '10000', '1', '28', '28', '10'],
                 start_utc=UTC, end_utc=UTC, start_monotonic_ns=sequence * 1000, end_monotonic_ns=sequence * 1000 + 100,
                 process_ms=2.0, captured_stdout_sha256=ZERO, captured_stderr_sha256=ZERO,
                 runtime=runtime,
                 prediction={'count': 10000, 'correct': 9894, 'accuracy_percent': 98.94,
                             'vector_sha256': ZERO, 'stdout_sha256': ZERO},
                 timing={key: runtime[key] for key in driver.METRICS[:-1]} | {'process_ms': 2.0},
                 integrity_status='slot_postcheck_passed')
case('synthetic_ledger_valid_shape', 'ledger', complete)

summary = driver.summarize(complete, 'pilot', True, {'pilot_relative_difference_threshold': .10})
summary.update(metadata, persistence={**persistence, 'errors_before_summary': []})
case('synthetic_summary_shape_from_pure_host_helper', 'summary', summary)
failed = copy.deepcopy(ledger)
failed[0].update(status='failed', failure='spawn_or_interruption')
partial = driver.summarize(failed, 'pilot', False, {'pilot_relative_difference_threshold': .10})
partial.update(metadata, persistence={'ledger_checkpoint': 'written', 'history_append': 'failed',
                                    'errors_before_summary': [{'artifact': 'ledger_history', 'error_type': 'HistoryPersistenceError'}]})
case('synthetic_partial_summary', 'summary', partial)
failure = {'status': 'failed_incomplete', 'error_type': 'HistoryPersistenceError', 'utc': UTC,
           'automatic_retry': False, 'persistence_errors': [{'artifact': 'ledger_history', 'error_type': 'HistoryPersistenceError'}],
           'persistence': {'ledger_checkpoint': 'written', 'history_append': 'failed'}, 'summary_status': 'written'}
case('synthetic_failure', 'failure', failure)

approval = {'status': 'owner_approved', 'phase': 'pilot', 'run_id': metadata['run_id'],
            'review_reference': 'SYNTHETIC_SCHEMA_FIXTURE_NOT_AUTHORIZATION', 'build_manifest_sha256': ZERO,
            'order_csv_sha256': protocol.SCHEDULES['pilot'][1], 'approved_environment': env,
            'expected_device': {'name': 'NVIDIA H20', 'cc_major': 9, 'cc_minor': 0},
            'optional_identity_policy': 'require_available', 'pilot_relative_difference_threshold': .10}
case('synthetic_approval_shape_NOT_AUTHORIZATION', 'approval', approval)
manifest = {'schema_version': 1, 'kind': 'fused_diagnostic_build', 'status': 'captured_awaiting_independent_review',
            'request_id': protocol.REQUEST, 'source_base_commit': protocol.BASE,
            'implementation_commit': '657ddbceb54780c87ac49da7dedf53e5045807fc',
            'source_review_reference': 'SYNTHETIC_SCHEMA_FIXTURE_NOT_REVIEW',
            'diagnostic_sources': {name: {'size': 0, 'sha256': ZERO} for name in protocol.SOURCE_FILES},
            'build_directory': '/synthetic/build-NOT_A_REAL_BUILD',
            'toolchain': {'status': 'approved_for_future_build', 'cmake_version': '3.22.1', 'cuda_version': '12.6.0',
                          'host_version': 'SYNTHETIC_NOT_A_COMPILER', 'host_compiler_id': 'SYNTHETIC',
                          'official_host_support_reviewed': True, 'review_reference': 'SYNTHETIC_NOT_AUTHORIZATION',
                          'nvcc': descriptor, 'host': descriptor, 'preflight_evidence': [descriptor] * 3},
            'toolchain_attestation': descriptor,
            'build_evidence': {'cache_profile': protocol.PROFILE, 'generated_files': [descriptor] * 7},
            'executables': {'A': descriptor, 'B': descriptor},
            'assets': {key: descriptor for key in ('model', 'images', 'labels', 'official_manifest')},
            'settings': {'N': 10000, 'batch': 512, 'backend': 'fused', 'warmup_samples': 512},
            'environment': env, 'device': None, 'device_status': 'unqueried_until_actual_infer'}
case('synthetic_build_manifest_shape_NOT_BUILD_EVIDENCE', 'manifest', manifest)

for name, example in (('manifest', 'build_manifest.example.json'), ('approval', 'approval.example.json')):
    case('unresolved_' + name + '_template_must_reject', name, json.loads((SOURCE / example).read_text(encoding='utf-8')), False)
mutated = copy.deepcopy(run)
mutated.pop('build_manifest_sha256')
case('reject_missing_header_hash', 'run', mutated, False)
mutated = copy.deepcopy(run)
mutated['start_utc'] = 'invalid-date-time'
case('reject_invalid_utc_format', 'run', mutated, False)
mutated = copy.deepcopy(runtime_a)
mutated['stage_count'] = 160
case('reject_A_instrumentation', 'runtime', mutated, False)
mutated = copy.deepcopy(runtime_b)
mutated['stage_times'].pop()
case('reject_B_139_intervals', 'runtime', mutated, False)
case('reject_47_entry_ledger', 'ledger', ledger[:-1], False)
mutated = copy.deepcopy(complete)
mutated[0].pop('runtime')
case('reject_valid_ledger_entry_without_runtime', 'ledger', mutated, False)
mutated = copy.deepcopy(failure)
mutated['persistence'].pop('history_append')
case('reject_failure_missing_history_status', 'failure', mutated, False)
mutated = copy.deepcopy(summary)
mutated['persistence'].pop('history_append')
case('reject_summary_missing_history_status', 'summary', mutated, False)
mutated = copy.deepcopy(approval)
mutated['expected_device']['name'] = 'SYNTHETIC_WRONG_DEVICE'
case('reject_wrong_approval_device', 'approval', mutated, False)
print('SCHEMA_VALIDATION COMPLETE schemas=' + str(len(schemas)) + ' refs=' + str(references) +
      ' instance_cases=' + str(len(results)), flush=True)
