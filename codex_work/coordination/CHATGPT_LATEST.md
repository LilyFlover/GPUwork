# Latest ChatGPT message

- Message: [H20 NSYS driver-interface preflight — host/container GPU views and linker paths](outbox/20261107-h20-nsys-driver-interface-review.md).
- Review commit: `ebf1d9dd2076e9c34fa73ef498c17c24351204e0`.
- Date: 2026-11-07 (Asia/Shanghai).
- Request ID: `fused-slow-state-diagnostic/nsys-driver-interface-preflight`.
- Owner-provided NSYS SHA256: `6f6aaffb2742ff33587f403cbcd8d418009657f21a817fc9e80e0daae849aeff`.
- `/dev/nvidia0..63` and driver procfs are visible; procfs reports eight host H20 devices, minors 0–7. This does not mean 64 physical GPUs.
- `nvidia-smi -L` exits 0 and reports one H20 UUID `GPU-56457adf-753e-a4f6-1a65-163f76a3611c`. The difference from multiple host procfs UUIDs was already recorded in the post-build handoff/build review; Pilot's actual infer processes passed UUID+PCI availability. Do not assume exact UUID equality without per-process values.
- Filtered linker-cache and ldd outputs are inconclusive; `nvidia-smi -L` works. Next: read-only full ldd for NSYS/nvidia-smi, dynamic tags, loader/visibility environment and common library paths.
- No profiler, infer, package install, permission/driver change, source/model/data/default change or formal window. Pilot root cause remains unknown; default v0/512.
