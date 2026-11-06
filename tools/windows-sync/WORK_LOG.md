# Windows sync tool work log

## 2026-11-07 — 固定已审查源码与 Fused 诊断 profile

负责人在 Stage A 已通过、发现两个上传门后，要求直接尝试修复同步工具。
保持原分支 `chore/add-gpu-sync-tool`；实现提交
`026e1e01ac8ddc2c3fbeffc5e0965934084304e7`，基线 `fe3d5cb9041972a6068a4860fa2ceee5f9584bce`。
修改前备份四个原文件并记录 SHA，原 GPU/诊断源码及默认值均不变。

已完成：SourceCommit 固定 Git blob、SourceProfile 精确 25 文件及审查清单、独立来源元数据、
远端同等验证与 COMPLETE profile 核对；保留默认快进、双向 size/SHA、防覆盖和失败现场。
完整 Linux/Python3.12.14 测试和 GBK I/O 模拟各 51 pass / 4 PowerShell skip。
两次真实 CPU-only Prepare 固定 657ddbc，各 53 文件，全部 blob 一致，checkout 不变。

证据：[测试记录](tests/records/pinning-20261107/README.md)。
用户后续操作：[Windows/H20 handoff](PINNED_DIAGNOSTIC_HANDOFF.md)。
技术报告：[coordination inbox](../../codex_work/coordination/inbox/20261107-0027-sync-fixed-source-gates.md)。

待用户本地验证：原生 Windows Python3.11/GBK、PowerShell5.1/7、真实 SSH/SCP 上传。
尚无 H20 preflight/build/Pilot；继续既有条件门，不修改历史记录或默认值。
