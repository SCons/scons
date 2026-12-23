# MIT License
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

# TODO: issue #4376: since Python 3.12, CPython's posixpath.py does a test
#   import of 'posix', expecting it to fail on win32. However, if
#   SCons/Platform is in sys.path, it will find our posix module instead.
#   This happens in this unittest, since it's the script path. Remove
#   it before the stdlib imports. Better way to handle this problem?

import sys

if 'Platform' in sys.path[0]:
    platpath = sys.path.pop(0)
# pylint: disable=wrong-import-position
import collections
import os
import unittest
from unittest.mock import patch

from SCons.Platform import cygwin
# pylint: enable=wrong-import-position


class CygwinPlatformTestCase(unittest.TestCase):
    def _generate(self):
        env = collections.UserDict()
        cygwin.generate(env)
        return env

    def test_original_tmp_sets_native_temp(self) -> None:
        """MSYS2 exports ORIGINAL_TMP/TEMP with the native Windows path."""
        with patch.dict(
            os.environ,
            {'ORIGINAL_TMP': 'C:/msys64/tmp', 'ORIGINAL_TEMP': 'C:/msys64/tmp'},
            clear=False,
        ):
            env = self._generate()
        self.assertEqual(env['ENV']['TMP'], 'C:/msys64/tmp')
        self.assertEqual(env['ENV']['TEMP'], 'C:/msys64/tmp')

    def test_original_tmp_falls_back_to_temp(self) -> None:
        """Only ORIGINAL_TMP is set: TEMP falls back to it."""
        env_vars = {
            k: v
            for k, v in os.environ.items()
            if k not in ('ORIGINAL_TMP', 'ORIGINAL_TEMP')
        }
        env_vars['ORIGINAL_TMP'] = 'C:/msys64/tmp'
        with patch.dict(os.environ, env_vars, clear=True):
            env = self._generate()
        self.assertEqual(env['ENV']['TMP'], 'C:/msys64/tmp')
        self.assertEqual(env['ENV']['TEMP'], 'C:/msys64/tmp')

    def test_original_temp_falls_back_to_tmp(self) -> None:
        """Only ORIGINAL_TEMP is set: TMP falls back to it."""
        env_vars = {
            k: v
            for k, v in os.environ.items()
            if k not in ('ORIGINAL_TMP', 'ORIGINAL_TEMP')
        }
        env_vars['ORIGINAL_TEMP'] = 'C:/msys64/tmp'
        with patch.dict(os.environ, env_vars, clear=True):
            env = self._generate()
        self.assertEqual(env['ENV']['TMP'], 'C:/msys64/tmp')
        self.assertEqual(env['ENV']['TEMP'], 'C:/msys64/tmp')

    def test_no_original_tmp_leaves_env_unchanged(self) -> None:
        """Real Cygwin (no ORIGINAL_* vars) does not inject TEMP/TMP."""
        env_vars = {
            k: v
            for k, v in os.environ.items()
            if k not in ('ORIGINAL_TMP', 'ORIGINAL_TEMP')
        }
        with patch.dict(os.environ, env_vars, clear=True):
            env = self._generate()
        self.assertNotIn('TMP', env['ENV'])
        self.assertNotIn('TEMP', env['ENV'])


if __name__ == "__main__":
    unittest.main()
