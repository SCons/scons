#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""Test that changing a Dir used in a command line triggers a rebuild.

https://github.com/SCons/scons/issues/4984
"""

import TestSCons

test = TestSCons.TestSCons()

test.file_fixture(['issue4984', 'SConstruct'])
test.file_fixture(['issue4984', 'write_arg.py'])
for inc in ('inc1', 'inc2'):
    test.subdir([inc, 'include'])

test.run(arguments='INC=inc1')
test.must_match('out.txt', 'inc1/include\n')

# Changing only a parent path component (the basename "include" stays the
# same) must still be reflected in the command signature and cause a rebuild.
test.run(arguments='INC=inc2')
test.must_match('out.txt', 'inc2/include\n')

test.pass_test()
