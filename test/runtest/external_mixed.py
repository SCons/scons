#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""
Test discovery of mixed unit (*Tests.py) and end-to-end (*.py) tests
in external mode (-e/--external).

An external tool's test tree can hold both flavors side by side, so
runtest.py should find both and support --unit-only and --e2e-only.
"""

import os
from pathlib import Path

import TestRuntest

test = TestRuntest.TestRuntest()
test.subdir(
    os.path.join('ext', 'test', 'subdir', 'sub'),
    os.path.join('ext', 'test', 'subdir', 'fixture'),
    'pkg',
)
pythonstring = TestRuntest.pythonstring
pythonflags = TestRuntest.pythonflags

e2e_files = [
    os.path.join('ext', 'test', 'subdir', 'test_one.py'),
    os.path.join('ext', 'test', 'subdir', 'two.py'),
    os.path.join('ext', 'test', 'subdir', 'sub', 'test_three.py'),
]
unit_files = [
    os.path.join('ext', 'test', 'subdir', 'unit_oneTests.py'),
    os.path.join('ext', 'test', 'subdir', 'sub', 'unit_twoTests.py'),
]
skipped_files = [
    os.path.join('ext', 'test', 'subdir', 'excluded.py'),
    os.path.join('ext', 'test', 'subdir', 'fixture', 'helper.py'),
    os.path.join('ext', 'test', 'subdir', 'fixture', 'ignoredTests.py'),
]

for fname in e2e_files + unit_files + skipped_files:
    test.write_passing_test(fname)

test.write(
    os.path.join('ext', 'test', 'subdir', '.exclude_tests'),
    '# excluded from discovery\nexcluded.py\n',
)
test.write(
    os.path.join('ext', 'test', 'subdir', 'fixture', 'sconstest.skip'),
    '',
)
test.write(os.path.join('ext', 'test', 'subdir', 'README.txt'), 'not a test\n')

# A directory without a test/tests component: explicit files are fine,
# but directory search must not pick up arbitrary .py sources.
pkg_impl = os.path.join('pkg', 'tool_impl.py')
pkg_e2e = os.path.join('pkg', 'e2e_check.py')
pkg_unit = os.path.join('pkg', 'helper_unitTests.py')
test.write_passing_test(pkg_impl)
test.write_passing_test(pkg_e2e)
test.write_passing_test(pkg_unit)


def expect_list(paths):
    return ''.join(f'{p}\n' for p in sorted(Path(p) for p in paths))


def expect_run(paths):
    out = ''
    for p in sorted(Path(p) for p in paths):
        out += (
            f'{pythonstring}{pythonflags} {p}\n'
            'PASSING TEST STDOUT\n'
            'PASSING TEST STDERR\n\n'
        )
    out += f'Summary: {len(paths)} selected, 0 failed, 0 no result\n'
    return out


expect_stderr_noarg = """\
usage: runtest.py [OPTIONS] [TEST ...]

error: no tests matching the specification were found.
       See "Test selection options" in the help for details on
       how to specify and/or exclude tests.
"""

# All tests run together without --external finding nothing.
test.run(
    arguments='--no-progress ext/test/subdir',
    status=1,
    stdout=None,
    stderr=expect_stderr_noarg,
)

# Directory search finds both flavors, honoring .exclude_tests and sconstest.skip.
test.run(
    arguments='-k --external ext/test/subdir',
    status=0,
    stdout=expect_run(e2e_files + unit_files),
    stderr=None,
)

test.run(
    arguments='-k -l -e ext/test/subdir',
    status=0,
    stdout=expect_list(e2e_files + unit_files),
    stderr=None,
)

test.run(
    arguments='-k -l -e --unit-only ext/test/subdir',
    status=0,
    stdout=expect_list(unit_files),
    stderr=None,
)

test.run(
    arguments='-k -l -e --e2e-only ext/test/subdir',
    status=0,
    stdout=expect_list(e2e_files),
    stderr=None,
)

test.run(
    arguments='--no-progress -e --unit-only ext/test/subdir',
    status=0,
    stdout=expect_run(unit_files),
    stderr=None,
)

test.run(
    arguments='--no-progress -e --e2e-only ext/test/subdir',
    status=0,
    stdout=expect_run(e2e_files),
    stderr=None,
)

# Explicit file arguments work outside test/tests directories.
test.run(
    arguments=f'-k -l -e {pkg_e2e} {pkg_unit}',
    status=0,
    stdout=expect_list([pkg_e2e, pkg_unit]),
    stderr=None,
)

# Directory arguments without a test/tests component are not searched,
# so source files like tool_impl.py are not mistaken for tests.
test.run(
    arguments='-l -e pkg',
    status=1,
    stdout=None,
    stderr=expect_stderr_noarg,
)

# Only paths classified as unit tests are passed --runner.
runner_probe_template = """\
import sys
msg = 'runner' if any(a.startswith('--runner') for a in sys.argv[1:]) else 'norunner'
sys.stdout.write(msg + ' stdout\\n')
sys.stderr.write(msg + ' stderr\\n')
sys.exit(0)
"""
for fname in e2e_files + unit_files:
    test.write(fname, runner_probe_template)


def expect_runner_run(unit_paths, e2e_paths):
    unit_strs = {str(u) for u in unit_paths}
    out = ''
    for p in sorted(Path(p) for p in unit_paths + e2e_paths):
        has_runner = str(p) in unit_strs
        msg = 'runner' if has_runner else 'norunner'
        runner_opt = ' --runner DummyRunner' if has_runner else ''
        out += (
            f'{pythonstring}{pythonflags} {p}{runner_opt}\n'
            f'{msg} stdout\n'
            f'{msg} stderr\n\n'
        )
    total = len(unit_paths) + len(e2e_paths)
    out += f'Summary: {total} selected, 0 failed, 0 no result\n'
    return out


test.run(
    arguments='--no-progress -e --runner DummyRunner ext/test/subdir',
    status=0,
    stdout=expect_runner_run(unit_files, e2e_files),
    stderr=None,
)

test.pass_test()
