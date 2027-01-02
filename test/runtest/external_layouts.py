#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""
Test which external directory layouts runtest.py searches in -e mode.

Both "test" and "tests" path components (at the start of the path or
nested inside another path) should be searched for unit and end-to-end
tests in external mode, along with "-e -a" and "-e ." from a tool root.
"""

import os
from pathlib import Path

import TestRuntest

test = TestRuntest.TestRuntest()
test.subdir(
    'test',
    'tests',
    os.path.join('pkg', 'tests', 'nested'),
    os.path.join('pkg2', 'test'),
)
pythonstring = TestRuntest.pythonstring
pythonflags = TestRuntest.pythonflags

top_test_e2e = os.path.join('test', 'top_e2e.py')
top_test_unit = os.path.join('test', 'top_unitTests.py')
top_tests_e2e = os.path.join('tests', 't_e2e.py')
top_tests_unit = os.path.join('tests', 't_unitTests.py')
nested_tests_e2e = os.path.join('pkg', 'tests', 'nested', 'n_e2e.py')
nested_tests_unit = os.path.join('pkg', 'tests', 'nested', 'n_unitTests.py')
nested_test_e2e = os.path.join('pkg2', 'test', 'p_e2e.py')
nested_test_unit = os.path.join('pkg2', 'test', 'p_unitTests.py')

all_files = [
    top_test_e2e,
    top_test_unit,
    top_tests_e2e,
    top_tests_unit,
    nested_tests_e2e,
    nested_tests_unit,
    nested_test_e2e,
    nested_test_unit,
]
for fname in all_files:
    test.write_passing_test(fname)

# Root-level Python file must never be picked up by directory searches.
test.write_passing_test('setup.py')


def expect_list(paths):
    return ''.join(f'{p}\n' for p in sorted(Path(p) for p in paths))


expect_stderr_noarg = """\
usage: runtest.py [OPTIONS] [TEST ...]

error: no tests matching the specification were found.
       See "Test selection options" in the help for details on
       how to specify and/or exclude tests.
"""

# Leading "test" component behaves the same as a nested "test" component.
test.run(
    arguments='-k -l -e test',
    stdout=expect_list([top_test_e2e, top_test_unit]),
    stderr=None,
)
test.run(
    arguments='-k -l -e --unit-only test',
    stdout=expect_list([top_test_unit]),
    stderr=None,
)
test.run(
    arguments='-k -l -e --e2e-only test',
    stdout=expect_list([top_test_e2e]),
    stderr=None,
)

# Leading "tests" component is also recognized in external mode.
test.run(
    arguments='-k -l -e tests',
    stdout=expect_list([top_tests_e2e, top_tests_unit]),
    stderr=None,
)
test.run(
    arguments='-k -l -e --unit-only tests',
    stdout=expect_list([top_tests_unit]),
    stderr=None,
)
test.run(
    arguments='-k -l -e --e2e-only tests',
    stdout=expect_list([top_tests_e2e]),
    stderr=None,
)
test.run(
    arguments='--no-progress -e tests',
    stdout=(
        f'{pythonstring}{pythonflags} {Path(top_tests_e2e)}\n'
        'PASSING TEST STDOUT\n'
        'PASSING TEST STDERR\n\n'
        f'{pythonstring}{pythonflags} {Path(top_tests_unit)}\n'
        'PASSING TEST STDOUT\n'
        'PASSING TEST STDERR\n\n'
        'Summary: 2 selected, 0 failed, 0 no result\n'
    ),
    stderr=None,
)

# Without -e, a top-level tests/ directory is not treated as a test tree.
test.run(
    arguments='-l tests',
    status=1,
    stdout=None,
    stderr=expect_stderr_noarg,
)

# Nested "test" and "tests" components.
test.run(
    arguments='-k -l -e pkg/tests/nested',
    stdout=expect_list([nested_tests_e2e, nested_tests_unit]),
    stderr=None,
)
test.run(
    arguments='-k -l -e pkg2/test',
    stdout=expect_list([nested_test_e2e, nested_test_unit]),
    stderr=None,
)

# Multiple directories in one invocation.
top_all = [top_test_e2e, top_test_unit, top_tests_e2e, top_tests_unit]
test.run(
    arguments='-k -l -e test tests',
    stdout=expect_list(top_all),
    stderr=None,
)

# "-e -a" and "-e ." search top-level test/ and tests/, not the root's .py files
# or nested package directories.
test.run(arguments='-k -l -e -a', stdout=expect_list(top_all), stderr=None)
test.run(arguments='-k -l -e .', stdout=expect_list(top_all), stderr=None)

# Unit tests found via leading "test" or "tests" directories are registered
# as unit tests (and thus receive --runner), not just matched by filename.
runner_probe_template = """\
import sys
msg = 'runner' if any(a.startswith('--runner') for a in sys.argv[1:]) else 'norunner'
sys.stdout.write(msg + ' stdout\\n')
sys.stderr.write(msg + ' stderr\\n')
sys.exit(0)
"""
for fname in [top_test_e2e, top_test_unit, top_tests_e2e, top_tests_unit]:
    test.write(fname, runner_probe_template)


def expect_runner_run(pairs):
    out = ''
    for p, has_runner in sorted(pairs, key=lambda item: str(Path(item[0]))):
        msg = 'runner' if has_runner else 'norunner'
        runner_opt = ' --runner DummyRunner' if has_runner else ''
        out += (
            f'{pythonstring}{pythonflags} {Path(p)}{runner_opt}\n'
            f'{msg} stdout\n'
            f'{msg} stderr\n\n'
        )
    out += f'Summary: {len(pairs)} selected, 0 failed, 0 no result\n'
    return out


test.run(
    arguments='--no-progress -e --runner DummyRunner test',
    status=0,
    stdout=expect_runner_run([(top_test_unit, True), (top_test_e2e, False)]),
    stderr=None,
)
test.run(
    arguments='--no-progress -e --runner DummyRunner tests',
    status=0,
    stdout=expect_runner_run([(top_tests_unit, True), (top_tests_e2e, False)]),
    stderr=None,
)

test.pass_test()
