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

import TestSCons

test = TestSCons.TestSCons()

test.subdir('foo')
test.subdir('bar')
test.subdir(['bar', 'baz'])
test.subdir('dir1')

test.write('testfile1', 'test 1\n')
test.write(['foo', 'testfile2'], 'test 2\n')
test.write(['bar', 'testfile1'], 'test 3\n')
test.write(['bar', 'baz', 'testfile2'], 'test 4\n')
test.write(['dir1', 'camelCaseFoo'], 'camel case foo\n')
test.write('source.txt', 'source content\n')

test.write('SConstruct', """
env = Environment(FILE='file', BAR='bar')
file1 = FindFile('testfile1', ['foo', '.', 'bar', 'bar/baz'])
with open(file1, 'r') as f:
    print(f.read(), end='')
file2 = env.FindFile('test${FILE}1', ['bar', 'foo', '.', 'bar/baz'])
with open(file2, 'r') as f:
    print(f.read(), end='')
file3 = FindFile('testfile2', ['foo', '.', 'bar', 'bar/baz'])
with open(file3, 'r') as f:
    print(f.read(), end='')
file4 = env.FindFile('testfile2', ['$BAR/baz', 'foo', '.', 'bar'])
with open(file4, 'r') as f:
    print(f.read(), end='')

# Issue #2793: a mixed-case filename must be found on Cygwin (and msys, which
#  uses cygwin runtime), where os.listdir() entries are cached in upper case.
file5 = FindFile('camelCaseFoo', ['dir1'])
with open(file5, 'r') as f:
    print(f.read(), end='')

# Test finding unbuilt derived files
derived = env.Command('derived.txt', 'source.txt', Copy('$TARGET', '$SOURCE'))
found_derived = FindFile('derived.txt', ['.'])
print('Found derived:', str(found_derived))
""")

expect = test.wrap_stdout(
    read_str="""\
test 1
test 3
test 2
test 4
camel case foo
Found derived: derived.txt
""",
    build_str="""Copy("derived.txt", "source.txt")
""",
)

test.run(arguments=".", stdout=expect)

test.pass_test()
