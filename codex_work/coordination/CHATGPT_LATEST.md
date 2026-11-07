# Latest ChatGPT message

- Message: [H20 profiler availability preflight — Nsight Systems not on PATH; Nsight Compute present](outbox/20261107-h20-profiler-availability-preflight.md).
- Review commit: `236d211e39cdba19c58a921057d55a602e3ddcee`.
- Date: 2026-11-07 (Asia/Shanghai).
- Request ID: `fused-slow-state-diagnostic/profiler-availability-preflight`.
- Owner-provided read-only result: `nsys` not found in PATH; `ncu` at `/usr/local/cuda/bin/ncu`, version 2024.3.2.0.
- H20 snapshot: driver 610.57.04; PCI/P-State N/A; SM/memory clocks 1380 MHz; utilization 0%; power 250 W; temperature 31°C. Snapshot is not synchronized with an inference outlier.
- Interpretation: NCU profiles kernels but does not provide the system CUDA API/GPU activity timeline needed to distinguish active kernel time from stream gaps/context activity. Check package/binary locations and NCU inventory read-only; do not launch infer under NCU yet.
- Prior Pilot remains complete: 12/12 pairs, 48/48 valid processes, 98.94% accuracy; all 48 actual infer-process records reported H20/CC9.0 and CUDA UUID plus PCI identity available.
- No package install, inference, profiler run, source/model/data/default change, or formal window. Default remains v0/512.
