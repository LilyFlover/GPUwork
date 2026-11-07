# H20 Stage B — Post-build Evidence Capture Handoff (No Rebuild)

- Date: 2026-11-07 (Asia/Shanghai)
- Request ID: `fused-slow-state-diagnostic/validation-build-h20-pilot`
- Source commit: `657ddbceb54780c87ac49da7dedf53e5045807fc`
- Upload operation: `op-20261107t061841z-30ccda5012aa43aabb4e09223ad6cc21`
- Build ID: `h20diag-20261107-01`
- Current status: configure/build succeeded according to user-returned logs; no executable has been run. Complete independent evidence review is still pending.

## 1. Additional preflight evidence now available

A second user-supplied preflight transcript (11,568 bytes) was found and read. It belongs to the same source operation/build staging path and reports:

- OS: Ubuntu 22.04.5 LTS; kernel `5.15.0-164-generic`; x86_64.
- CMake 3.22.1; NVCC 12.6.85; GNU host compiler 11.4.0.
- NVCC architecture lists contain `compute_90` and `sm_90`.
- `nvidia-smi -L` reports GPU 0 as NVIDIA H20, UUID `GPU-56457adf-753e-a4f6-1a65-163f76a3611c`.
- The GPU query reports driver 610.57.04 but PCI bus ID as `[N/A]`.
- `/proc/driver/nvidia/gpus` lists multiple H20 devices and host PCI locations. These host-level entries must not be substituted for the logical CUDA device's UUID/PCI identity in the actual inference process.

This improves the preflight evidence picture, but does not replace the actual device metadata emitted by the infer process.

## 2. Official host-support assessment

NVIDIA CUDA 12.6 Update 2's Linux guide states:

- x86_64 GCC versions 6.x–13.2 are supported; observed GNU 11.4.0 is within this range.
- Its Table 1 lists x86_64 Ubuntu 22.04.z with z <= 4 and kernel 6.5.0-27. The observed Ubuntu 22.04.5 / kernel 5.15.0-164 combination is not an exact row in that table.
- Section 1.2 separately states CUDA support for Ubuntu 22.04.x through the OS's standard EOSS.

Therefore: **the selected host compiler version is within NVIDIA's stated range; the exact Ubuntu point-release/kernel qualification is a caveat, not proof of incompatibility.** Record it explicitly. Do not silently claim the exact OS/kernel tuple is listed in Table 1, and do not change/upgrade the host or toolkit in this task.

Official reference:
https://docs.nvidia.com/cuda/archive/12.6.2/cuda-installation-guide-linux/index.html

## 3. Critical path correction for manifest capture

`capture_build_manifest.py` requires `--output` to resolve inside the diagnostic runtime root (`DIAG`). Do **not** place its output directly under `$EVIDENCE`, which is a sibling under `$SOURCE_ROOT`. The command below writes the manifest to:

`$DIAG/build-manifest-h20diag-20261107-01.json`

and then copies it into the evidence directory. The toolchain attestation is also written under `DIAG`. This avoids a guaranteed `output must be within isolated diagnostic directory` failure.

## 4. Fastest next operation: capture metadata and package evidence only

Run the following in the existing Windows-launched `ssh gemini` shell. It does not configure, compile, rebuild, run either binary, invoke infer, change model/data, or start the Pilot. It only:
- verifies the existing build and already-existing evidence paths;
- verifies the original model/test-data assets read-only;
- creates unique toolchain/build manifests from actual file descriptors;
- copies the actual build evidence and binaries into a scoped evidence package;
- creates one unique ZIP in an existing designated sync-export directory.

The read-only directory search on 2026-11-07 found only `/gemini/code/gpu-hw1-sync`; no existing exports/outgoing/return directory exists. Create one new, private, build-scoped export directory under the sync root (never under the protected original project) with this one-time command, in the same SSH shell, before running the capture block:

```bash
set -euo pipefail
SYNC_ROOT='/gemini/code/gpu-hw1-sync'
EXPORT_PARENT="$SYNC_ROOT/exports"
BUILD_ID='h20diag-20261107-01'
SYNC_EXPORT_DIR="$EXPORT_PARENT/$BUILD_ID"
test -d "$SYNC_ROOT"
test "$(realpath -e "$SYNC_ROOT")" = "$SYNC_ROOT"
if [[ -e "$EXPORT_PARENT" || -L "$EXPORT_PARENT" ]]; then
  echo "STOP: export parent already exists; inspect it, do not overwrite" >&2
  exit 1
fi
mkdir -m 700 -- "$EXPORT_PARENT"
mkdir -m 700 -- "$SYNC_EXPORT_DIR"
test -d "$SYNC_EXPORT_DIR" && test ! -L "$SYNC_EXPORT_DIR"
export SYNC_EXPORT_DIR
printf 'SYNC_EXPORT_DIR=%s\\n' "$SYNC_EXPORT_DIR"
stat -c 'mode=%a owner=%U:%G path=%n' "$SYNC_EXPORT_DIR"
```

This creates only the previously absent `/gemini/code/gpu-hw1-sync/exports/h20diag-20261107-01` directory. It does not touch the completed incoming Push operation or `/gemini/code/gpu-hw1`. The final evidence ZIP is unique to this build ID. Keep the same SSH shell so the exported variable is available to the capture block.

