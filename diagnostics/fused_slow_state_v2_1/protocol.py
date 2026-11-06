"""Shared fail-closed constants/validation. Writing this file is not execution approval."""
import hashlib
import json
import os
import pathlib
import re
import shlex

BASE = '94a604bd387207f9659aa915770a234b0def6510'
REQUEST = 'fused-slow-state-diagnostic/runtime-implementation'
ROOT = pathlib.Path(__file__).resolve().parent
SCHEDULES = {
    'pilot': ('AB,BA,BA,AB,BA,AB,AB,BA,AB,BA,AB,BA\n',
              '83870828e02291378bae1d5f204347cc21c9d741070ab8e0ff8de905b5608316'),
    'window1': ('BA,AB,AB,BA,BA,AB,BA,AB,BA,BA,AB,AB,BA,AB,AB,BA,AB,BA,BA,AB,BA,AB,BA,AB,AB,BA,AB,BA,AB,AB,BA,BA,AB,BA,AB,BA,BA,AB,BA,AB,BA,BA,AB,AB,AB,AB,BA,BA,AB,BA,BA,AB,BA,AB,AB,BA,BA,AB,AB,BA,BA,BA,AB,AB,AB,BA,BA,AB,BA,BA,AB,AB,BA,AB,BA,AB,AB,BA,BA,AB,AB,BA,BA,AB,BA,BA,AB,AB,AB,BA,AB,BA,BA,BA,AB,AB,AB,AB,BA,BA,AB\n',
                'c035c5df0e165b27c6a29b042171a8668f7158135e4b7ba8af9bfb2ee7ef9840'),
    'window2': ('BA,BA,AB,AB,BA,AB,AB,BA,BA,AB,BA,AB,AB,BA,BA,AB,BA,BA,AB,AB,AB,BA,AB,BA,BA,AB,AB,BA,AB,AB,BA,BA,BA,BA,AB,AB,AB,AB,BA,BA,BA,AB,AB,BA,BA,AB,AB,BA,AB,BA,BA,AB,AB,BA,BA,AB,BA,AB,BA,AB,AB,BA,BA,AB,AB,BA,AB,BA,BA,AB,AB,BA,AB,BA,BA,AB,AB,BA,AB,BA,BA,AB,AB,BA,BA,BA,AB,AB,BA,AB,BA,AB,BA,AB,AB,BA,BA,BA,AB,AB,BA\n',
                'bf38066c6ef6af71474ef30a4479d74ee85394bea2787b41af618d7ffc8fd149'),
}
PROFILE = {
    'CMAKE_GENERATOR': 'Unix Makefiles', 'CMAKE_BUILD_TYPE': 'Release',
    'CMAKE_CUDA_ARCHITECTURES': '90', 'CMAKE_CXX_FLAGS': '',
    'CMAKE_CXX_FLAGS_RELEASE': '-O3 -DNDEBUG',
    'CMAKE_CUDA_FLAGS': '-O3 --expt-relaxed-constexpr -lineinfo',
    'CMAKE_CUDA_FLAGS_RELEASE': '-DNDEBUG', 'CMAKE_EXE_LINKER_FLAGS': '',
    'CMAKE_EXE_LINKER_FLAGS_RELEASE': '', 'CMAKE_CXX_STANDARD': '17',
    'CMAKE_CUDA_STANDARD': '17', 'CMAKE_CXX_STANDARD_REQUIRED': 'ON',
    'CMAKE_CUDA_STANDARD_REQUIRED': 'ON', 'CMAKE_CXX_EXTENSIONS': 'OFF',
    'CMAKE_CUDA_EXTENSIONS': 'OFF', 'CMAKE_CUDA_RUNTIME_LIBRARY': 'Static',
    'CMAKE_CUDA_SEPARABLE_COMPILATION': 'OFF', 'CMAKE_CUDA_RESOLVE_DEVICE_SYMBOLS': 'OFF',
    'CMAKE_INTERPROCEDURAL_OPTIMIZATION': 'OFF', 'CMAKE_VERBOSE_MAKEFILE': 'ON',
    'CMAKE_EXPORT_COMPILE_COMMANDS': 'ON',
}
PROTECTED = {
    'main.cu': 'd548c7123c34a129ba35f2fc8c64c35dcbf9a315296f5c4f9a6700f9f6d2a540',
    'optimized_infer.cuh': 'fd6b30479b610cba204c4636802956f5658f9f2861d9f4df5a8df9f2be41c103',
    'inference_config.h': '158e95c22a9867ac26faf5c296da8852310007debd7c0d968b0b69be4ba340ff',
    'CMakeLists.txt': 'fb804471c032064155362e5f3661c492111bbf53f19b47a6d09d11d1490362d0',
    'scripts/evaluate.py': 'a83247ff0958b60057be8c2ebcf8d5a42d40d0f41b10099826084c8cbbb102b5',
    'v0/main.cu': 'ffd7b6dc74c7202fe13ae05a1791958040a45dbf4eea22a2c37558138d55f1ae',
}
SOURCE_FILES = ('infer_diagnostic.cu', 'diagnostic_forward.cuh', 'CMakeLists.txt',
                'protocol.py', 'run_diagnostic.py', 'capture_build_manifest.py',
                'manifest.schema.json', 'run.schema.json', 'ledger.schema.json',
                'runtime.schema.json', 'history.schema.json', 'failure.schema.json',
                'summary.schema.json', 'approval.schema.json', 'frozen/SHA256.json',
                'frozen/main.cu', 'frozen/optimized_infer.cuh',
                'frozen/inference_config.h', 'frozen/CMakeLists.txt')
