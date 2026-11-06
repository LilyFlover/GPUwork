"""CPU-only real GitHub Prepare probe. Never invokes SSH, SCP, CUDA or H20.

Usage: python prepare_probe.py ENGINE_DIR CLEAN_DIAGNOSTIC_REPO NEW_WORKSPACE OUTPUT_DIR
Prepare fetches GitHub remote refs but must not change the source checkout.
"""
import json
import platform
from pathlib import Path
import subprocess
import sys
import zipfile

COMMIT = '657ddbceb54780c87ac49da7dedf53e5045807fc'
BRANCH = 'codex/fused-diagnostic-runtime-20261106'


def main():
    engine, repo, workspace, output = map(Path, sys.argv[1:])
    sys.path.insert(0, str(engine))
    import remote

    def git(*args):
        return subprocess.check_output(['git', '-C', str(repo), *args]).decode('utf-8').strip()

    def snapshot():
        return {'commit': git('rev-parse', 'HEAD'), 'branch': git('branch', '--show-current'),
                'tree': git('rev-parse', 'HEAD^{tree}'),
                'status': git('status', '--porcelain', '--untracked-files=all')}

    before = snapshot()
    assert before['branch'] == BRANCH and before['status'] == ''
    runs, zip_hashes = [], []
    for index in (1, 2):
        command = [sys.executable, '-B', str(engine / 'sync.py'), 'Prepare',
                   '--repo', str(repo), '--workspace', str(workspace),
                   '--expected-branch', BRANCH, '--source-commit', COMMIT,
                   '--source-profile', remote.DIAGNOSTIC_PROFILE,
                   '--ssh-exe', 'UNAVAILABLE_SSH_MUST_NOT_RUN',
                   '--scp-exe', 'UNAVAILABLE_SCP_MUST_NOT_RUN']
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        (output / f'prepare-{index}.stdout.json').write_bytes(result.stdout)
        (output / f'prepare-{index}.stderr.txt').write_bytes(result.stderr)
        assert result.returncode == 0, ('Prepare failed', result.returncode)
        status = json.loads(result.stdout.decode('utf-8'))
        assert status['state'] == 'complete'
        op = workspace / 'outgoing' / status['operation_id']
        manifest = json.loads((op / 'manifest.json').read_text(encoding='utf-8'))
        assert manifest['commit'] == COMMIT and manifest['branch'] == BRANCH
        assert manifest['source_profile'] == remote.DIAGNOSTIC_PROFILE
        assert manifest['source_selection']['mode'] == 'pinned_commit'
        assert manifest['source_selection']['checkout_commit'] == before['commit']
        found = remote.check_zip(op / 'source.zip', manifest)
        assert {p for p in found if p.startswith('diagnostics/')} == remote.DIAGNOSTIC_FILES
        assert remote.DIAGNOSTIC_INVENTORY in found
        assert all(not p.startswith(('tools/', 'model/', 'runs/', 'build/')) for p in found)
        with zipfile.ZipFile(op / 'source.zip') as z:
            for name in found:
                blob = subprocess.check_output(['git', '-C', str(repo), 'show', COMMIT + ':' + name])
                assert z.read(name) == blob, name
        assert snapshot() == before, 'Prepare changed the checkout'
        # Persist proof only; the actual source ZIP stays in its exclusive op.
        (output / f'prepare-{index}.manifest.json').write_bytes((op / 'manifest.json').read_bytes())
        zip_hashes.append(remote.file_info(op / 'source.zip')['sha256'])
        runs.append({'operation_id': status['operation_id'], 'exit_code': result.returncode,
                     'file_count': len(found), 'diagnostic_file_count': len(remote.DIAGNOSTIC_FILES),
                     'zip': remote.file_info(op / 'source.zip'),
                     'manifest': remote.file_info(op / 'manifest.json'),
                     'all_payloads_equal_pinned_git_blobs': True})
    assert len(set(zip_hashes)) == 1, 'Repeated Prepare changed ZIP bytes on the same toolchain'
    record = {'kind': 'real_git_prepare_cpu_only', 'python': platform.python_version(),
              'os': platform.platform(), 'source_commit': COMMIT, 'source_branch': BRANCH,
              'checkout_before': before, 'checkout_after': snapshot(), 'runs': runs,
              'repeated_zip_bytes_identical': True,
              'not_executed': ['Windows', 'PowerShell', 'real SSH/SCP', 'H20', 'CUDA build', 'Pilot']}
    (output / 'prepare-verification.json').write_text(
        json.dumps(record, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(record, ensure_ascii=True, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
