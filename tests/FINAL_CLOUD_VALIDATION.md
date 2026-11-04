# Final optimization cloud validation — 2026-11-04

Actual cloud commands only. No H20, model/model.bin, result.png or original metrics were present. No candidate speed, final accuracy, or <=20 ms result is claimed. Temporary synthetic unit-test fixtures are not experiment results.


## Initial CUDA 12.6 / sm_90 build

```text
nvcc: NVIDIA (R) Cuda compiler driver
Copyright (c) 2005-2024 NVIDIA Corporation
Built on Tue_Oct_29_23:50:19_PDT_2024
Cuda compilation tools, release 12.6, V12.6.85
Build cuda_12.6.r12.6/compiler.35059454_0
-- The CXX compiler identification is GNU 11.4.0
-- The CUDA compiler identification is NVIDIA 12.6.85
-- Detecting CXX compiler ABI info
-- Detecting CXX compiler ABI info - done
-- Check for working CXX compiler: /usr/bin/c++ - skipped
-- Detecting CXX compile features
-- Detecting CXX compile features - done
-- Detecting CUDA compiler ABI info
-- Detecting CUDA compiler ABI info - done
-- Check for working CUDA compiler: /src/work/toolkit/cuda-12.6/bin/nvcc - skipped
-- Detecting CUDA compile features
-- Detecting CUDA compile features - done
-- Configuring done
-- Generating done
-- Build files have been written to: /src/work/final-build
[ 25%] Building CUDA object CMakeFiles/train.dir/main.cu.o
[ 25%] Building CUDA object CMakeFiles/infer.dir/main.cu.o
[ 37%] Linking CUDA executable infer
[ 37%] Built target infer
[ 50%] Building CUDA object CMakeFiles/cuda_tests.dir/main.cu.o
[ 62%] Linking CUDA executable train
[ 62%] Built target train
[ 75%] Building CUDA object CMakeFiles/infer_v0.dir/v0/main.cu.o
[ 87%] Linking CUDA executable infer_v0
[ 87%] Built target infer_v0
[100%] Linking CUDA executable cuda_tests
[100%] Built target cuda_tests
```


## Final CUDA rebuild

```text
Consolidate compiler generated dependencies of target train
Consolidate compiler generated dependencies of target infer
[ 12%] Building CUDA object CMakeFiles/train.dir/main.cu.o
[ 25%] Building CUDA object CMakeFiles/infer.dir/main.cu.o
[ 37%] Linking CUDA executable train
[ 50%] Linking CUDA executable infer
[ 50%] Built target infer
[ 50%] Built target train
Consolidate compiler generated dependencies of target cuda_tests
Consolidate compiler generated dependencies of target infer_v0
[ 75%] Building CUDA object CMakeFiles/cuda_tests.dir/main.cu.o
[ 87%] Built target infer_v0
[100%] Linking CUDA executable cuda_tests
[100%] Built target cuda_tests
```


## CPU tests

```text
test_archive_mapping_keeps_disk_original (test_finalization.FinalizationTests.test_archive_mapping_keeps_disk_original) ... ok
test_final_renderer_is_bound_to_metrics_and_never_overwrites (test_finalization.FinalizationTests.test_final_renderer_is_bound_to_metrics_and_never_overwrites) ... ok
test_final_text_and_validation (test_finalization.FinalizationTests.test_final_text_and_validation) ... ok
test_missing_backup_rejected (test_finalization.FinalizationTests.test_missing_backup_rejected) ... ok
test_preserve_is_write_once_and_protects_originals (test_finalization.FinalizationTests.test_preserve_is_write_once_and_protects_originals) ... ok
test_selection_uses_time_only_and_requires_identical_outputs (test_finalization.FinalizationTests.test_selection_uses_time_only_and_requires_identical_outputs) ... ok
test_timing_parser_rejects_invalid_values (test_finalization.FinalizationTests.test_timing_parser_rejects_invalid_values) ... ok
test_bad_offline_hash (test_tools.ToolTests.test_bad_offline_hash) ... ok
test_idx_conversion_real_format_synthetic_fixture (test_tools.ToolTests.test_idx_conversion_real_format_synthetic_fixture) ... ok
test_label_format (test_tools.ToolTests.test_label_format) ... ok
test_package_rules_and_missing_evidence (test_tools.ToolTests.test_package_rules_and_missing_evidence) ... ok
test_stdout_contract (test_tools.ToolTests.test_stdout_contract) ... ok
test_symlink_rejected (test_tools.ToolTests.test_symlink_rejected) ... ok

----------------------------------------------------------------------
Ran 13 tests in 6.785s

OK
train: 60000 samples -> /tmp/tmp9apnzrwd/out/train_images.f32
test: 10000 samples -> /tmp/tmp9apnzrwd/out/test_images.f32
```


## CTest attempt (exit 8: no CUDA driver)

```text
Internal ctest changing into directory: /src/work/final-build
Test project /src/work/final-build
    Start 1: cuda_numerics
1/1 Test #1: cuda_numerics ....................***Failed    0.00 sec
error: cudaGetDeviceCount(&count): CUDA driver version is insufficient for CUDA runtime version


0% tests passed, 1 tests failed out of 1

Total Test time (real) =   0.00 sec

The following tests FAILED:
	  1 - cuda_numerics (Failed)
Errors while running CTest
```


## Finalizer refusal without V0 artifacts

```text
Traceback (most recent call last):
  File "/workspace/GPUwork/scripts/finalize.py", line 162, in <module>
    main()
  File "/workspace/GPUwork/scripts/finalize.py", line 47, in main
    backup = preserve(root, root / 'baselines/v0')
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/workspace/GPUwork/scripts/preserve_v0.py", line 38, in preserve
    raise ValueError('required V0 files absent: ' + ', '.join(missing))
ValueError: required V0 files absent: model/model.bin, result.png, runs/full/metrics.json
```


## Final archive refusal without real final metrics

```text
Traceback (most recent call last):
  File "/workspace/GPUwork/scripts/pack.py", line 154, in <module>
    main()
  File "/workspace/GPUwork/scripts/pack.py", line 103, in main
    m, acceptance = check_evidence(ROOT)
                    ^^^^^^^^^^^^^^^^^^^^
  File "/workspace/GPUwork/scripts/pack.py", line 49, in check_evidence
    m = json.loads((root / 'runs/final/metrics.json').read_text())
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/pathlib.py", line 1027, in read_text
    with self.open(mode='r', encoding=encoding, errors=errors) as f:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/pathlib.py", line 1013, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '/workspace/GPUwork/runs/final/metrics.json'
```
