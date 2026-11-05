"""Runs installed PowerShell editions against local fixtures, never real SSH."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1]
SHELLS = [p for p in (shutil.which('powershell'), shutil.which('pwsh')) if p]


@unittest.skipUnless(SHELLS, 'No PowerShell installed; run on Windows PowerShell 5.1 and PowerShell 7')
class WrapperTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='gpu sync fixture ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
        self.repo = self.root / 'repo with spaces'
        self.repo.mkdir()
        for args in [('init',), ('config', 'user.name', 'Fixture'),
                     ('config', 'user.email', 'fixture@example.invalid')]:
            subprocess.run(['git', '-C', str(self.repo), *args], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=self.env)
        (self.repo / 'README.md').write_bytes(b'fixture\n')
        for args in [('add', '.'), ('commit', '-m', 'fixture')]:
            subprocess.run(['git', '-C', str(self.repo), *args], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=self.env)

    def invoke(self, shell, *extra):
        return subprocess.run([shell, '-NoLogo', '-NoProfile', '-NonInteractive', '-File',
                               str(TOOL / 'gpu-sync.ps1'), '-Action', 'Status',
                               '-PythonExe', sys.executable, '-RepoDir', str(self.repo),
                               '-WorkspaceDir', str(self.root / '工作区 with spaces'), *extra],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, env=self.env)

    def test_wrapper_argument_boundaries_unicode_and_status(self):
        before = dict(os.environ)
        for shell in SHELLS:
            with self.subTest(shell=shell):
                result = self.invoke(shell, '-SshConfig', 'nonexistent config with spaces',
                                     '-GpuIdentityFile', 'nonexistent identity with spaces')
                self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
                record = json.loads(result.stdout.decode('utf-8-sig'))
                self.assertTrue(record['repository_present'])
                self.assertFalse(record['remote_checked'])
        self.assertEqual(before, dict(os.environ))
        self.assertFalse((self.root / '工作区 with spaces').exists())

    def test_wrapper_propagates_engine_failure(self):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                result = self.invoke(shell, '-SshTarget', '-invalid-option')
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn(b'"state": "complete"', result.stdout)

    def test_wrapper_parser_has_no_syntax_errors(self):
        # Parse without running either the wrapper or the archived legacy script.
        for shell in SHELLS:
            command = ("$tokens=$null; $errors=$null; "
                       "[System.Management.Automation.Language.Parser]::ParseFile($args[0],"
                       "[ref]$tokens,[ref]$errors) | Out-Null; if ($errors.Count) {exit 1}")
            # Use -Command with the path embedded only via a scoped environment
            # variable; no user text is interpolated into PowerShell code.
            command = command.replace('$args[0]', '$env:GPU_SYNC_PARSE_FILE')
            env = dict(os.environ, GPU_SYNC_PARSE_FILE=str(TOOL / 'gpu-sync.ps1'))
            result = subprocess.run([shell, '-NoLogo', '-NoProfile', '-NonInteractive', '-Command', command],
                                    env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))


if __name__ == '__main__':
    unittest.main()
