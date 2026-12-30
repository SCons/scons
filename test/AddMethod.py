#!/usr/bin/env python
#
# MIT License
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
Verify use of the AddMethod() global function (specifically, to add
an unbound method to the Environment class) and its counterpart
construction environment method.
"""

import TestSCons

test = TestSCons.TestSCons()

test.write('SConstruct', """
def foo(self):
    return 'foo-' + self['FOO']

AddMethod(Environment, foo)
env1 = Environment(FOO='111')
print(env1.foo())

env2 = Environment(FOO='222')
print(env2.foo())

env2.AddMethod(foo, 'bar')
env2['FOO'] = '333'

env3 = env2.Clone()
env3['FOO'] = '444'

print(env2.bar())
print(env3.bar())

# Regression test for issue #2429: accessing a method added with AddMethod()
# through an override environment must not rebind it on the base environment.
def show(self):
    return 'show-' + self['FOO']

def action(target, source, env):
    print(env.show())

def silent(target, source, env):
    return None

env4 = Environment(FOO='base')
env4.AddMethod(show)
env4.Command('a-override', Value(''), Action(action, strfunction=silent), FOO='override')
env4.Command('z-base', Value(''), Action(action, strfunction=silent))

env5 = env4.Override({'FOO': 'direct'})
print(env5.show())
print(env4.show())
""")

expect = """\
foo-111
foo-222
foo-333
foo-444
show-direct
show-base
show-override
show-base
"""

test.run(arguments='-Q', stdout=expect)

test.pass_test()