```bash
set -euo pipefail

SOURCE_ROOT='/gemini/code/gpu-hw1-sync/incoming/op-20261107t061841z-30ccda5012aa43aabb4e09223ad6cc21/source'
BUILD_ID='h20diag-20261107-01'
SOURCE_ROOT="$(realpath -e "$SOURCE_ROOT")"
case "$SOURCE_ROOT/" in
  /gemini/code/gpu-hw1-sync/incoming/op-*/source/) ;;
  *) echo 'STOP: source root is not the verified isolated staging path' >&2; exit 1 ;;
esac

DIAG="$SOURCE_ROOT/diagnostics/fused_slow_state_v2_1"
BUILD="$DIAG/build-$BUILD_ID"
EVIDENCE="$SOURCE_ROOT/stage-b-evidence-$BUILD_ID"
P="$EVIDENCE/preflight"
NVCC='/usr/local/cuda-12.6/bin/nvcc'
HOST_CXX='/usr/bin/x86_64-linux-gnu-g++-11'

# These are the project's documented original asset paths. The checks below
# fail closed if this H20 host does not have the expected files at those paths.
TEST_IMAGES='/gemini/code/gpu-hw1/data/test_images.f32'
TEST_LABELS='/gemini/code/gpu-hw1/data/test_labels.i32'
MODEL_DIR='/gemini/code/gpu-hw1/model'
OFFICIAL_MANIFEST='/gemini/code/gpu-hw1/data/manifest.json'

BUNDLE_MANIFEST="$SOURCE_ROOT/../manifest.json"
BUNDLE_COMPLETE="$SOURCE_ROOT/../COMPLETE.json"
SOURCE_ZIP="$SOURCE_ROOT/../source.zip"
EXPECTED_SOURCE_SUMS="$SOURCE_ROOT/codex_work/fused_diagnostics_runtime_20261106/FDR04_TAIL_GUARD_SHA256SUMS"

TOOLCHAIN_JSON="$DIAG/toolchain-approved-$BUILD_ID.json"
BUILD_MANIFEST="$DIAG/build-manifest-$BUILD_ID.json"
HOST_SUPPORT_RECORD="$EVIDENCE/host-support-review.txt"
GEN="$EVIDENCE/generated-build-files"

for f in "$BUILD/CMakeCache.txt" "$BUILD/compile_commands.json" \
         "$BUILD/architecture-evidence.txt" "$BUILD/infer_host_timed" \
         "$BUILD/infer_stage_timed" "$P/cmake.stdout" "$P/nvcc.stdout" \
         "$P/host_cxx.stdout" "$P/arch.stdout" "$P/code.stdout" \
         "$P/os_release.stdout" "$P/uname.stdout" "$P/gpu_list.stdout" \
         "$P/gpu_query.stdout" "$P/gpu_driver.stdout" \
         "$BUNDLE_MANIFEST" "$BUNDLE_COMPLETE" "$SOURCE_ZIP" \
         "$EXPECTED_SOURCE_SUMS" "$NVCC" "$HOST_CXX" \
         "$TEST_IMAGES" "$TEST_LABELS" "$MODEL_DIR/model.bin" "$OFFICIAL_MANIFEST"; do
  test -s "$f" || { echo "STOP: required file missing/empty: $f" >&2; exit 1; }
done
test -d "$BUILD" && test ! -L "$BUILD"
test -d "$EVIDENCE" && test -d "$P"
for f in "$TOOLCHAIN_JSON" "$BUILD_MANIFEST" "$HOST_SUPPORT_RECORD" \
         "$EVIDENCE/toolchain-approved.json" "$EVIDENCE/build_manifest.json" \
         "$EVIDENCE/source-bundle-manifest.json" "$EVIDENCE/source-bundle-COMPLETE.json" \
         "$EVIDENCE/source-bundle.zip" "$EVIDENCE/reviewed_source.sha256" \
         "$EVIDENCE/build_output.sha256" "$EVIDENCE/SHA256SUMS" "$EVIDENCE/capture" "$GEN"; do
  if test -e "$f" || test -L "$f"; then
    echo "STOP: refusing to overwrite prior evidence: $f" >&2
    exit 1
  fi
done

# Confirm the uploaded manifest/COMPLETE still bind the expected source.
ACTUAL_MANIFEST_SHA="$(sha256sum "$BUNDLE_MANIFEST" | awk '{print $1}')"
[[ "$ACTUAL_MANIFEST_SHA" == '600608f4b4478a068bd551299a88834e375cdf8887a3790b9c1ca90e97ee64d4' ]]
python3 - "$BUNDLE_MANIFEST" "$BUNDLE_COMPLETE" <<'PY'
import json, sys
m, c = [json.load(open(p, encoding="utf-8")) for p in sys.argv[1:]]
assert m["commit"] == "657ddbceb54780c87ac49da7dedf53e5045807fc"
assert m["branch"] == "codex/fused-diagnostic-runtime-20261106"
assert m["source_profile"] == "fused-diagnostic-v2.1"
assert c["state"] == "complete" and c["commit"] == m["commit"]
assert c["file_count"] == 53 and c["source_profile"] == m["source_profile"]
PY

# Read-only verification of the official test set and original model.
python3 - "$TEST_IMAGES" "$TEST_LABELS" "$MODEL_DIR/model.bin" "$OFFICIAL_MANIFEST" <<'PY'
import hashlib, json, pathlib, sys
images, labels, model, manifest = map(pathlib.Path, sys.argv[1:])
def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1024*1024), b""):
            h.update(b)
    return h.hexdigest()
assert images.stat().st_size == 31_360_000
assert labels.stat().st_size == 40_000
assert model.stat().st_size == 82_108
m = json.loads(manifest.read_text(encoding="utf-8"))
raw = {
 "train-images-idx3-ubyte.gz":"f68b3c2dcbeaaa9fbdd348bbdeb94873",
 "train-labels-idx1-ubyte.gz":"d53e105ee54ea40749a09fcbcd1e9432",
 "t10k-images-idx3-ubyte.gz":"9fb629c4189551a2d022fa330f9573f3",
 "t10k-labels-idx1-ubyte.gz":"ec29112dd5afa0611ce80d1b7f02629c",
}
t = m["splits"]["test"]
assert m.get("raw_md5") == raw
assert all(t.get(k) == v for k,v in {"N":10000,"C":1,"H":28,"W":28,"K":10}.items())
assert t["images_sha256"] == sha(images)
assert t["labels_sha256"] == sha(labels)
print("ASSET_IDENTITY=PASS")
print("images_sha256=", sha(images))
print("labels_sha256=", sha(labels))
print("model_sha256=", sha(model))
print("official_manifest_sha256=", sha(manifest))
PY

# Record the official CUDA host-support review, including the point-release caveat.
cat > "$HOST_SUPPORT_RECORD" <<'EOF'
NVIDIA CUDA 12.6 Update 2 — official host support review
Reference: https://docs.nvidia.com/cuda/archive/12.6.2/cuda-installation-guide-linux/index.html
Observed OS: Ubuntu 22.04.5 LTS (x86_64)
Observed kernel: 5.15.0-164-generic
Observed host compiler: GNU g++ 11.4.0
Observed toolkit: CUDA 12.6.85
Observed CMake: 3.22.1

NVIDIA guide Table 2 lists x86_64 GCC 6.x–13.2; GNU 11.4.0 is within that range.
NVIDIA guide Table 1 lists x86_64 Ubuntu 22.04.z (z <= 4), kernel 6.5.0-27.
The observed Ubuntu 22.04.5 / kernel 5.15.0-164 tuple is not an exact row in Table 1.
Section 1.2 separately states CUDA support for Ubuntu 22.04.x through the OS standard EOSS.
Assessment: host compiler version is within NVIDIA's supported range; exact OS point-release/kernel qualification is a caveat, not proof of incompatibility. This caveat is intentionally preserved and not represented as an exact Table 1 match.
No host/toolkit upgrade, installation, or configuration change was made for this review.
Reviewed by ChatGPT against the supplied preflight transcript on 2026-11-07 (Asia/Shanghai).
EOF

# Generate the attestation from actual H20 paths and retained preflight outputs.
python3 - "$P" "$NVCC" "$HOST_CXX" "$TOOLCHAIN_JSON" <<'PY'
import hashlib, json, pathlib, re, sys
p, nvcc, host, output = map(pathlib.Path, sys.argv[1:])
def desc(path):
    path = path.resolve(strict=True)
    assert path.is_file()
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1024*1024), b""):
            h.update(b)
    return {"path":str(path), "size":path.stat().st_size, "sha256":h.hexdigest()}
cmake = (p/"cmake.stdout").read_text()
cuda = (p/"nvcc.stdout").read_text()
host_text = (p/"host_cxx.stdout").read_text()
arch = (p/"arch.stdout").read_text()
code = (p/"code.stdout").read_text()
os_text = (p/"os_release.stdout").read_text()
uname = (p/"uname.stdout").read_text()
assert re.search(r"cmake version 3\.22\.1", cmake)
assert re.search(r"release 12\.6, V12\.6\.85", cuda)
assert "11.4.0" in host_text
assert "compute_90" in arch and "sm_90" in code
assert "Ubuntu 22.04.5" in os_text and "5.15.0-164" in uname
names = ["cmake.stdout","nvcc.stdout","host_cxx.stdout","arch.stdout","code.stdout",
         "os_release.stdout","uname.stdout","gpu_list.stdout","gpu_query.stdout",
         "gpu_driver.stdout","gpu_proc.stdout"]
obj = {
 "status":"approved_for_future_build",
 "cmake_version":"3.22.1",
 "cuda_version":"12.6.85",
 "host_version":"11.4.0",
 "host_compiler_id":"GNU",
 "official_host_support_reviewed":True,
 "review_reference":"https://docs.nvidia.com/cuda/archive/12.6.2/cuda-installation-guide-linux/index.html",
 "nvcc":desc(nvcc),
 "host":desc(host),
 "preflight_evidence":[desc(p/name) for name in names],
 "host_os_review":{
   "distribution":"Ubuntu 22.04.5 LTS",
   "kernel":"5.15.0-164-generic",
   "qualification_note":"GCC version is within NVIDIA Table 2; exact Ubuntu point-release/kernel tuple is not an exact Table 1 row. See attached host-support-review.txt."
 }
}
with output.open("x", encoding="utf-8", newline="\n") as f:
    json.dump(obj, f, ensure_ascii=False, indent=2, allow_nan=False)
    f.write("\n")
print("TOOLCHAIN_ATTESTATION_CREATED", output)
PY

# The capture tool requires its output to live under DIAG, not under EVIDENCE.
mkdir "$EVIDENCE/capture"
set +e
python3 "$DIAG/capture_build_manifest.py" \
  --implementation-commit 657ddbceb54780c87ac49da7dedf53e5045807fc \
  --source-review-reference 'https://github.com/LilyFlover/GPUwork/blob/main/codex_work/coordination/outbox/2026-11-06-fdr04-third-static-review.md' \
  --build-dir "$BUILD" --toolchain-attestation "$TOOLCHAIN_JSON" \
  --images "$TEST_IMAGES" --labels "$TEST_LABELS" --model-dir "$MODEL_DIR" \
  --official-manifest "$OFFICIAL_MANIFEST" --output "$BUILD_MANIFEST" \
  > "$EVIDENCE/capture/build_manifest.stdout" 2> "$EVIDENCE/capture/build_manifest.stderr"
CAPTURE_RC=$?
set -e
printf '%s\n' "$CAPTURE_RC" > "$EVIDENCE/capture/build_manifest.exit_code"
if [[ "$CAPTURE_RC" -ne 0 ]]; then
  echo "STOP: capture_build_manifest.py failed; preserve all files, do not retry/overwrite" >&2
  exit "$CAPTURE_RC"
fi

# Copy the new attestations and the original upload identity into the scoped evidence.
cp -- "$TOOLCHAIN_JSON" "$EVIDENCE/toolchain-approved.json"
cp -- "$BUILD_MANIFEST" "$EVIDENCE/build_manifest.json"
cp -- "$BUNDLE_MANIFEST" "$EVIDENCE/source-bundle-manifest.json"
cp -- "$BUNDLE_COMPLETE" "$EVIDENCE/source-bundle-COMPLETE.json"
cp -- "$SOURCE_ZIP" "$EVIDENCE/source-bundle.zip"
cp -- "$EXPECTED_SOURCE_SUMS" "$EVIDENCE/reviewed_source.sha256"
{
  stat -c '%s %n' "$BUILD/infer_host_timed" "$BUILD/infer_stage_timed"
  sha256sum "$BUILD_MANIFEST" "$BUILD/infer_host_timed" "$BUILD/infer_stage_timed"
} > "$EVIDENCE/build_output_inventory.txt"

# Copy the exact build files and binaries for independent re-hashing; do not execute them.
mkdir "$GEN"
for rel in \
  CMakeCache.txt compile_commands.json architecture-evidence.txt \
  CMakeFiles/3.22.1/CMakeCUDACompiler.cmake \
  CMakeFiles/3.22.1/CMakeCXXCompiler.cmake \
  CMakeFiles/infer_host_timed.dir/link.txt \
  CMakeFiles/infer_stage_timed.dir/link.txt \
  infer_host_timed infer_stage_timed; do
  src="$BUILD/$rel"
  test -f "$src" && test ! -L "$src" || { echo "STOP: build artifact missing or symlink: $src" >&2; exit 1; }
  dst="$GEN/$rel"
  mkdir -p "$(dirname "$dst")"
  cp -p -- "$src" "$dst"
done

# Preserve the complete original preflight/configure/build stdout/stderr/exit files.
find "$EVIDENCE" -type l -print -quit | grep -q . && {
  echo 'STOP: symlink found in evidence tree' >&2; exit 1;
} || true
(
  cd "$EVIDENCE"
  find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum
) > "$EVIDENCE/SHA256SUMS"

: "${SYNC_EXPORT_DIR:?Run the one-time build-scoped export-directory setup above in this SSH shell}"
test -d "$SYNC_EXPORT_DIR" && test ! -L "$SYNC_EXPORT_DIR"
SYNC_EXPORT_DIR="$(realpath -e "$SYNC_EXPORT_DIR")"
case "$SYNC_EXPORT_DIR/" in
  /gemini/code/gpu-hw1/*) echo 'STOP: export path is inside protected original project' >&2; exit 1 ;;
esac

python3 - "$EVIDENCE" "$SYNC_EXPORT_DIR" "$BUILD_ID" <<'PY'
import hashlib, pathlib, sys, zipfile
evidence, exports = map(pathlib.Path, sys.argv[1:3])
build_id = sys.argv[3]
def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024), b""): h.update(b)
    return h.hexdigest()
assert evidence.is_dir() and exports.is_dir()
files = sorted(p for p in evidence.rglob("*") if p.is_file())
assert files and all(not p.is_symlink() for p in files)
assert sum(p.stat().st_size for p in files) <= 300*1024*1024
out = exports / ("build-evidence-" + build_id + ".zip")
sidecar = pathlib.Path(str(out) + ".sha256")
assert not out.exists() and not sidecar.exists()
with zipfile.ZipFile(out, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for p in files:
        z.write(p, p.relative_to(evidence).as_posix())
assert out.stat().st_size <= 100*1024*1024
with sidecar.open("x", encoding="ascii") as f:
    f.write(sha(out) + "  " + out.name + "\n")
print("EVIDENCE_ZIP=" + str(out))
print("EVIDENCE_ZIP_SHA256=" + sha(out))
print("EVIDENCE_FILES=" + str(len(files)))
print("EVIDENCE_BYTES=" + str(sum(p.stat().st_size for p in files)))
PY
```

