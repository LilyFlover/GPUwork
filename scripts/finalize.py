#!/usr/bin/env python3
"""H20-only measured selection, confirmation and final image. Never trains a model."""
import argparse
import csv
import datetime
import json
import math
import pathlib
import shutil
import subprocess
import time
from evaluate import evaluate_run, render_final, digest
from preserve_v0 import preserve

BACKENDS = ('v0', 'lean', 'specialized', 'fused')
BATCHES = (256, 512, 1024, 2048)

def select_candidate(baseline, rows):
    """Rank time only; output equality is mandatory. No ranking by test accuracy."""
    eligible = [r for r in rows if r.get('status') == 'ok' and r.get('identical_predictions')
                and math.isfinite(r['batch_median_ms']) and r['batch_median_ms'] > 0]
    best = min(eligible, key=lambda r: r['batch_median_ms'], default=None)
    if best and best['batch_median_ms'] < baseline['batch_median_ms'] * .99:
        return best
    return dict(baseline, backend='v0', batch=512, status='ok', identical_predictions=True)

def command(args, log, cwd):
    with log.open('wb') as f:
        result = subprocess.run([str(a) for a in args], cwd=cwd, stdout=f, stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(f'command failed ({result.returncode}), see {log}')

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[1])
    p.add_argument('--build-dir', type=pathlib.Path, default=pathlib.Path('build-final'))
    p.add_argument('--repeats', type=int, default=5)
    p.add_argument('--confirm-repeats', type=int, default=10)
    a = p.parse_args(); root = a.root.resolve()
    if a.repeats < 3 or a.confirm_repeats < 5:
        p.error('use at least 3 screening and 5 confirmation repetitions')
    build = a.build_dir if a.build_dir.is_absolute() else root / a.build_dir
    image = root / 'result_final.png'; final = root / 'runs/final'
    if image.exists() or final.exists():
        raise ValueError('result_final.png/runs/final already exists; preserve it and use a fresh checkout for another finalization')
    # A strict artifact backup is compulsory; cloud source-only backups do not satisfy this.
    backup = preserve(root, root / 'baselines/v0')
    model = root / 'model'; original_model = digest(model / 'model.bin')
    if original_model != backup['files']['artifacts/model/model.bin']:
        raise ValueError('model differs from V0 backup')
    original_png = digest(root / 'result.png')
    original_metrics = digest(root / 'runs/full/metrics.json')
    run = root / 'runs' / ('optimization-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + str(time.time_ns()))
    run.mkdir(parents=True)
    config = root / 'inference_config.h'; previous_config = config.read_bytes(); config_changed = False
    rows = []
    def record():
        (run / 'experiments.json').write_text(json.dumps(rows, indent=2, allow_nan=False) + '\n')
        with (run / 'experiments.csv').open('w', newline='') as f:
            columns = ['backend', 'batch', 'status', 'identical_predictions', 'accuracy',
                       'before_backend', 'before_ms', 'batch_median_ms', 'speedup_vs_previous', 'process_median_ms', 'error']
            writer = csv.DictWriter(f, columns, extrasaction='ignore'); writer.writeheader(); writer.writerows(rows)
    def evaluate(exe, name, batch, backend, repeats, defaults=False):
        return evaluate_run(exe, root / 'data/test_images.f32', root / 'data/test_labels.i32',
                            root / 'data/manifest.json', model, run / name, 10000, batch,
                            1, repeats, .96, backend, defaults)
    try:
        command(['cmake', '-S', root, '-B', build, '-DCMAKE_BUILD_TYPE=Release', '-DCMAKE_CUDA_ARCHITECTURES=90'], run / 'configure.log', root)
        command(['cmake', '--build', build, '-j2'], run / 'build.log', root)
        command(['ctest', '--test-dir', build, '--output-on-failure'], run / 'ctest-initial.log', root)
        baseline = evaluate(build / 'infer_v0', 'v0-reference', 512, 'v0', a.repeats)
        if 'H20' not in baseline['gpu'].upper():
            raise ValueError('finalization requires an actual H20 GPU')
        if not baseline['passed'] or not baseline['official_test_verified']:
            raise ValueError('frozen V0 does not pass the complete official test')
        reference = (run / 'v0-reference/predictions.txt').read_bytes()
        for backend in BACKENDS:
            for batch in BATCHES:
                row = {'backend': backend, 'batch': batch}
                try:
                    m = evaluate(build / 'infer', f'{backend}-b{batch}', batch, backend, a.repeats)
                    identical = (run / f'{backend}-b{batch}/predictions.txt').read_bytes() == reference
                    if 'H20' not in m['gpu'].upper():
                        raise ValueError('candidate did not execute on an H20')
                    row.update(status='ok' if identical and m['passed'] else 'rejected',
                               identical_predictions=identical, accuracy=m['accuracy'],
                               batch_median_ms=m['batch_median_ms'], process_median_ms=m['process_median_ms'])
                except Exception as e:
                    row.update(status='failed', error=str(e))
                previous_backend = {'v0': 'frozen-v0-512', 'lean': 'v0', 'specialized': 'lean', 'fused': 'specialized'}[backend]
                previous = baseline if backend == 'v0' else next((r for r in rows if r['backend'] == previous_backend and r['batch'] == batch and r['status'] == 'ok'), None)
                row['before_backend'] = previous_backend
                if previous is not None and row['status'] == 'ok':
                    row['before_ms'] = previous['batch_median_ms']
                    row['speedup_vs_previous'] = row['before_ms'] / row['batch_median_ms']
                rows.append(row); record()
        chosen = select_candidate(baseline, rows)
        # Recheck the old executable and the candidate after screening to reduce drift effects.
        confirmed_v0 = evaluate(build / 'infer_v0', 'confirm-v0', 512, 'v0', a.confirm_repeats)
        confirmed = evaluate(build / 'infer', 'confirm-candidate', chosen['batch'], chosen['backend'], a.confirm_repeats)
        if ((run / 'confirm-candidate/predictions.txt').read_bytes() != reference or not confirmed['passed']
                or (run / 'confirm-v0/predictions.txt').read_bytes() != reference):
            raise ValueError('confirmation predictions differ from V0')
        gain = ((chosen['backend'], chosen['batch']) != ('v0', 512)
                and confirmed['batch_median_ms'] < confirmed_v0['batch_median_ms'] * .99)
        if not gain:
            chosen = dict(backend='v0', batch=512)
        content = ('#pragma once\n// Selected only after real full-test performance confirmation.\n'
                   f'#define CNN_DEFAULT_BACKEND "{chosen["backend"]}"\n'
                   f'#define CNN_DEFAULT_INFER_BATCH {chosen["batch"]}\n')
        config.write_text(content); config_changed = True
        command(['cmake', '--build', build, '-j2'], run / 'build-final.log', root)
        command(['ctest', '--test-dir', build, '--output-on-failure'], run / 'ctest-final.log', root)
        # Test the compiled default, with backend/batch overrides explicitly removed.
        measured = evaluate(build / 'infer', 'final-default', chosen['batch'], None, a.confirm_repeats, True)
        if (measured['backend'], measured['batch']) != (chosen['backend'], chosen['batch']):
            raise ValueError('compiled defaults differ from selected configuration')
        if not measured['passed'] or (run / 'final-default/predictions.txt').read_bytes() != reference:
            raise ValueError('final default changed predictions or failed accuracy')
        if 'H20' not in measured['gpu'].upper():
            raise ValueError('final executable did not execute on an H20')
        # A candidate must still beat V0 in this final fresh evaluation; otherwise roll back.
        if chosen['backend'] != 'v0' or chosen['batch'] != 512:
            if measured['batch_median_ms'] >= confirmed_v0['batch_median_ms'] * .99:
                chosen = dict(backend='v0', batch=512)
                config.write_text('#pragma once\n#define CNN_DEFAULT_BACKEND "v0"\n#define CNN_DEFAULT_INFER_BATCH 512\n')
                command(['cmake', '--build', build, '-j2'], run / 'build-rollback.log', root)
                command(['ctest', '--test-dir', build, '--output-on-failure'], run / 'ctest-rollback.log', root)
                measured = evaluate(build / 'infer', 'final-v0-rollback', 512, None, a.confirm_repeats, True)
                if not measured['passed'] or (run / 'final-v0-rollback/predictions.txt').read_bytes() != reference:
                    raise ValueError('V0 rollback did not reproduce reference')
                gain = False
        if (digest(model / 'model.bin') != original_model or digest(root / 'result.png') != original_png
                or digest(root / 'runs/full/metrics.json') != original_metrics):
            raise ValueError('protected V0 artifact changed')
        accepted_name = 'final-v0-rollback' if (run / 'final-v0-rollback').exists() else 'final-default'
        summary = {'complete': True, 'ctest_passed': True, 'identical_to_v0': True,
            'selected': chosen, 'baseline_current_ms': confirmed_v0['batch_median_ms'],
            'confirmed_candidate_ms': confirmed['batch_median_ms'], 'optimization_accepted': gain,
            'final_test_time_ms': measured['test_time']['value_ms'], 'final_accuracy': measured['accuracy'],
            'under_20_ms': measured['test_time']['value_ms'] < 20,
            'model_sha256': original_model, 'original_result_sha256': original_png,
            'original_metrics_sha256': original_metrics, 'config_sha256': digest(config),
            'source_sha256': {name: digest(root / name) for name in
                ('CMakeLists.txt', 'main.cu', 'optimized_infer.cuh', 'inference_config.h', 'v0/main.cu', 'tests/cuda_checks.h')},
            'evidence_run': run.relative_to(root).as_posix()}
        # No image until every acceptance condition above has passed.
        measured['result_image_sha256'] = render_final(measured, image)
        final.mkdir(parents=True)
        for name in ('predictions.txt', 'infer.stderr.log'):
            shutil.copy2(run / accepted_name / name, final / name)
        (final / 'metrics.json').write_text(json.dumps(measured, indent=2, allow_nan=False) + '\n')
        (final / 'acceptance.json').write_text(json.dumps(summary, indent=2) + '\n')
        print(json.dumps(summary, indent=2))
    except Exception:
        if config_changed:
            config.write_bytes(previous_config)
            subprocess.run(['cmake', '--build', str(build), '-j2'], cwd=root,
                           stdout=(run / 'restore-build.log').open('wb'), stderr=subprocess.STDOUT)
        raise

if __name__ == '__main__':
    main()
