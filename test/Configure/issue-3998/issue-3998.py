#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""
Verify that a custom Configure check can use TryCompile with a source
extension which is translated by a source builder, as with yacc files
(issue #3998)
"""

import TestSCons

_python_ = TestSCons._python_

test = TestSCons.TestSCons()

test.file_fixture('fixture/SConstruct', 'SConstruct')
test.file_fixture('fixture/fake_yacc.py')

test.run(arguments=f'PYTHON={_python_}')
test.must_contain_all_lines(test.stdout(), ['Checking for yacc... yes'])

# The action signature used for the temporary file name includes the
# yacc action as well as the C compile action, and must remain stable.
test.run(arguments=f'PYTHON={_python_}')
test.must_contain_all_lines(test.stdout(), ['Checking for yacc... (cached) yes'])

test.pass_test()
