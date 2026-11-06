#!/usr/bin/env python3
"""Future approved use ONLY. Reads an already-built isolated directory; never builds."""
import argparse
import json
import pathlib
import re
from protocol import (BASE, REQUEST, ROOT, build_evidence, descriptor, environment,
                      need, read_json, sources)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--implementation-commit', required=True)
    p.add_argument('--source-review-reference', required=True)
    p.add_argument('--build-dir', required=True, type=pathlib.Path)
    p.add_argument('--toolchain-attestation', required=True, type=pathlib.Path)
    p.add_argument('--images', required=True, type=pathlib.Path)
    p.add_argument('--labels', required=True, type=pathlib.Path)
    p.add_argument('--model-dir', required=True, type=pathlib.Path)
    p.add_argument('--official-manifest', required=True, type=pathlib.Path)
    p.add_argument('--output', required=True, type=pathlib.Path)
    args = p.parse_args()
    import os
    need(re.fullmatch(r'[0-9a-f]{40}', args.implementation_commit) and args.implementation_commit != BASE,
         'explicit reviewed diagnostic implementation Git commit required')
    toolchain = read_json(args.toolchain_attestation)
    evidence = build_evidence(args.build_dir, toolchain)
    manifest = {
        'schema_version': 1, 'kind': 'fused_diagnostic_build',
        'status': 'captured_awaiting_independent_review', 'request_id': REQUEST,
        'source_base_commit': BASE, 'implementation_commit': args.implementation_commit,
        'source_review_reference': args.source_review_reference, 'diagnostic_sources': sources(),
        'build_directory': str(args.build_dir.resolve(strict=True)),
        'toolchain': toolchain, 'toolchain_attestation': descriptor(args.toolchain_attestation),
        'build_evidence': evidence,
        'executables': {'A': descriptor(args.build_dir / 'infer_host_timed'),
                        'B': descriptor(args.build_dir / 'infer_stage_timed')},
        'assets': {'images': descriptor(args.images), 'labels': descriptor(args.labels),
                   'model': descriptor(args.model_dir / 'model.bin'),
                   'official_manifest': descriptor(args.official_manifest)},
        'settings': {'N': 10000, 'batch': 512, 'backend': 'fused', 'warmup_samples': 512},
        'environment': environment(os.environ),
        'device': None, 'device_status': 'unqueried_until_actual_infer',
    }
    # Exclusive creation; never mutate previous evidence or run a binary to obtain identity.
    need(args.output.resolve().is_relative_to(ROOT), 'output must be within isolated diagnostic directory')
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(manifest, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    main()
