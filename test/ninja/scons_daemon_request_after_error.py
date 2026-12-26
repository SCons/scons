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
The SCons daemon answers each request for a node with the result of the
build that request started: a node that failed is reported as failed, and
once its input is fixed, the next request builds it and succeeds instead of
getting the old error or an answer from an earlier build.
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
SetOption('experimental', 'ninja')
DefaultEnvironment(tools=[])
env = Environment(tools=[])
env['NINJA_SCONS_DAEMON_PORT'] = int(ARGUMENTS['PORT'])
env.Tool('ninja')

def checked_copy(target, source, env):
    with open(str(source[0]), 'rb') as src:
        text = src.read()
    if text == b'fail\\n':
        return 1
    with open(str(target[0]), 'wb') as tgt:
        tgt.write(text)
    return 0

# A Python function action: ninja asks the SCons daemon to build it.
env.Command('checked.txt', 'checked.in', checked_copy)
""")

test.write('checked.in', 'first\n')
test.run(arguments=f'PORT={port}', stdout=None, stderr=None)
test.must_match('checked.txt', 'first\n')

# The daemon is still up. The same node fails...
program = test.workpath('run_ninja_env.bat') if IS_WINDOWS else ninja_bin
test.sleep()  # delay for timestamps: the daemon's SCons uses timestamp-match
test.write('checked.in', 'fail\n')
test.run(program=program, status=1, stdout=None, stderr=None)

# ...and then builds again once its input is fixed.
test.sleep()  # delay for timestamps
test.write('checked.in', 'second\n')
test.run(program=program, stdout=None, stderr=None)
test.must_match('checked.txt', 'second\n')

test.pass_test()

# Local Variables:
# tab-width:4
# indent-tabs-mode:nil
# End:
# vim: set expandtab tabstop=4 shiftwidth=4:
