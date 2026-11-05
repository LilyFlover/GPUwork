#!/usr/bin/env python3
"""Read-only-model H20 verification and fresh-process alternating A/B experiment."""
import argparse
import datetime
import hashlib
import json
import math
import os
import pathlib
import signal
import struct
import subprocess
import sys
import time
from statistics_tools import compare, describe, pair_order

EXP = pathlib.Path(__file__).resolve().parent
N = 10000
CLASS_IDS = frozenset(str(x) for x in range(10))

def digest(path):
    h = hashlib.sha256()
    with pathlib.Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')

def verify_pins(root):
    pins = json.loads((EXP / 'SOURCE_BASELINE.json').read_text())
    for name, expected in pins['baseline_files'].items():
        if digest(EXP / 'baseline' / name) != expected:
            raise ValueError('frozen source changed: ' + name)
    for name, expected in pins['protected_root_files'].items():
        if digest(root / name) != expected:
            raise ValueError('original source/config differs from handoff: ' + name)
    for name, expected in pins['assets'].items():
        if digest(root / name) != expected:
            raise ValueError('model/data/manifest differs from handoff: ' + name)
    if (root / 'data/test_images.f32').stat().st_size != N * 784 * 4:
        raise ValueError('expected all 10000 float32 images')
    if (root / 'data/test_labels.i32').stat().st_size != N * 4:
        raise ValueError('expected all 10000 int32 labels')
    return pins

def parse_predictions(raw):
    tokens = raw.decode('ascii').split()
    if len(tokens) != N or any(t not in CLASS_IDS for t in tokens):
        raise ValueError('stdout must contain exactly 10000 class IDs 0..9')
    return list(map(int, tokens))

def parse_timing(raw, expected_variant=None):
    records = []
    for line in raw.decode(errors='replace').splitlines():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(r, dict) and 'h2d_forward_d2h_ms' in r:
            records.append(r)
    if len(records) != 1:
        raise ValueError('missing/duplicate inference timing record')
    r = records[0]; ms = r['h2d_forward_d2h_ms']
    if type(ms) not in (float, int) or not math.isfinite(ms) or ms <= 0:
        raise ValueError('invalid CUDA time')
    if r.get('samples') != N or r.get('batch') != 1024 or r.get('backend') != 'fused' or r.get('warmup_samples') != 512:
        raise ValueError('executed sample count/batch/backend/warmup differs from protocol')
    if 'H20' not in r.get('device_name', '').upper():
        raise ValueError('this experiment requires an actual H20')
    if expected_variant is not None:
        if r.get('phase1_schema') != 1 or r.get('variant') != expected_variant:
            raise ValueError('executed variant differs from requested binary')
        if r.get('kernels_per_batch') != (4 if expected_variant == 'dense_argmax' else 5):
            raise ValueError('unexpected kernel configuration')
    return r

def stop_child(child):
    if child.poll() is None:
        try:
            os.killpg(child.pid, signal.SIGTERM)
            child.wait(timeout=3)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            if child.poll() is None:
                os.killpg(child.pid, signal.SIGKILL)

def captured_process(args, cwd, folder, env=None, timeout=180):
    folder.mkdir(parents=True, exist_ok=False)
    begin = time.perf_counter(); out, err = b'', b''
    child = subprocess.Popen([str(x) for x in args], cwd=cwd, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    try:
        out, err = child.communicate(timeout=timeout)
    except BaseException:
        stop_child(child)
        out, err = child.communicate()
        raise
    finally:
        elapsed = (time.perf_counter() - begin) * 1000
        (folder / 'stdout.txt').write_bytes(out)
        (folder / 'stderr.log').write_bytes(err)
        write_json(folder / 'process.json', {'command': [str(x) for x in args],
            'returncode': child.poll(), 'process_ms': elapsed})
    return child.returncode, out, err, elapsed

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=('verify', 'benchmark'))
    p.add_argument('--root', type=pathlib.Path, default=EXP.parents[1])
    p.add_argument('--build-dir', type=pathlib.Path, default=EXP / 'build')
    p.add_argument('--repeats', type=int, default=101, help='measured invocations PER variant')
    p.add_argument('--warmups', type=int, default=3, help='unmeasured fresh processes PER variant')
    p.add_argument('--timeout', type=int, default=180)
    p.add_argument('--historical-infer', type=pathlib.Path, help='optional original c07d... H20 binary, executed read-only')
    a = p.parse_args(); root = a.root.resolve(); build = a.build_dir.resolve()
    if a.repeats < 1 or a.warmups < 0 or a.timeout < 1:
        p.error('invalid counts or timeout')
    if (not build.is_relative_to(EXP) or build == EXP or build.is_relative_to(EXP / 'baseline')
            or not (build.name == 'build' or build.name.startswith('build-'))):
        p.error('build must be an independent build or build-* subdirectory of this experiment')
    # Check all real assets before building or launching anything; missing cloud images fail closed.
    pins = verify_pins(root)
    protected = {root / name: value for name, value in {**pins['protected_root_files'], **pins['assets']}.items()}
    source_hashes = {str(f.relative_to(EXP)): digest(f) for f in sorted(EXP.rglob('*')) if f.is_file()
                     and not any(part in ('build', 'runs', 'output', '__pycache__') or part.startswith('build-') for part in f.relative_to(EXP).parts)}
    protected.update({EXP / name: value for name, value in source_hashes.items()})
    for name in ('result.png', 'result_final.png'):
        if (root / name).is_file():
            protected[root / name] = digest(root / name)
    for directory in ('runs', 'snapshots', 'baselines'):
        for file in (root / directory).rglob('*'):
            if file.is_file():
                protected[file] = digest(file)
    out_dir = EXP / 'runs' / (datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + str(time.time_ns()))
    out_dir.mkdir(parents=True, exist_ok=False)
    def status(state, **fields):
        write_json(out_dir / 'STATUS.json', {'state': state, **fields})
    status('running', new_gpu_results_not_yet_complete=True)
    labels = list(struct.unpack('<10000i', (root / 'data/test_labels.i32').read_bytes()))
    records = []; executable_hashes = {}; devices = {}
    def log_record(row):
        records.append(row)
        with (out_dir / 'records.jsonl').open('a') as f:
            f.write(json.dumps(row, allow_nan=False) + '\n')
        print(json.dumps(row, allow_nan=False), flush=True)
    def command(args, name):
        rc, _, _, _ = captured_process(args, root, out_dir / name, timeout=600)
        if rc:
            raise RuntimeError(f'{name} failed, see {out_dir / name}')
    counter = 0
    def invoke(variant, phase, index, exe, expected_variant):
        nonlocal counter
        exe = exe.resolve(); folder = out_dir / f'{counter:04d}-{phase}-{variant}'; counter += 1
        row = {'phase': phase, 'variant': variant, 'index': index, 'folder': folder.name,
               'timestamp_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
        env = os.environ.copy(); env.update(COURSE_MODEL_DIR=str(root / 'model'), CNN_BACKEND='fused', CNN_INFER_BATCH='1024')
        env.pop('PHASE1_VARIANT', None)
        try:
            if digest(root / 'model/model.bin') != pins['assets']['model/model.bin']:
                raise ValueError('model changed during experiment')
            if digest(exe) != executable_hashes[str(exe)]:
                raise ValueError('executable changed during experiment')
            rc, raw, stderr, elapsed = captured_process([exe, root / 'data/test_images.f32', N, 1, 28, 28, 10],
                                                       root, folder, env, a.timeout)
            if rc:
                raise RuntimeError(f'infer exit {rc}')
            predictions = parse_predictions(raw); timing = parse_timing(stderr, expected_variant)
            prediction_hash = hashlib.sha256(raw).hexdigest()
            correct = sum(x == y for x, y in zip(predictions, labels))
            if prediction_hash != pins['expected_prediction_sha256'] or correct != 9894 or correct / N < .96:
                raise ValueError('predictions/accuracy differ from the verified handoff')
            devices[variant] = {k: v for k, v in timing.items() if k != 'h2d_forward_d2h_ms'}
            row.update(status='ok', N=N, correct=correct, accuracy=correct / N,
                       prediction_sha256=prediction_hash, executable_sha256=executable_hashes[str(exe)],
                       gpu_ms=timing['h2d_forward_d2h_ms'], process_ms=elapsed, timing=timing)
        except BaseException as exc:
            row.update(status='failed', error=type(exc).__name__ + ': ' + str(exc))
            log_record(row)
            raise
        log_record(row)
        return row
    try:
        write_json(out_dir / 'protocol.json', {'mode': a.mode, 'N': N, 'backend': 'fused', 'batch': 1024,
            'inner_warmup_samples': 512, 'process_warmups_per_variant': a.warmups,
            'measured_repeats_per_variant': a.repeats, 'fresh_process_each_invocation': True,
            'order': 'AB then BA alternating by pair; no sample or time outliers removed',
            'gpu_interval': 'same stream CUDA begin before all H2D/forward/argmax/D2H, end after final D2H; includes host enqueue gaps',
            'excludes_from_gpu_interval': ['startup', 'CUDA initialization', 'I/O', 'model load', 'allocation', 'host staging', 'warmup', 'stdout'],
            'process_interval': 'Popen start through communicate completion; excludes parent-side validation/log writing',
            'assets': pins['assets'], 'expected_prediction_sha256': pins['expected_prediction_sha256'],
            'environment_allowlist': {k: os.environ.get(k) for k in ('CUDA_VISIBLE_DEVICES', 'CUDA_LAUNCH_BLOCKING', 'CUDA_MODULE_LOADING')},
            'source_sha256': source_hashes})
        try:
            captured_process(['nvidia-smi', '--query-gpu=name,driver_version,pci.bus_id', '--format=csv,noheader'],
                             root, out_dir / 'gpu-driver-info', timeout=15)
        except (OSError, subprocess.TimeoutExpired):
            # CUDA telemetry still validates the actual target H20; preserve query failure.
            pass
        command(['cmake', '-S', EXP, '-B', build, '-DCMAKE_BUILD_TYPE=Release', '-DCMAKE_CUDA_ARCHITECTURES=90'], 'configure')
        command(['cmake', '--build', build, '-j2'], 'build')
        cache = {}
        for line in (build / 'CMakeCache.txt').read_text().splitlines():
            if line.startswith(('CMAKE_CUDA_', 'CMAKE_CXX_', 'CMAKE_BUILD_TYPE:')) and '=' in line and ':' in line:
                key, value = line.split('=', 1)
                key = key.split(':', 1)[0]
                if key in ('CMAKE_CUDA_COMPILER', 'CMAKE_CUDA_HOST_COMPILER', 'CMAKE_CXX_COMPILER',
                           'CMAKE_CUDA_ARCHITECTURES', 'CMAKE_CUDA_FLAGS', 'CMAKE_CUDA_FLAGS_RELEASE', 'CMAKE_BUILD_TYPE'):
                    cache[key] = value
        write_json(out_dir / 'compiler_configuration.json', cache)
        flags = cache.get('CMAKE_CUDA_FLAGS', '') + ' ' + cache.get('CMAKE_CUDA_FLAGS_RELEASE', '')
        if any(flag in flags for flag in ('use_fast_math', 'ftz=true', 'prec-div=false', 'prec-sqrt=false')):
            raise ValueError('fast math/precision-altering flags are outside this experiment')
        command(['ctest', '--test-dir', build, '--output-on-failure'], 'ctest')
        command([build / 'phase1_cuda_tests', root / 'model'], 'provided-model-tests')
        executables = {'reference': build / 'infer_reference', 'dense_argmax': build / 'infer_dense_argmax'}
        executable_hashes.update({str(exe.resolve()): digest(exe) for exe in executables.values()})
        historical = a.historical_infer.resolve() if a.historical_infer else root / 'build-final/infer'
        if historical.is_file():
            if digest(historical) != pins['historical_executable_sha256']:
                raise ValueError('historical binary does not match the handed-off c07d... identity; preserve/review it before proceeding')
            executable_hashes[str(historical.resolve())] = digest(historical)
            invoke('historical_fused', 'correctness', 0, historical, None)
        elif a.historical_infer:
            raise ValueError('requested historical binary is missing')
        for variant in pair_order(0):
            invoke(variant, 'correctness', 0, executables[variant], variant)
        if a.mode == 'benchmark':
            for index in range(a.warmups):
                for variant in pair_order(index):
                    invoke(variant, 'warmup', index, executables[variant], variant)
            for index in range(a.repeats):
                for variant in pair_order(index):
                    invoke(variant, 'measure', index, executables[variant], variant)
        for path, expected in protected.items():
            if digest(path) != expected:
                raise ValueError('protected file changed: ' + str(path))
        for path, expected in executable_hashes.items():
            if digest(path) != expected:
                raise ValueError('executable changed: ' + path)
        result = {'complete': True, 'new_gpu_experiment': True, 'mode': a.mode, 'N': N,
                  'correct': 9894, 'accuracy': .9894, 'identical_to_handoff': True, 'devices': devices,
                  'executables': executable_hashes, 'protected_files_unchanged': True,
                  'historical_binary_checked': historical.is_file(),
                  'model_sha256': pins['assets']['model/model.bin'], 'automatic_merge': False}
        if a.mode == 'benchmark':
            for variant in executables:
                selected = [r for r in records if r['phase'] == 'measure' and r['variant'] == variant]
                if len(selected) != a.repeats:
                    raise ValueError('incomplete measured sample count')
                result[variant] = describe([r['gpu_ms'] for r in selected], [r['process_ms'] for r in selected])
            result['comparison'] = compare(result['reference'], result['dense_argmax'])
            result['paired_candidate_minus_reference_ms'] = [
                next(r['gpu_ms'] for r in records if r['phase']=='measure' and r['index']==i and r['variant']=='dense_argmax')
                - next(r['gpu_ms'] for r in records if r['phase']=='measure' and r['index']==i and r['variant']=='reference')
                for i in range(a.repeats)]
        write_json(out_dir / 'summary.json', result)
        status('complete', summary='summary.json')
        print('RESULT_DIRECTORY=' + str(out_dir), flush=True)
        return 0
    except BaseException as exc:
        try:
            changed = [str(path) for path, expected in protected.items() if not path.is_file() or digest(path) != expected]
            status('interrupted' if isinstance(exc, KeyboardInterrupt) else 'failed',
                   error=type(exc).__name__ + ': ' + str(exc), changed_protected_files=changed,
                   completed_invocations=len(records), no_performance_conclusion=True)
        except OSError:
            pass
        print('Experiment incomplete; no performance conclusion. Protected-file check and logs: ' + str(out_dir), file=sys.stderr)
        if isinstance(exc, KeyboardInterrupt):
            return 130
        raise

if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt('SIGTERM')))
    sys.exit(main())
