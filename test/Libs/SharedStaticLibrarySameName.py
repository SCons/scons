#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""
Verify that buildind a static library and a shared library with the same base
name on Windows reports a target conflict (due to the companion import
library having the same name as the static library) instead of silently
dropping the static library.
"""

import sys

import TestSCons

test = TestSCons.TestSCons(match=TestSCons.match_re)

if sys.platform != 'win32':
    test.skip_test("Test is Windows-specific.\n")

import SCons.Tool.MSCommon as msc

if not msc.msvc_exists() and not test.where_is('gcc'):
    test.skip_test("No MSVC or MinGW compiler found.\n")

test.file_fixture(
    ['fixture', 'SConstruct-SharedStaticLibrarySameName'], 'SConstruct'
)
test.file_fixture(['fixture', 'SharedStaticLibrarySameName.c'], 'foo.c')

for order, builders in (
    ('static-first', 'StaticLibrary and SharedLibrary'),
    ('shared-first', 'SharedLibrary and StaticLibrary'),
):
    expect = (
        "\n"
        + TestSCons.re_escape(
            f"scons: *** Two different builders ({builders}) "
            "were specified for the same target: "
        )
        + r"(?:foo\.lib|libfoo\.a)"
        + "\n"
        + TestSCons.file_expr
    )
    test.run(arguments=f'--dry-run ORDER={order}', status=2, stderr=expect)

test.pass_test()
