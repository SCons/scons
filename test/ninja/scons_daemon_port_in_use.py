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
When the SCons daemon cannot open its request server (here another socket
holds the port; on Windows a port in a reserved range does the same), the
daemon exits and the build fails at once. Before, the daemon
lived on without a server until its keep-alive ran out, and the build
waited for it with no error.
"""

import socket
from timeit import default_timer as timer

import TestSCons
from TestCmd import IS_WINDOWS

test = TestSCons.TestSCons()

try:
    import ninja
except ImportError:
    test.skip_test("Could not find ninja module in python")

# The daemon's keep-alive in seconds: without the fix the build fails only
# when it runs out.
keep_alive = 30

test.write('SConstruct', f"""\
SetOption('experimental', 'ninja')
DefaultEnvironment(tools=[])
env = Environment(tools=[])
env['NINJA_SCONS_DAEMON_PORT'] = int(ARGUMENTS['PORT'])
env['NINJA_SCONS_DAEMON_KEEP_ALIVE'] = {keep_alive}
env.Tool('ninja')

def copy(target, source, env):
    with open(str(source[0]), 'rb') as src, open(str(target[0]), 'wb') as tgt:
        tgt.write(src.read())

# A Python function action: the build needs the SCons daemon.
env.Command('out.txt', 'in.txt', copy)
""")
test.write('in.txt', 'in\n')

# Hold the port without listening on it: the daemon cannot bind it, and a
# connection to it is refused, as with a reserved port.
holder = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
if IS_WINDOWS:
    # Otherwise Windows lets the daemon's SO_REUSEADDR socket share the port.
    holder.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
holder.bind(('127.0.0.1', 0))
port = holder.getsockname()[1]

start = timer()
test.run(arguments=f'PORT={port}', status=2, stdout=None, stderr=None)
elapsed = timer() - start
holder.close()

test.must_contain_all(test.stdout(), 'Server process died, aborting: 1')
if elapsed >= keep_alive:
    test.fail_test(message=f"The build failed only after {elapsed:.1f} s, "
                           f"when the daemon's keep-alive of {keep_alive} s ran out.")
test.must_not_exist('out.txt')

test.pass_test()

# Local Variables:
# tab-width:4
# indent-tabs-mode:nil
# End:
# vim: set expandtab tabstop=4 shiftwidth=4:
