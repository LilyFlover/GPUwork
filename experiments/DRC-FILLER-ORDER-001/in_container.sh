#!/usr/bin/env bash
set -euo pipefail
[[ ${BASELINE_DIR:-} == /experiment && ${WORK_DIR:-} == /experiment/work &&
   ${FLOW_DIR:-} == /work/flow && ${CONT_REPO:-} == /work &&
   ${RTL_TOP:-} == NutShellGPUbackend && ${PDK:-} == sky130A &&
   ${SCL:-} == sky130_fd_sc_hd && ${FLOW_THREADS:-} == 2 ]] || exit 1
unset DRT_END_ITER DRT_END_ITER_EXT GDS_ALLOW_EMPTY
export PYTHONDONTWRITEBYTECODE=1
cd /work
sha256sum -c /experiment/a-flow.sha256 > /experiment/logs/source-verification.log
cd /experiment
sha256sum -c copied-odb.sha256

run() {
    local name=$1
    shift
    printf '%q ' "$@" > "logs/$name.command"
    printf '\n' >> "logs/$name.command"
    if "$@" > "logs/$name.log" 2>&1; then
        printf '0\n' > "logs/$name.exit"
    else
        local rc=$?
        printf '%s\n' "$rc" > "logs/$name.exit"
        printf '%s failed; see logs/%s.log\n' "$name" "$name" >&2
        return "$rc"
    fi
}

scl_ref="$PDK_ROOT/$PDK/libs.ref/$SCL"
tech_lef="$scl_ref/techlef/${SCL}__nom.tlef"
[[ -f $tech_lef ]] || tech_lef="$scl_ref/techlef/$SCL.tlef"
cell_lef="$scl_ref/lef/$SCL.lef"
[[ -f $cell_lef ]] || cell_lef="$scl_ref/lef/${SCL}_merged.lef"
gds_cells="$scl_ref/gds/$SCL.gds"
deck="$FLOW_DIR/drc/$PDK.lydrc"
for path in "$tech_lef" "$cell_lef" "$gds_cells" "$scl_ref/lib/$LIB_VIEW.lib" \
    "$deck" "$FLOW_DIR/klayout/$PDK.lyt" "$FLOW_DIR/lvs/sky130hd.cdl"; do
    [[ -r $path && -s $path ]] || { printf 'Missing input: %s\n' "$path" >&2; exit 1; }
done
sha256sum "$tech_lef" "$cell_lef" "$gds_cells" "$scl_ref/lib/$LIB_VIEW.lib" "$deck" \
    /experiment/06_detail_route_filler_first.tcl /drc-assets/in_container.sh > effective-inputs.sha256
run openroad_version openroad -version
run klayout_version klayout -v
run python_version python3 --version

# A's wrapper starts OpenROAD from /work/flow.
run detail_route bash -c 'cd "$FLOW_DIR"; exec openroad -exit -no_init /experiment/06_detail_route_filler_first.tcl'
[[ -s work/6_route.odb && -s def/route.def ]]
grep -Fxq '==== B: pre-route placement check returned ====' logs/detail_route.log
grep -Fxq '==== B: post-route placement check returned ====' logs/detail_route.log
grep -Fxq '==== detail route done ====' logs/detail_route.log
run write_def bash -c 'cd "$FLOW_DIR"; exec openroad -exit -no_init "$FLOW_DIR/09_write_gds.tcl"'
[[ -s def/final.def && -s netlist/final.v && -s netlist/final.cdl ]]
run lyt_tech python3 "$FLOW_DIR/util/generate_klayout_tech.py" \
    --template "$FLOW_DIR/klayout/$PDK.lyt" --output "$WORK_DIR/klayout.lyt" --lef-files "$tech_lef" "$cell_lef"
gds="$BASELINE_DIR/gds/$RTL_TOP.gds"
run gds_stream klayout -b -rd design_name="$RTL_TOP" -rd in_def="$BASELINE_DIR/def/final.def" \
    -rd in_files="$gds_cells" -rd seal_file="" -rd out_file="$gds" \
    -rd tech_file="$WORK_DIR/klayout.lyt" -rd layer_map="" -r "$FLOW_DIR/util/def2stream.py"
[[ -s $gds ]]
if grep -Fq '[ERROR]' logs/gds_stream.log; then
    printf 'GDS stream reported an error\n' >&2
    exit 1
fi

report="$BASELINE_DIR/rpt/drc_klayout.lyrdb"
run klayout_drc klayout -b -rd input="$gds" -rd report="$report" -r "$deck"
[[ -s $report ]]
sha256sum -c copied-odb.sha256
sha256sum -c effective-inputs.sha256 > logs/effective-input-verification.log
(cd /work && sha256sum -c /experiment/a-flow.sha256) > logs/final-source-verification.log
python3 /drc-assets/summarize.py "$report" "$RTL_TOP" logs/detail_route.log > summary.json
find work def gds netlist rpt logs summary.json -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > outputs.sha256
