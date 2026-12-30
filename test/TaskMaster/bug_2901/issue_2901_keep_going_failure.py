#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""
Verify that -k propagates a failed child through waiting parents without
reporting a bogus dependency cycle / "Internal Error: no cycle found"
(issue #2901).
"""

import TestSCons

test = TestSCons.TestSCons()
test.dir_fixture('fixture_dir')

for arguments in ('-k check', '-k -j 2 check'):
    test.run(arguments=arguments, status=2, stderr='scons: *** [F] Error 1\n')
    test.must_contain_all_lines(
        test.stdout(),
        ['scons: done building targets (errors occurred during build).'],
    )

# The simpler, non-recursive variant from the issue report.
test.run(
    arguments='-f SConstruct.simple -k check',
    status=2,
    stderr='scons: *** [F] Error 1\n',
)
test.must_contain_all_lines(
    test.stdout(),
    ['scons: done building targets (errors occurred during build).'],
)

test.pass_test()
