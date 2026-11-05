"""All samples are retained. Percentiles use the explicit nearest-rank rule."""
import math
import statistics

def checked(values):
    values = list(values)
    if not values or any(type(x) not in (float, int) or not math.isfinite(x) or x <= 0 for x in values):
        raise ValueError('timings must be a nonempty sequence of finite positive numbers')
    return values

def percentile(values, fraction):
    values = sorted(checked(values))
    if not 0 < fraction <= 1:
        raise ValueError('invalid percentile')
    return values[math.ceil(len(values) * fraction) - 1]

def describe(gpu, process):
    gpu, process = checked(gpu), checked(process)
    if len(gpu) != len(process):
        raise ValueError('GPU/Process timing counts differ')
    return {'repeats': len(gpu), 'min_ms': min(gpu), 'median_ms': statistics.median(gpu),
            'mean_ms': statistics.mean(gpu), 'p90_ms': percentile(gpu, .90),
            'p95_ms': percentile(gpu, .95), 'max_ms': max(gpu),
            'le_2_ms': sum(x <= 2 for x in gpu), 'gt_5_ms': sum(x > 5 for x in gpu),
            'gt_20_ms': sum(x > 20 for x in gpu),
            'process_median_ms': statistics.median(process), 'process_mean_ms': statistics.mean(process),
            'percentile_method': 'nearest rank, index ceil(n*p)-1',
            'gpu_ms': gpu, 'process_ms': process}

def compare(reference, candidate):
    if reference['repeats'] != candidate['repeats']:
        raise ValueError('unequal A/B run counts')
    median_better = candidate['median_ms'] < reference['median_ms']
    tail_not_worse = (candidate['p95_ms'] <= reference['p95_ms']
                      and candidate['gt_5_ms'] <= reference['gt_5_ms']
                      and candidate['gt_20_ms'] <= reference['gt_20_ms'])
    distribution_not_worse = (tail_not_worse and candidate['mean_ms'] <= reference['mean_ms']
                               and candidate['max_ms'] <= reference['max_ms'])
    if reference['repeats'] < 101:
        status = 'screening_only_not_a_reliability_conclusion'
    elif median_better and distribution_not_worse:
        status = 'promising_repeat_in_a_second_window_before_any_merge'
    elif median_better:
        status = 'median_improved_but_distribution_worsened_do_not_merge'
    else:
        status = 'no_confirmed_overall_gain_keep_original'
    return {'status': status, 'median_speedup': reference['median_ms'] / candidate['median_ms'],
            'candidate_minus_reference_median_ms': candidate['median_ms'] - reference['median_ms'],
            'candidate_minus_reference_p95_ms': candidate['p95_ms'] - reference['p95_ms'],
            'candidate_minus_reference_mean_ms': candidate['mean_ms'] - reference['mean_ms'],
            'candidate_minus_reference_max_ms': candidate['max_ms'] - reference['max_ms'],
            'median_improved': median_better, 'tail_not_worse': tail_not_worse,
            'distribution_not_worse': distribution_not_worse,
            'automatic_merge': False}

def pair_order(index):
    return ('reference', 'dense_argmax') if index % 2 == 0 else ('dense_argmax', 'reference')