RAW_MD5 = {
    'train-images-idx3-ubyte.gz': 'f68b3c2dcbeaaa9fbdd348bbdeb94873',
    'train-labels-idx1-ubyte.gz': 'd53e105ee54ea40749a09fcbcd1e9432',
    't10k-images-idx3-ubyte.gz': '9fb629c4189551a2d022fa330f9573f3',
    't10k-labels-idx1-ubyte.gz': 'ec29112dd5afa0611ce80d1b7f02629c',
}
ENV_ENUMS = {
    'CUDA_DEVICE_ORDER': {'FASTEST_FIRST', 'PCI_BUS_ID'},
    'CUDA_MODULE_LOADING': {'EAGER', 'LAZY'},
    'CUDA_LAUNCH_BLOCKING': {'0', '1'}, 'CUDA_FORCE_PTX_JIT': {'0', '1'},
    'CUDA_DISABLE_PTX_JIT': {'0', '1'}, 'CUDA_CACHE_DISABLE': {'0', '1'},
}
ENV_PATHS = ('CUDA_CACHE_PATH', 'CUDA_MPS_PIPE_DIRECTORY', 'CUDA_MPS_LOG_DIRECTORY')


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding='utf-8'),
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite JSON')))


def sha(path):
    h = hashlib.sha256()
    with pathlib.Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def descriptor(path):
    path = pathlib.Path(path).resolve(strict=True)
    need(path.is_file(), 'regular file required')
    return {'path': str(path), 'size': path.stat().st_size, 'sha256': sha(path)}


def check_descriptor(item):
    need(isinstance(item, dict), 'missing file descriptor')
    need(descriptor(item['path']) == item, 'file size/path/SHA256 changed')


def sources():
    frozen = read_json(ROOT / 'frozen/SHA256.json')
    need(frozen['base_commit'] == BASE, 'frozen base mismatch')
    for name, item in frozen['files'].items():
        path = ROOT / 'frozen' / name
        need(path.stat().st_size == item['size'] and sha(path) == PROTECTED[name] == item['sha256'],
             'frozen snapshot mismatch')
    need(set(frozen['files']) == set(list(PROTECTED)[:4]), 'frozen file set mismatch')
    for name, value in PROTECTED.items():
        path = ROOT.parent.parent / name
        if path.exists():
            need(sha(path) == value, 'protected root file differs from frozen base')
    return {name: {'size': (ROOT / name).stat().st_size, 'sha256': sha(ROOT / name)}
            for name in SOURCE_FILES}


