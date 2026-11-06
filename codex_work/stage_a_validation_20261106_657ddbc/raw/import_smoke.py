import importlib
import importlib.util
import pathlib
import sys
source = pathlib.Path('/workspace/GPUwork-stage-a-657ddbc-20261106/diagnostics/fused_slow_state_v2_1')
sys.path.insert(0, str(source))
for name in ('protocol', 'run_diagnostic', 'capture_build_manifest'):
    importlib.import_module(name)
    print('IMPORT PASS ' + name)
spec = importlib.util.spec_from_file_location('stage_a_test_driver_import', source / 'tests/test_driver.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
print('IMPORT PASS tests/test_driver.py (no unittest main executed by this import)')
