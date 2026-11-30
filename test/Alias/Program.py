# SPDX-FileCopyrightText: Copyright The SCons Foundation (https://scons.org)
# SPDX-License-Identifier: MIT

"""A same-named alias can group Program targets in different variant dirs."""

import TestSCons

test = TestSCons.TestSCons()
test.file_fixture('fixture/SConstruct-program-alias', 'SConstruct')
test.file_fixture('fixture/SConscript-program-alias', ['src', 'SConscript'])
test.file_fixture('fixture/program-alias.input', ['src', 'hello.input'])

test.run(arguments='debug/hello')
test.must_match(['debug', 'hello'], 'debug')
test.must_not_exist(['release', 'hello'])

test.run(arguments='hello')
test.must_match(['release', 'hello'], 'release')
test.must_match(['debug', 'hello'], 'debug')

test.run(arguments='mapped/direct mapped/emitted')
test.must_match(['mapped', 'direct'], 'direct')
test.must_match(['mapped', 'emitted'], 'emitted')

test.pass_test()
