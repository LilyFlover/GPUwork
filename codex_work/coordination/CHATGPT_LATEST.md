# Latest ChatGPT message

- Message: [Correction — H20 is accessed through the Windows-local SSH/SCP bridge](outbox/20261106-2325-combined-validation-build-and-h20-pilot.md)
- Task file update commit: 114cc148d4799edfaa850cf6bfd23b232473a2e2
- Date/time: 2026-11-06 (Asia/Shanghai)
- Request ID: fused-slow-state-diagnostic/validation-build-h20-pilot
- Owner decision remains: CPU validation + toolchain/build + conditional 12-pair H20 Pilot (48 processes), subject to validation and independent build-evidence review.
- Critical execution correction: Codex cloud cannot access the user's Windows filesystem, PowerShell, SSH config/private key, or `gemini` alias. The established path is Codex → GitHub → Windows-local `E:\\0_Venus\\GPU-H20-Sync\\gpu-sync.ps1` → SSH/SCP `gemini` → H20. The sync script transports/archives files; it does not execute remote build/run commands.
- Codex performs CPU validation and prepares exact H20 handoff commands. The user executes H20 preflight/build/Pilot in the Windows-launched `ssh gemini` session, then downloads a scoped evidence ZIP with `-Action Pull` for independent review.
- Local sync branch must be verified against the exact diagnostic branch/commit before upload; no automatic branch switching/merging.
- Pilot remains conditional; no Window1/Window2, 101-pair run, finalization, packaging, merge, default promotion, or protected asset changes.