If any check fails, preserve all files and report the exact failure. Do not rebuild, run either executable, delete partial files, or create a second capture under the same names.

## 4A. User-returned H20 capture result — package generated, independent review pending

On 2026-11-07, the owner returned the final output from the capture/package block. The output reports:

- `ASSET_IDENTITY=PASS`.
- Test images SHA256: `bc9f8f501f39b3ca61f899a2f402edf2024bde012b73223431b6bd735e47a165`.
- Test labels SHA256: `52aa149c856ca033d02e1d2e5cc61033b4c56ed4a56f0edc328206a178c42126`.
- Model SHA256: `91d6e6b88f1c7140bcfe97ca86316d9b4920e73361b82d6712227b6ce7d22fd9`.
- Official data manifest SHA256: `ff4b4554faf294ec2a0caf25d882c693c4ef1580ae0a81576e397aa83f583214`.
- Toolchain attestation was created at the build-scoped diagnostic path.
- Evidence ZIP: `/gemini/code/gpu-hw1-sync/exports/h20diag-20261107-01/build-evidence-h20diag-20261107-01.zip`.
- ZIP SHA256: `9219da855d82156ea0ac17d42db7bd4eddf76aecd6370d202e823e4865e63ef2`.
- Evidence inventory: 103 files; 3,333,713 uncompressed bytes.

