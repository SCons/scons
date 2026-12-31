#!/usr/bin/env python
#
# MIT License
#
# Copyright The SCons Foundation

import TestSCons


test = TestSCons.TestSCons()
ninja = TestSCons.NINJA_BINARY
if not ninja:
    test.skip_test('Could not find the Ninja executable.\n')

test.file_fixture('fixture/SConstruct-ignore', 'SConstruct')
test.write('seed.txt', 'generated before\n')
test.write('normal.txt', 'normal before\n')
test.write('shared.txt', 'shared source\n')
test.run(arguments='--disable-execute-ninja')

test.run(program=ninja, arguments=['-t', 'query', 'result.txt'])
test.must_contain_all_lines(test.stdout(), ['    || generated.txt'])
test.must_not_contain('build.ninja', b'omitted.txt')

test.run(program=ninja, arguments='result.txt')
test.must_match('result.txt', 'normal before\ngenerated before\n')

# Ninja must rebuild the ignored input, but this alone must not rebuild its user.
test.sleep()
test.write('seed.txt', 'generated after\n')
test.run(program=ninja, arguments='result.txt')
test.must_match('generated.txt', 'generated after\n')
test.must_match('result.txt', 'normal before\ngenerated before\n')

# Rebuilding for a regular source must still pass the ignored source to $SOURCES.
test.sleep()
test.write('normal.txt', 'normal after\n')
test.run(program=ninja, arguments='result.txt')
test.must_match('result.txt', 'normal after\ngenerated after\n')

# The same Ninja edge has two outputs. One still depends on the explicit source.
test.run(program=ninja, arguments=['-t', 'query', 'first.txt'])
test.must_contain_all_lines(test.stdout(), ['    shared.txt'])

test.pass_test()
