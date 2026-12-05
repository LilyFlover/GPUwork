# =============================================================================
# NutShellGPUbackend
# Version：1.0
# Authors：Di Zhao  (zhaodi@ucas.ac.cn), Trae CN
# DRC-FILLER-ORDER-001 B: insert fillers before TritonRoute.
# 产物：work/6_route.odb、def/route.def、rpt/route_drc.rpt
# =============================================================================
set ::env(STAGE) 06_detail_route
source $::env(FLOW_DIR)/config.tcl

or_load_db $D_WORK/5_grt.odb

# 不传 via_in_pin：sky130_fd_sc_hd__clkinv_16 的 A 引脚在 met1 上（140nm 细条），
# via_in_pin met1/met1 会让 TritonRoute 的 AP 生成对其失效（DRT-0073 No access point）。
# ORFS sky130hd 本就不开 via_in_pin（对齐上游）。
# DRT_END_ITER：demo 裁剪口。大设计违例收敛要十几轮（2 核 20h+），demo 只看 GDS
# 架构分区时显式给 1（跑完第 0 轮主布线 + 1 轮修复就收尾）；学生基线不传，用默认上限
set drt_args [list -output_drc $D_RPT/route_drc.rpt -verbose 1]
if {[info exists ::env(DRT_END_ITER)] && $::env(DRT_END_ITER) ne ""} {
    lappend drt_args -droute_end_iter $::env(DRT_END_ITER)
}
# Same single list argument and ordering as A.
puts "==== B: filler placement before detail route ===="
filler_placement $FILL_CELLS
if {[catch {check_placement -verbose} placement_error]} {
    puts stderr "B pre-route placement failed: $placement_error"
    exit 1
}
puts "==== B: pre-route placement check returned ===="

detailed_route {*}$drt_args
if {[catch {check_placement -verbose} placement_error]} {
    puts stderr "B post-route placement failed: $placement_error"
    exit 1
}
puts "==== B: post-route placement check returned ===="
report_design_area

write_db  $D_WORK/6_route.odb
write_def $D_DEF/route.def
puts "==== detail route done ===="
