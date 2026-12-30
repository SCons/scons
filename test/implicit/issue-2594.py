#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""
Verify that implicit dependencies of the action command are tracked for
a target with no sources. The "action" used to build the target is
a Python script, so we expand IMPLICIT_COMMAND_DEPENDENCIES to make
sure it's picked up as a dependency (else it would track only python),
then change the script after first build.  (Issue #2594).
"""

import TestSCons

_python_ = TestSCons._python_

test = TestSCons.TestSCons()

test.file_fixture('fixture/issue-2594-SConstruct', 'SConstruct')
test.file_fixture('fixture/issue-2594-tool', 'tool.py')

# Build once and verify the command script is recorded as an implicit
# dependency.  Heavyweight scanning (IMPLICIT_COMMAND_DEPENDENCIES=2) is
# used so that tool.py, the second command entry, is scanned as well.
test.run(arguments=f'PYTHON={_python_} --tree=all out')
test.must_match('out', 'built\n')
test.must_contain_all_lines(test.stdout(), ['+-tool.py'])

# Changing the command script must rebuild the target even though it has
# no sources.  Before the fix, action dependency scanning was skipped
# entirely when there were no sources, so "out" stayed up to date.
test.file_fixture('fixture/issue-2594-tool-rebuilt', 'tool.py')
test.run(arguments=f'PYTHON={_python_} out')
test.must_match('out', 'rebuilt\n')

test.pass_test()
