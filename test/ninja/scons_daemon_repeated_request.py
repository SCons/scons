#!/usr/bin/env python
#
# Copyright The SCons Foundation
#
# Permission is hereby granted, free of charge, to any person obtaining
# a copy of this software and associated documentation files (the
# "Software"), to deal in the Software without restriction, including
# without limitation the rights to use, copy, modify, merge, publish,
# distribute, sublicense, and/or sell copies of the Software, and to
# permit persons to whom the Software is furnished to do so, subject to
# the following conditions:
#
# The above copyright notice and this permission notice shall be included
# in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY
# KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
# WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
# LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
# OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
# WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

"""
A second request for a node the SCons daemon has already built must wait
for the new build. If the daemon answers at once, ninja goes on with the
edges that depend on the node while SCons is still building it: here the
copy finds no slow.txt, because SCons removed it before rebuilding; when
the old output is still there, the dependent edges use it, or restat skips
them.
"""

import socket

import TestSCons
from TestCmd import IS_WINDOWS

test = TestSCons.TestSCons()

try:
    import ninja
except ImportError:
    test.skip_test("Could not find ninja module in python")

ninja_bin = TestSCons.NINJA_BINARY

# A port the daemon can open: a random one may fall in a range Windows
# reserved, and the daemon then has no request server.
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]

test.write('SConstruct', """\
import time

SetOption('experimental', 'ninja')
DefaultEnvironment(tools=[])
env = Environment(tools=[])
env['NINJA_SCONS_DAEMON_PORT'] = int(ARGUMENTS['PORT'])
env.Tool('ninja')

def slow_copy(target, source, env):
    # Finishes well after an early answer of the daemon reaches ninja.
    time.sleep(2)
    with open(str(source[0]), 'rb') as src, open(str(target[0]), 'wb') as tgt:
        tgt.write(src.read())

# A Python function action: ninja asks the SCons daemon to build it.
env.Command('slow.txt', 'slow.in', slow_copy)
# A command ninja runs itself, after slow.txt.
env.Command('copy.txt', 'slow.txt', Copy('$TARGET', '$SOURCE'))
""")

test.write('slow.in', 'first\n')
test.run(arguments=f'PORT={port}', stdout=None, stderr=None)
test.must_match('copy.txt', 'first\n')

# The daemon is still up and has built slow.txt once: build it again.
test.sleep()  # delay for timestamps: the daemon's SCons uses timestamp-match
test.write('slow.in', 'second\n')
program = test.workpath('run_ninja_env.bat') if IS_WINDOWS else ninja_bin
test.run(program=program, stdout=None, stderr=None)
test.must_match('slow.txt', 'second\n')
test.must_match('copy.txt', 'second\n')

test.pass_test()

# Local Variables:
# tab-width:4
# indent-tabs-mode:nil
# End:
# vim: set expandtab tabstop=4 shiftwidth=4:
