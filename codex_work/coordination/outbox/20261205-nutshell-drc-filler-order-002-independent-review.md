# Independent ChatGPT Review — DRC-FILLER-ORDER-001 B runner

- Date: 2026-12-05 (Asia/Shanghai)
- Review target: Codex experiment assets at commit `75901d73b17c91c166b368e2391c8c34d0043dda`, plus owner-uploaded A source ZIP `NutShellGPUbackend_flow_20261205_155457.zip`.
- Scope: static review only. No Docker, OpenROAD, TritonRoute, KLayout or local WSL command was run by ChatGPT.
- Decision: **ACCEPT FOR THE ISOLATED B RUN, WITH EXPLICIT MANUAL ACCEPTANCE CHECKS BELOW.** No code modification is required before this single-variable experiment.

## 1. Source and package identity

- The owner-uploaded ZIP was materialized and tested: ZIP CRC test passed.
- ZIP SHA256 independently computed as `d2189200e4663256bea81b0cf45bf07de8d94e42e0e332bc3f4bc5f4bd051069`, matching Codex's `STATIC_REVIEW.md`.
- ZIP contains the expected 36 files under `flow/`.
- `flow/docker_run.sh` SHA256 independently computed as `f42de4e5a541db0e79fd54d622817bc38e4e32dc1ebed596217a1d5ab580c676`, matching the owner's local terminal output and Codex's review.
- The actual A `flow/06_detail_route.tcl` is `detailed_route` followed by `filler_placement $FILL_CELLS`; the B Tcl moves the same full list call before `detailed_route`. The DRT arguments are unchanged; B explicitly unsets `DRT_END_ITER` to retain the A default.
- The original `flow/config.tcl` defines the complete filler list in the same order: fill_8, fill_4, fill_2, fill_1.

## 2. Independent technical assessment

The experiment hypothesis is well targeted by the supplied geometry evidence:

- The configured LI.3 rule is 0.17 µm spacing.
- For fill_8 A and B, the lower LI1 OBS boundary is at y=206.805 µm and the nearby route edge is at y=206.915 µm: 0.110 µm separation.
- For fill_4, the LI1 OBS boundary is at y=772.565 µm and the nearby route edge is at y=772.715 µm: 0.150 µm.
- For fill_2, the upper LI1 OBS boundary is at y=13.685 µm and the nearby route edge is at y=13.715 µm: 0.030 µm.
- These edge coordinates align with the four reported marker regions and the measured LEF/GDS filler geometry. This strongly supports filler-to-route LI1 spacing as the source of the eight markers, while the B run remains the causal test of whether TritonRoute respects those placed filler OBS shapes.

The B runner has appropriate isolation controls:

- Refuses an existing output path and keeps output outside the source repo and `baseline_student`.
- Requires the declared source HEAD and byte-compares the full local `flow/` tree with `a-flow.sha256`.
- Verifies the A ODB hash, copies it to a separate B work directory, verifies the copy and rechecks it after execution.
- Checks the Docker image ID and, when present, the expected RepoDigest.
- Uses the same 2 CPU / 9 GiB memory / 9 GiB memory-swap limits as the A `docker_run.sh`.
- Mounts the source repo read-only, uses a separate writable experiment directory, and disables container networking.
- Reuses the A `09_write_gds.tcl`, KLayout technology generation, `def2stream.py`, standard-cell GDS and DRC deck rather than changing the GDS/DRC path.
- The container script verifies source and PDK inputs, runs the DRT, writes route ODB/DEF, recreates the full GDS and executes the original KLayout DRC.

## 3. Required qualifications / manual checks

1. **Placement checks are not machine-gated by the wrapper.** The Tcl catches command exceptions and emits before/after marker lines, but the runner only checks those marker lines. A `check_placement` command may report violations in its log without raising a Tcl exception. The owner must inspect both placement-check sections in `logs/detail_route.log`; do not infer placement PASS merely from marker presence or container exit code 0.
2. **DRT summary parsing is best-effort.** `summarize.py` extracts the last `DRT-0199 Number of violations` line. If formatting changes, it emits null; inspect `logs/detail_route.log` and `rpt/route_drc.rpt` manually. A missing/empty route report is not evidence of zero violations.
3. **KLayout status is intentionally not an automatic PASS.** `summary.json` reports item count/categories and remains pending manual review when no violations are parsed. `exit_code=0` means the pipeline completed, not that DRC passed.
4. **Deck scope:** the original `sky130A.lydrc` has `FEOL=false`, `BEOL=true`, `OFFGRID=true`. Thus `klayout_items == 0` means zero violations across all rule groups enabled in this A/B deck (BEOL and OFFGRID); it does not certify FEOL rules. A/B comparison remains valid because the same deck bytes and options are used. If the course's final criterion requires FEOL too, that is a separate acceptance-deck decision and must not be mixed into this A/B experiment.
5. This runner intentionally does not run Magic DRC, LVS, RCX or STA. Its scope is DRT + full-GDS export + the original KLayout deck. Those other checks are not implied to pass.
6. For complete provenance, retain the pinned GitHub asset commit `75901d73b17c91c166b368e2391c8c34d0043dda` and the seven downloaded asset files unchanged. The user download command performed Git Blob checks; keep its PASS output if available. Also save a local SHA256 inventory of all seven B assets with the experiment record.

## 4. Run decision

The scripts are syntactically valid per the owner's `bash -n` output, and static inspection found no blocker in the isolated execution chain. The experiment is ready for the owner to launch on the local WSL/Docker machine after confirming the intended output path is new.

Do not modify A artifacts or source files. If B fails, preserve the entire output directory and report `host.log` plus the failing stage log. If B completes, first review `summary.json`, `logs/detail_route.log`, `rpt/route_drc.rpt`, `rpt/drc_klayout.lyrdb`, and `outputs.sha256`; do not treat the exit code alone as acceptance.

No B run has been performed and no DRC pass is claimed.