def environment(env):
    result = {}
    for name in ('CUDA_VISIBLE_DEVICES', *ENV_ENUMS, *ENV_PATHS):
        value = env.get(name)
        state = 'unset' if value is None else ('set_empty' if value == '' else 'set')
        if value and name not in ENV_PATHS:
            valid = (len(value) <= 256 and re.fullmatch(r'[A-Za-z0-9,/_-]+', value)
                     if name == 'CUDA_VISIBLE_DEVICES' else value in ENV_ENUMS[name])
            need(valid, 'unsupported CUDA environment value (redacted)')
        result[name] = {'state': state, 'value': value if value and name not in ENV_PATHS else None}
    need(env.get('CUDA_LAUNCH_BLOCKING') != '1', 'CUDA_LAUNCH_BLOCKING=1 forbidden')
    return result


def build_evidence(build, toolchain):
    """Read generated evidence only; never invokes a tool/compiler."""
    build = pathlib.Path(build).resolve(strict=True)
    need(build.parent == ROOT and re.fullmatch(r'build-[A-Za-z0-9_-]+', build.name),
         'independent diagnostic build directory required')
    lines = (build / 'CMakeCache.txt').read_text(encoding='utf-8').splitlines()
    cache = {}
    for line in lines:
        if line and not line.startswith(('#', '//')) and '=' in line and ':' in line.split('=', 1)[0]:
            key, value = line.split('=', 1)
            cache[key.split(':', 1)[0]] = value
    for key, value in PROFILE.items():
        need(cache.get(key) == value, 'build profile mismatch: ' + key)
    need(pathlib.Path(cache['CMAKE_HOME_DIRECTORY']).resolve() == ROOT, 'wrong CMake source directory')
    need(toolchain.get('status') == 'approved_for_future_build', 'unresolved toolchain attestation')
    need(toolchain.get('official_host_support_reviewed') is True and toolchain.get('review_reference'),
         'official CUDA 12.6 host-compiler support review required')
    need(re.fullmatch(r'12\.6\.\d+(?:\.\d+)?', toolchain.get('cuda_version', '')), 'CUDA 12.6.x required')
    version = tuple(int(v) for v in toolchain.get('cmake_version', '').split('.'))
    need(version >= (3, 22, 1), 'CMake >=3.22.1 required')
    for key, compiler in (('CMAKE_CUDA_COMPILER', 'nvcc'), ('CMAKE_CXX_COMPILER', 'host'),
                          ('CMAKE_CUDA_HOST_COMPILER', 'host')):
        check_descriptor(toolchain[compiler])
        need(cache.get(key) == toolchain[compiler]['path'], 'compiler identity mismatch')
    need(toolchain.get('host_version') and toolchain.get('host_compiler_id'), 'missing host identity')
    cache_version = '.'.join(cache['CMAKE_CACHE_' + component + '_VERSION']
                             for component in ('MAJOR', 'MINOR', 'PATCH'))
    need(cache_version == toolchain['cmake_version'], 'CMake cache/version evidence mismatch')
    compiler_files = []
    for language, expected_id, expected_version in (
            ('CUDA', 'NVIDIA', toolchain['cuda_version']),
            ('CXX', toolchain['host_compiler_id'], toolchain['host_version'])):
        metadata = build / 'CMakeFiles' / cache_version / ('CMake' + language + 'Compiler.cmake')
        text = metadata.read_text(encoding='utf-8')
        for suffix, expected in (('ID', expected_id), ('VERSION', expected_version)):
            match = re.search(r'set\(CMAKE_' + language + '_COMPILER_' + suffix + r' "([^"]+)"\)', text)
            need(match is not None and match.group(1) == expected, 'generated compiler identity mismatch')
        compiler_files.append(metadata)
    for item in toolchain.get('preflight_evidence', []):
        check_descriptor(item)
    need(len(toolchain.get('preflight_evidence', [])) >= 3, 'version/architecture/host preflight evidence required')
    arch = (build / 'architecture-evidence.txt').read_text(encoding='utf-8').split()
    need('compute_90' in arch and 'sm_90' in arch, 'architecture evidence unavailable')
    commands = read_json(build / 'compile_commands.json')
    need(len(commands) == 2, 'exactly two diagnostic translation-unit commands required')
    normalized, macros = [], set()
    for entry in commands:
        need(pathlib.Path(entry['file']).resolve() == ROOT / 'infer_diagnostic.cu', 'unexpected source')
        tokens = entry.get('arguments') or shlex.split(entry['command'])
        need(tokens[0] == toolchain['nvcc']['path'], 'nvcc command mismatch')
        for token in ('-O3', '-DNDEBUG', '--expt-relaxed-constexpr', '-lineinfo', '-DAPP_INFER=1'):
            need(tokens.count(token) == 1, 'missing/duplicated compile option: ' + token)
        need(not any('fast_math' in token or '-rdc=true' in token or token.startswith((
            '--optimize', '-O0', '-O1', '-O2', '--std', '--device-debug', '-G',
            '--relocatable-device-code', '--gpu-architecture', '-arch=', '--define-macro'))
                     for token in tokens), 'unapproved/aliased compile option')
        need(sum(t.startswith('-std=') for t in tokens) == 1 and '-std=c++17' in tokens,
             'language standard source duplicated/mismatched')
        arch_tokens = [t for t in tokens if t.startswith(('--generate-code=', '-gencode='))]
        need(arch_tokens and any('sm_90' in t for t in arch_tokens) and
             all('arch=compute_90,' in t and not re.search(r'(compute|sm)_(?!90\b)\d+', t) for t in arch_tokens),
             'generated architecture differs from approved 90 profile')
        # Fail closed on alternative/extra spelling, response files or hidden host flags.
        # A future CMake spelling adaptation requires code review, never an in-run relaxation.
        plain = {'-forward-unknown-to-host-compiler', '-O3', '-DNDEBUG',
                 '--expt-relaxed-constexpr', '-lineinfo', '-DAPP_INFER=1',
                 '-DGPU_STAGE_EVENTS=0', '-DGPU_STAGE_EVENTS=1', '-std=c++17', '-MD'}
        valued = {'-MT', '-MF', '-o', '-x', '-c', '-ccbin', '--compiler-bindir'}
        host_count = 0
        cursor = 1
        while cursor < len(tokens):
            token = tokens[cursor]
            if token in plain or token in arch_tokens:
                cursor += 1
                continue
            if token.startswith(('-ccbin=', '--compiler-bindir=')):
                need(token.split('=', 1)[1] == toolchain['host']['path'], 'unexpected nvcc host compiler')
                host_count += 1
                cursor += 1
                continue
            need(token in valued and cursor + 1 < len(tokens), 'unapproved compile command argument')
            value = tokens[cursor + 1]
            if token in ('-ccbin', '--compiler-bindir'):
                need(value == toolchain['host']['path'], 'unexpected nvcc host compiler')
                host_count += 1
            elif token == '-x':
                need(value == 'cu', 'unexpected language')
            elif token == '-c':
                need(pathlib.Path(value).resolve() == ROOT / 'infer_diagnostic.cu', 'unexpected input')
            else:
                need('CMakeFiles/infer_' in value, 'unexpected object/dependency output')
            cursor += 2
        need(host_count == 1, 'nvcc host compiler must have one explicit source')
        macro = [t for t in tokens if t.startswith('-DGPU_STAGE_EVENTS=')]
        need(macro in (['-DGPU_STAGE_EVENTS=0'], ['-DGPU_STAGE_EVENTS=1']), 'invalid stage macro')
        macros.add(macro[0])
        normalized.append([t.replace('infer_host_timed', 'TARGET').replace('infer_stage_timed', 'TARGET')
                           .replace('-DGPU_STAGE_EVENTS=0', '-DGPU_STAGE_EVENTS=X')
                           .replace('-DGPU_STAGE_EVENTS=1', '-DGPU_STAGE_EVENTS=X') for t in tokens])
    need(len(macros) == 2 and normalized[0] == normalized[1], 'A/B compile profile differs')
    files = [build / 'CMakeCache.txt', build / 'compile_commands.json', build / 'architecture-evidence.txt', *compiler_files]
    links = []
    for target in ('infer_host_timed', 'infer_stage_timed'):
        link = build / 'CMakeFiles' / (target + '.dir') / 'link.txt'
        files.append(link)
        links.append(link.read_text(encoding='utf-8').replace('infer_host_timed', 'TARGET')
                     .replace('infer_stage_timed', 'TARGET'))
    need(links[0] == links[1], 'A/B link profile differs')
    return {'cache_profile': {key: cache[key] for key in PROFILE},
            'generated_files': [descriptor(path) for path in files]}
