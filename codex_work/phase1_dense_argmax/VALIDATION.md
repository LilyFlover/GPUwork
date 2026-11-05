# Phase 1 实际验证记录

日期：2026-11-05。只区分实际完成的检查，不以云端编译代替 H20 功能/性能验证。

| 检查 | 结果 |
|---|---|
| 原 24 个跟踪文件及136个交接文件 | 逐文件哈希不变 |
| baseline/ 四份源码 | 与冻结交接哈希一致 |
| CUDA 12.6.85 / sm_90 / Ubuntu22.04 / GCC11.4 | 四个独立目标编译链接成功 |
| 生产 head 编译报告 | 32 registers、1 barrier、2600-byte shared、0 spill load/store |
| Python 语法与11项CPU测试 | 全部通过 |
| GPU CTest | 实际启动，exit8，2/2在CUDA初始化失败，未进入数值检查 |
| infer_dense_argmax | 实际启动，exit1，stdout0字节，CUDA初始化失败 |
| 完整数据驱动 verify | 因精简包缺少test_images.f32在前置校验拒绝，没有性能结果 |
| 新H20准确率、时延、101次尾部分布 | 未验证，不给推测数值 |

原模型和图未改，默认配置未改；没有进行真实模型训练、Graph或多stream实验。


## CPU tests (synthetic fixtures only)

```text
test_interleaved_order_balanced (test_phase1.Phase1Tests.test_interleaved_order_balanced) ... ok
test_mean_and_max_regression_cannot_hide_behind_p95 (test_phase1.Phase1Tests.test_mean_and_max_regression_cannot_hide_behind_p95) ... ok
test_metadata_rejects_wrong_configuration (test_phase1.Phase1Tests.test_metadata_rejects_wrong_configuration) ... ok
test_missing_assets_fail_before_experiment (test_phase1.Phase1Tests.test_missing_assets_fail_before_experiment) ... ok
test_process_time_and_raw_logs_are_real (test_phase1.Phase1Tests.test_process_time_and_raw_logs_are_real) ... ok
test_source_bundle_is_additive_and_self_contained (test_phase1.Phase1Tests.test_source_bundle_is_additive_and_self_contained) ... ok
test_statistics_keep_slow_samples (test_phase1.Phase1Tests.test_statistics_keep_slow_samples) ... ok
test_statistics_reject_invalid_or_unpaired_values (test_phase1.Phase1Tests.test_statistics_reject_invalid_or_unpaired_values) ... ok
test_stdout_contract (test_phase1.Phase1Tests.test_stdout_contract) ... ok
test_tail_regression_not_accepted (test_phase1.Phase1Tests.test_tail_regression_not_accepted) ... ok
test_timeout_terminates_child_and_keeps_failure_logs (test_phase1.Phase1Tests.test_timeout_terminates_child_and_keeps_failure_logs) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.139s

OK
```

## CUDA targets

```text
ptxas info    : Function properties for _Z19phase1_dense_argmaxILb0EEvPKfS1_S1_PiPfi
    0 bytes stack frame, 0 bytes spill stores, 0 bytes spill loads
ptxas info    : Used 32 registers, used 1 barriers, 2600 bytes smem
ptxas info    : Function properties for _Z19phase1_dense_argmaxILb0EEvPKfS1_S1_PiPfi
    0 bytes stack frame, 0 bytes spill stores, 0 bytes spill loads
ptxas info    : Used 32 registers, used 1 barriers, 2600 bytes smem
[ 50%] Built target infer_dense_argmax
[ 62%] Built target infer_reference
[ 87%] Built target baseline_cuda_tests
ptxas info    : Function properties for _Z19phase1_dense_argmaxILb0EEvPKfS1_S1_PiPfi
    0 bytes stack frame, 0 bytes spill stores, 0 bytes spill loads
ptxas info    : Used 32 registers, used 1 barriers, 2600 bytes smem
[100%] Built target phase1_cuda_tests
```


## GPU CTest attempt

```text
Internal ctest changing into directory: /src/work/phase1/build
Test project /src/work/phase1/build
    Start 1: frozen_baseline_numerics
1/2 Test #1: frozen_baseline_numerics .........***Failed    0.00 sec
error: cudaGetDeviceCount(&count): CUDA driver version is insufficient for CUDA runtime version

    Start 2: dense_argmax_correctness
2/2 Test #2: dense_argmax_correctness .........***Failed    0.00 sec
error: cudaGetDeviceCount(&count): CUDA driver version is insufficient for CUDA runtime version


0% tests passed, 2 tests failed out of 2

Total Test time (real) =   0.01 sec

The following tests FAILED:
	  1 - frozen_baseline_numerics (Failed)
	  2 - dense_argmax_correctness (Failed)
Errors while running CTest
```


## CLI CUDA initialization error

```text
error: cudaGetDeviceCount(&count): CUDA driver version is insufficient for CUDA runtime version
```


## Full dataset prerequisite check

```text
Traceback (most recent call last):
  File "/workspace/GPUwork/codex_work/phase1_dense_argmax/run_experiment.py", line 276, in <module>
    sys.exit(main())
             ^^^^^^
  File "/workspace/GPUwork/codex_work/phase1_dense_argmax/run_experiment.py", line 123, in main
    pins = verify_pins(root)
           ^^^^^^^^^^^^^^^^^
  File "/workspace/GPUwork/codex_work/phase1_dense_argmax/run_experiment.py", line 40, in verify_pins
    if digest(root / name) != expected:
       ^^^^^^^^^^^^^^^^^^^
  File "/workspace/GPUwork/codex_work/phase1_dense_argmax/run_experiment.py", line 23, in digest
    with pathlib.Path(path).open('rb') as f:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/pathlib.py", line 1013, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '/workspace/GPUwork/work/handoff-20261105/source/gpu-hw1/data/test_images.f32'
```
