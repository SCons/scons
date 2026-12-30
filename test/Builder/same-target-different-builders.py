#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""
Verify that two different builders using the same Environment cannot
silently claim the same target.
"""

import TestSCons

test = TestSCons.TestSCons(match=TestSCons.match_re)

test.file_fixture(
    ['fixture', 'SConstruct-same-target-different-builders'], 'SConstruct'
)

expect = TestSCons.re_escape(
    "\nscons: *** Two different builders (B1 and B2) were specified "
    "for the same target: out.txt\n"
) + TestSCons.file_expr
test.run(arguments='CONFLICT=1 out.txt', status=2, stderr=expect)

# Two different builders with the same action are still allowed: the
# earlier builder is not silently dropping a different action.
test.run(arguments='out.txt')
test.must_exist('out.txt')

test.pass_test()
