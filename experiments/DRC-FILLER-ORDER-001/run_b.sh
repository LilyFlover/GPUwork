#!/usr/bin/env bash
set -euo pipefail

die() { printf '%s\n' "$*" >&2; exit 1; }
[[ $# == 4 ]] || die "Usage: bash run_b.sh REPO NEW_OUTPUT_DIR A_5_GRT_SHA256 A_IMAGE_ID"
assets=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
repo=$(realpath -e -- "$1")
out=$(realpath -m -- "$2")
expected_odb=$3
expected_image=$4
[[ $expected_odb =~ ^[a-f0-9]{64}$ && $expected_image =~ ^sha256:[a-f0-9]{64}$ ]] ||
    die "Supply the verified A ODB SHA256 and Docker image ID"
# Docker --mount uses comma-separated fields; reject ambiguous mount sources.
[[ $repo != *[,\"]* && $out != *[,\"]* && $assets != *[,\"]* ]] || die "Unsupported mount path"
[[ $out != "$repo" && $repo != "$out/"* ]] || die "Output cannot contain the source repository"
[[ ! -e $2 && ! -L $2 && ! -e $out && ! -L $out ]] || die "Output already exists"
[[ -d $(dirname -- "$out") ]] || die "Output parent must already exist"
baseline="$repo/baseline_student"
[[ $(realpath -e -- "$baseline") == "$baseline" ]] || die "Expected a physical baseline_student directory"
[[ $out != "$baseline" && $out != "$baseline/"* ]] || die "Output would be inside A"
odb="$baseline/work/5_grt.odb"
[[ $(realpath -e -- "$odb") == "$odb" && -f $odb && -s $odb ]] || die "Missing or redirected A ODB"

mkdir -- "$out"
trap 'rc=$?; printf "%s\n" "$rc" > "$out/exit_code"; exit "$rc"' EXIT
# Capture all host preflight diagnostics, including failures.
exec > >(tee "$out/host.log") 2>&1
mkdir "$out"/{work,rpt,logs,def,gds,netlist}
cp -- "$assets/a-flow.sha256" "$out/a-flow.sha256"
cp -- "$assets/06_detail_route_filler_first.tcl" "$out/06_detail_route_filler_first.tcl"
cd "$repo"
export GIT_OPTIONAL_LOCKS=0 LC_ALL=C
[[ $(realpath -e -- "$(git rev-parse --show-toplevel)") == "$repo" ]] || die "Not the source repository root"
git rev-parse HEAD > "$out/source-commit.txt"
git status --short --untracked-files=all -- flow/ > "$out/flow-status.txt"
git status --short --untracked-files=normal > "$out/git-status.txt"
[[ $(cat "$out/source-commit.txt") == d832f3b098ce9b6c016bac0ff02836f5a28f78eb ]] ||
    die "Local HEAD differs from the declared A source revision"
[[ -z $(find flow -type l -print -quit) && ! -L flow ]] || die "flow/ contains a symlink"
find flow -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > "$out/local-flow.sha256"
cmp "$out/a-flow.sha256" "$out/local-flow.sha256" || die "Local flow differs from the uploaded A snapshot"

odb_size=$(stat -c %s -- "$odb")
available=$(df -PB1 -- "$out" | awk 'NR==2 {print $4}')
printf 'odb_bytes=%s\navailable_bytes=%s\n' "$odb_size" "$available" > "$out/disk.txt"
(( available >= 3 * odb_size + 1073741824 )) || die "Insufficient output space for ODB copy and products"
df -h -- "$out"
docker info --format '{{.NCPU}} {{.MemTotal}}' > "$out/docker-resources.txt"
read -r daemon_cpus daemon_memory < "$out/docker-resources.txt"
(( daemon_cpus >= 2 && daemon_memory >= 9 * 1024 * 1024 * 1024 )) || die "Docker daemon resources below A limits"

# Read the compared snapshot's literal Docker environment exactly as A's wrapper does.
grep -vE '^[[:space:]]*(#|$)' flow/env.config > "$out/docker.env"
image=efabless/openlane:2024.09.22
digest=sha256:2fdd0188a586494b2660cee080fb5a4ee1c41117a75495fc037e84a9f6d31d42
image_id=$(docker image inspect "$image" --format '{{.Id}}')
digests=$(docker image inspect "$image" --format '{{range .RepoDigests}}{{println .}}{{end}}')
printf 'tag=%s\nid=%s\nrepo_digests=%s\n' "$image" "$image_id" "$digests" > "$out/image.txt"
[[ $image_id == "$expected_image" ]] || die "Image ID does not match A"
if [[ -n $digests ]]; then
    grep -Fxq "efabless/openlane@$digest" <<< "$digests" ||
        die "Image repo digest differs from uploaded env.config"
fi

actual=$(sha256sum < "$odb")
[[ ${actual%% *} == "$expected_odb" ]] || die "A ODB hash mismatch"
cp -- "$odb" "$out/work/5_grt.odb"
copy_hash=$(sha256sum < "$out/work/5_grt.odb")
[[ "$copy_hash" == "$actual" && $(sha256sum < "$odb") == "$actual" ]] || die "ODB changed during copy"
printf '%s  %s\n%s  %s\n' "${actual%% *}" "$odb" "${copy_hash%% *}" work/5_grt.odb > "$out/input.sha256"
printf '%s  work/5_grt.odb\n' "$expected_odb" > "$out/copied-odb.sha256"
chmod a-w "$out/work/5_grt.odb"

container="drc-filler-order-001-b-$(cat /proc/sys/kernel/random/uuid)"
printf '%s\n' "$container" > "$out/container-name.txt"
args=(docker run --rm --name "$container" --pull never --network none
      --cpus 2 --memory 9g --memory-swap 9g --env-file "$out/docker.env"
      -e BASELINE_DIR=/experiment -e WORK_DIR=/experiment/work
      --mount "type=bind,src=$repo,dst=/work,readonly"
      --mount "type=bind,src=$out,dst=/experiment"
      --mount "type=bind,src=$assets,dst=/drc-assets,readonly"
      -w /work/flow --entrypoint /bin/bash "$image_id" /drc-assets/in_container.sh)
printf '%q ' "${args[@]}" > "$out/docker-command.txt"
printf '\n' >> "$out/docker-command.txt"
"${args[@]}"
