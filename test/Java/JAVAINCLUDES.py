#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""
Verify that the JNI include paths come from the JDK of the javac which
is used, and not from every JDK which happens to be installed.
"""

import os
import os.path

import TestSCons

test = TestSCons.TestSCons()

where_javac, java_version = test.java_where_javac()

if not where_javac:
    test.skip_test("No javac found; skipping test.\n")

test.file_fixture(['Java-fixture', 'SConstruct-includes'], 'SConstruct')
test.run(arguments='.')

javac = None
includes = []
for line in test.stdout().splitlines():
    if line.startswith('JAVAC: '):
        javac = line[len('JAVAC: ') :].strip()
    elif line.startswith('INCLUDE: '):
        includes.append(line[len('INCLUDE: ') :].strip())

assert javac, "Could not find the javac which is used\n"
assert includes, "No JNI include paths found\n"

# The javac must be in a bin directory of a JDK for the include paths
# to be taken from that JDK.
bin_dir = os.path.dirname(os.path.realpath(javac))
if os.path.basename(bin_dir).lower() != 'bin':
    test.skip_test("The javac is not in a JDK layout; skipping test.\n")

jdk = os.path.normcase(os.path.dirname(bin_dir))

for path in includes:
    real = os.path.normcase(os.path.realpath(path))
    assert real.startswith(jdk), (
        "Include path %s is not in the JDK %s of the javac %s\n"
        % (path, jdk, javac)
    )

test.pass_test()
