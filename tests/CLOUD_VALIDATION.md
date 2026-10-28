# Codex cloud validation — 2026-10-28

These are actual command outputs. Python/tooling checks and CUDA compilation passed. GPU numerical checks did NOT pass: no usable NVIDIA driver/device was available. No MNIST accuracy or inference timing was measured.


## environment.json

```text
{
  "python": "3.12.14",
  "system": "Linux-6.18.55-x86_64-with-glibc2.41",
  "nvcc": null,
  "nvidia_smi": null,
  "nvidia_device_files": []
}
```


## python-tests.log

```text
test_bad_offline_hash (test_tools.ToolTests.test_bad_offline_hash) ... ok
test_idx_conversion_real_format_synthetic_fixture (test_tools.ToolTests.test_idx_conversion_real_format_synthetic_fixture) ... ok
test_label_format (test_tools.ToolTests.test_label_format) ... ok
test_package_rules_and_missing_evidence (test_tools.ToolTests.test_package_rules_and_missing_evidence) ... ok
test_stdout_contract (test_tools.ToolTests.test_stdout_contract) ... ok
test_symlink_rejected (test_tools.ToolTests.test_symlink_rejected) ... ok

----------------------------------------------------------------------
Ran 6 tests in 4.152s

OK
train: 60000 samples -> /tmp/tmpsrz8kupe/out/train_images.f32
test: 10000 samples -> /tmp/tmpsrz8kupe/out/test_images.f32
```


## cuda-build.log

```text
nvcc: NVIDIA (R) Cuda compiler driver
Copyright (c) 2005-2024 NVIDIA Corporation
Built on Tue_Oct_29_23:50:19_PDT_2024
Cuda compilation tools, release 12.6, V12.6.85
Build cuda_12.6.r12.6/compiler.35059454_0
cmake version 3.22.1

CMake suite maintained and supported by Kitware (kitware.com/cmake).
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
-- Build files have been written to: /src/work/container-build
[ 33%] Building CUDA object CMakeFiles/infer.dir/main.cu.o
[ 33%] Building CUDA object CMakeFiles/train.dir/main.cu.o
[ 50%] Linking CUDA executable train
[ 66%] Linking CUDA executable infer
[ 66%] Built target train
[ 83%] Building CUDA object CMakeFiles/cuda_tests.dir/main.cu.o
[ 83%] Built target infer
[100%] Linking CUDA executable cuda_tests
[100%] Built target cuda_tests
	linux-vdso.so.1 (0x00007f8269fe7000)
	libstdc++.so.6 => /lib/x86_64-linux-gnu/libstdc++.so.6 (0x00007f8269cc1000)
	libm.so.6 => /lib/x86_64-linux-gnu/libm.so.6 (0x00007f8269bda000)
	libgcc_s.so.1 => /lib/x86_64-linux-gnu/libgcc_s.so.1 (0x00007f8269bba000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007f8269991000)
	/lib64/ld-linux-x86-64.so.2 (0x00007f8269fe9000)
	linux-vdso.so.1 (0x00007f7761f1a000)
	libstdc++.so.6 => /lib/x86_64-linux-gnu/libstdc++.so.6 (0x00007f7761bf4000)
	libm.so.6 => /lib/x86_64-linux-gnu/libm.so.6 (0x00007f7761b0d000)
	libgcc_s.so.1 => /lib/x86_64-linux-gnu/libgcc_s.so.1 (0x00007f7761aed000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007f77618c4000)
	/lib64/ld-linux-x86-64.so.2 (0x00007f7761f1c000)
Internal ctest changing into directory: /src/work/container-build
Test project /src/work/container-build
    Start 1: cuda_numerics
1/1 Test #1: cuda_numerics ....................***Failed    0.00 sec
error: cudaGetDeviceCount(&count): CUDA driver version is insufficient for CUDA runtime version


0% tests passed, 1 tests failed out of 1

Total Test time (real) =   0.00 sec

The following tests FAILED:
	  1 - cuda_numerics (Failed)
Errors while running CTest
error: cudaGetDeviceCount(&count): CUDA driver version is insufficient for CUDA runtime version
```


## cuda-tests.exit-code

```text
8
```


## infer.exit-code

```text
1
```


## final-package-rejection.log

```text
Traceback (most recent call last):
  File "/workspace/GPUwork/scripts/pack.py", line 90, in <module>
    main()
  File "/workspace/GPUwork/scripts/pack.py", line 64, in main
    check_evidence(ROOT)
  File "/workspace/GPUwork/scripts/pack.py", line 44, in check_evidence
    m = json.loads((root / "runs/full/metrics.json").read_text(encoding="utf-8"))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/pathlib.py", line 1027, in read_text
    with self.open(mode='r', encoding=encoding, errors=errors) as f:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/pathlib.py", line 1013, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '/workspace/GPUwork/runs/full/metrics.json'
```


## infer stdout

0 bytes. infer exited with code 1 during CUDA initialization, before model loading or forward computation.
