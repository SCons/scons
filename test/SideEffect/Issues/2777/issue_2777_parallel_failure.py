#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""
Verify that a parallel build failure does not leave nodes waiting on a
shared SideEffect in the pending state and trigger a bogus "no cycle found"
error (issue #2777).
"""

import TestSCons

test = TestSCons.TestSCons()

test.file_fixture(['files', 'SConstruct'])
test.run(arguments='-j 2', status=2, stderr='scons: *** [n1] Error 1\n')
test.must_not_contain_any_line(
    test.stdout(),
    ['Found dependency cycle(s)', 'Internal Error'],
)

# With -k, nodes waiting on the side effect should still get built.
test.run(arguments='-j 2 -k', status=2, stderr='scons: *** [n1] Error 1\n')
test.must_contain_all_lines(
    test.stdout(),
    [
        'ok(["n2"], [])',
        'ok(["n3"], ["n2"])',
        'scons: done building targets (errors occurred during build).',
    ],
)
test.must_not_contain_any_line(
    test.stdout(),
    ['Found dependency cycle(s)', 'Internal Error'],
)

test.pass_test()
