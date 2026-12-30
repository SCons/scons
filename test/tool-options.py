#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""
Verify tool module 'options' handling (issue #2361).

A tool module may define an options(opts) function to register command line
variables.  If a tool module defines 'options' as a non-callable attribute,
SCons should raise a clear UserError instead of failing with a TypeError.
"""

import TestSCons

test = TestSCons.TestSCons()

test.subdir('tools')

test.file_fixture(["fixture", "goodopt.py"], ["tools", "goodopt.py"])
test.file_fixture(["fixture", "badopt.py"], ["tools", "badopt.py"])
test.file_fixture(["fixture", "SConstruct-tool-goodopt"], "SConstruct")
test.file_fixture(["fixture", "SConstruct-tool-badopt"], "SConstruct2")

# A callable options() is invoked and its variables are applied to the env.
test.run(arguments='.', stdout=test.wrap_stdout(read_str="""\
GOODOPT_RESULT=default
""", build_str="scons: `.' is up to date.\n"))

# A non-callable options attribute is reported as a UserError.
test.run(arguments='-f SConstruct2 .', status=2, stderr=None)
for expected in (
    "badopt",
    "non-callable 'options'",
    "reserved for a tool hook",
    "Rename the attribute or make it callable",
):
    test.must_contain_all(test.stderr(), expected)

test.pass_test()
