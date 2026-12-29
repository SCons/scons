#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""
Verify that a target which depends on a SideEffect file is not reported as a
bogus dependency cycle when the action producing that file fails (issue #5003).
"""

import TestSCons

test = TestSCons.TestSCons()

test.file_fixture('fixture/SConstruct-failed-prerequisite', 'SConstruct')

for arguments in ('-j 2', '-j 2 -k', '-k'):
    test.run(arguments=arguments, status=2, stderr='scons: *** [n1] Error 1\n')
    test.must_not_contain_any_line(
        test.stdout(),
        ['Found dependency cycle(s)', 'Internal Error', 'ok('],
    )
    test.must_not_exist('n3', 'n4')

test.pass_test()