These are user-returned terminal claims, not yet independently re-hashed by ChatGPT. The capture output excerpt does not include all intermediate stdout/stderr, so the returned ZIP and its internal inventory remain the authoritative review target. Do not treat `ASSET_IDENTITY=PASS` as proof that the model matches a historical cohort until the build manifest is checked against the known cohort metadata.

Next: use the already deployed Windows v2 sync tool's `Pull` action with the exact remote ZIP path above. Preserve the resulting incoming operation and archives; attach the pulled `archives/<operation_id>/result.zip` here. No inference binary has been executed and the Pilot remains unreleased.

## 5. Return the ZIP and release the Pilot gate

1. In Windows PowerShell, use the already deployed/verified v2 sync tool and run `-Action Pull -RemoteFile <the exact EVIDENCE_ZIP path printed above>`. Preserve the Pull operation and its hash/complete status.
2. Attach the downloaded ZIP here (or publish its exact files and inventory to the isolated evidence branch).
3. ChatGPT will verify the uploaded bundle, attestation, full build manifest, assets, compiler commands, build artifacts and executable hashes.
4. If the full evidence review passes, the existing owner authorization already covers the pre-registered **12-pair / 48-process Pilot**. No duplicate approval request is needed. ChatGPT will generate a phase approval bound to the actual build-manifest SHA256 and frozen Pilot schedule, then provide the exact run command.
5. Do not run Window 1/2, 101-pair runs, `finalize.py`, `pack.py`, merge or default promotion.

### Pilot identity caution

The current `nvidia-smi` preflight reports PCI bus ID as `[N/A]`. The frozen Pilot policy still requires UUID and PCI identity from the actual inference process and fails closed if either is unavailable. Do not substitute a host-level `/proc` PCI entry or silently relax the identity policy. If the CUDA runtime also reports PCI unavailable, preserve the failed/incomplete evidence and ask for a separate explicit decision; the owner's broad risk tolerance does not justify fabricating device identity.

## 6. Actions not performed

No binary was run, no infer/CUDA runtime was started, no Pilot was started, no source/model/data/default was modified, and no historical archive was changed by this handoff.
