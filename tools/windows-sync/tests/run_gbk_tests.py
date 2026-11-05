"""Run the real suite with GBK defaults for implicit Python text file I/O.

This is a deterministic encoding regression check, not a Windows/OpenSSH test.
Explicit UTF-8 remains UTF-8. Child processes keep their native environment;
fake_transport already specifies UTF-8 for its own text files.
"""
import builtins
import io
from pathlib import Path
import sys
import unittest
from unittest import mock


def gbk_open(original):
    def open_file(file, mode='r', buffering=-1, encoding=None, errors=None,
                  newline=None, closefd=True, opener=None):
        if 'b' not in mode and encoding in (None, 'locale'):
            encoding = 'gbk'
        return original(file, mode, buffering, encoding, errors, newline, closefd, opener)
    return open_file


def main():
    tests_dir = Path(__file__).resolve().parent
    sys.path.insert(0, str(tests_dir))
    native_text_encoding = io.text_encoding

    def text_encoding(encoding, stacklevel=2):
        if encoding in (None, 'locale'):
            return 'gbk'
        return native_text_encoding(encoding, stacklevel)

    print('GBK default text-file I/O emulation; this is not a Windows runtime test.', flush=True)
    with mock.patch('io.text_encoding', text_encoding), \
            mock.patch('io.open', gbk_open(io.open)), \
            mock.patch('builtins.open', gbk_open(builtins.open)):
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromNames(sys.argv[1:]) if sys.argv[1:] else loader.discover(
            str(tests_dir), pattern='test_*.py')
        result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(main())
