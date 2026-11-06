# Source pinning/profile validation — actual cloud evidence

Date: 2026-11-07 (Asia/Shanghai). Code under test:
`026e1e01ac8ddc2c3fbeffc5e0965934084304e7` on `chore/add-gpu-sync-tool`.
Baseline: `fe3d5cb9041972a6068a4860fa2ceee5f9584bce`.
Linux x86_64, Python 3.12.14; no installed PowerShell or Python 3.11 in this session.

| Executed command/check | Observed result |
| --- | --- |
| `python3 -B -m unittest discover -s tools/windows-sync/tests -v` | exit 0; 55 tests, 51 passed, 4 PowerShell tests skipped; full `python312.txt` |
| `python3 -B tools/windows-sync/tests/run_gbk_tests.py` | exit 0; same 55/51/4; `python312-gbk-emulation.txt`; GBK I/O emulation, **not Windows** |
| `py_compile.compile(..., doraise=True)` to temporary bytecode | exit 0; 9 files: sync.py, remote.py, all 6 test/fixture/GBK modules, prepare_probe.py |
| `git diff --check` | exit 0 |
| `git diff --exit-code fe3d5cb -- main.cu optimized_infer.cuh inference_config.h CMakeLists.txt model v0 result.png result_final.png output/result.png` | exit 0; protected files unchanged |
| Real GitHub CPU-only Prepare, twice | exit 0 twice; 53 files; 25 diagnostic files plus original review inventory; every payload equals a Git blob at 657ddbc; exact metadata in `prepare-verification.json` |

Reproducible real Prepare probe (requires GitHub connectivity and a clean checkout
tracking the diagnostic branch; only fetches GitHub refs, **no SSH/SCP/H20**):

```bash
python3 -B tools/windows-sync/tests/records/pinning-20261107/prepare_probe.py \
  /workspace/GPUwork-sync-pinning-20261107/tools/windows-sync \
  /workspace/GPUwork-fdr04-remote-20261106 \
  /workspace/gpu-sync-fixed-prepare-20261107 \
  /workspace/GPUwork-sync-pinning-20261107/tools/windows-sync/tests/records/pinning-20261107
```

For a new reproduction choose a new workspace/output location; do not overwrite
these evidence records. The probe deliberately sets nonexistent SSH/SCP
executables. Both operations completed without them. Before and after:
HEAD `a34ef80d5a4a6d9f2d9780d2e4ee9492a5441964`, same branch/tree, clean;
source manifest.commit `657ddbceb54780c87ac49da7dedf53e5045807fc`.
Two distinct operation IDs/manifests, identical ZIP bytes on this toolchain:
148,450 bytes, SHA256 `746d2cbb1d3d8fe735ee0f4174e60499278f810f24b1b48a90c8737c5a25bc0f`.
Different zlib/Python builds need not yield the same compressed ZIP hash;
the fixed-commit payload hashes must still match.

`prepare-*.manifest.json` are actual CPU Prepare records, not fabricated GPU
metrics or runtime approval documents. `prepare-*.stdout.json` and empty
`prepare-*.stderr.txt` are exact process outputs; exit codes are recorded by the
probe. Source ZIPs remain in their exclusive cloud operation directories, are
not committed, and were not uploaded to H20.

The original four tool/doc files were copied before modification to
`/workspace/gpu-sync-pre-pinning-20261107/`, with SHA256SUMS. Git baseline is the
durable rollback source. No prior historical validation record was rewritten.

Not executed: Windows 11 / Python 3.11.2 native GBK, PowerShell 5.1/7 wrapper or
native OpenSSH, actual Push/Pull, H20 access, CMake/nvcc/CUDA, GPU/Pilot, profiler,
finalize.py, pack.py. Four skipped wrapper tests explicitly include exact new
argument forwarding and parser validation. No new GPU accuracy/performance
conclusion follows from this evidence.
