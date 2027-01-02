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

import collections
import os
import sys
import unittest

import TestCmd

import SCons.compat
import SCons.Node.FS
import SCons.Scanner.LaTeX

test = TestCmd.TestCmd(workdir = '')

test.write('test1.latex',r"""
\include{inc1}
\input{inc2}
include{incNO}
%\include{incNO}
xyzzy \include{inc6}
\subimport{subdir}{inc3}
\import{subdir}{inc3a}
\includefrom{subdir}{inc3b}
\subincludefrom{subdir}{inc3c}
\inputfrom{subdir}{inc3d}
\subinputfrom{subdir}{inc3e}
""")

test.write('test2.latex',r"""
\include{inc1}
\include{inc3}
""")

test.write('test3.latex',r"""
\includegraphics{inc4.eps}
\includegraphics[width=60mm]{inc5.xyz}
""")

test.write('test4.latex',r"""
\include{inc1}\include{inc2}
\only<1>{\includegraphics{inc5.xyz}}%
\only<2>{\includegraphics{inc7.png}}
""")

test.write('test5.latex',r"""
\usetheme{scons}
""")
test.write('beamerthemescons.sty',r"""
\usecolortheme[option]{scons}
\usefonttheme{scons}
\useinnertheme{scons}
\useoutertheme{scons}
""")
for theme in ('color', 'font', 'inner', 'outer'):
    test.write('beamer' + theme + 'themescons.sty', "\n")

test.write('test6.latex',r"""
\include{inc1}
\subimport{subdir}{inc3}
\subimport{subdir2}{inc3}
""")

test.subdir('subdir')

test.write('inc1.tex',"\n")
test.write('inc2.tex',"\n")
test.write(['subdir', 'inc3.tex'], "\n")
for suffix in 'abcde':
    test.write(['subdir', 'inc3%s.tex' % suffix], "\n")
test.write(['subdir', 'inc3b.tex'], "\n")
test.write(['subdir', 'inc3c.tex'], "\n")
test.write(['subdir', 'inc4.eps'], "\n")
test.write('inc5.xyz', "\n")
test.write('inc6.tex', "\n")
test.write('inc7.png', "\n")
test.write('incNO.tex', "\n")

test.subdir('subdir2')

test.write(['subdir2', 'inc3.tex'], "\\input{inc2}\n")

test.write('test7.latex',r"""
\usepackage{scons}
""")
test.write('scons.sty',r"""
\RequirePackage[option]{other}
\RequirePackage{system}
""")
test.write('other.sty', "\n")

test.write('test8.latex',r"""
\usepackage{glossaries}
\makeglossaries
%\loadglsentries[\acronymtype]{incNO}
\loadglsentries{inc1}
\loadglsentries[symbol]{inc2.tex}
\loadglsentries [\acronymtype] {inc3}
""")

# define some helpers:
#   copied from CTest.py
class DummyEnvironment(collections.UserDict):
    def __init__(self, **kw) -> None:
        super().__init__()
        self.data.update(kw)
        self.fs = SCons.Node.FS.FS(test.workpath(''))

    def Dictionary(self, *args):
        return self.data

    def subst(self, strSubst, target=None, source=None, conv=None):
        if strSubst[0] == '$':
            return self.data[strSubst[1:]]
        return strSubst

    def subst_list(self, strSubst, target=None, source=None, conv=None):
        if strSubst[0] == '$':
            return [self.data[strSubst[1:]]]
        return [[strSubst]]

    def subst_path(self, path, target=None, source=None, conv=None):
        if not isinstance(path, list):
            path = [path]
        return list(map(self.subst, path))

    def get_calculator(self):
        return None

    def get_factory(self, factory):
        return factory or self.fs.File

    def Dir(self, filename):
        return self.fs.Dir(filename)

    def File(self, filename):
        return self.fs.File(filename)

if os.path.normcase('foo') == os.path.normcase('FOO'):
    my_normpath = os.path.normcase
else:
    my_normpath = os.path.normpath

def deps_match(self, deps, headers) -> None:
    global my_normpath
    scanned = list(map(my_normpath, list(map(str, deps))))
    expect = list(map(my_normpath, headers))
    self.assertTrue(scanned == expect, "expect %s != scanned %s" % (expect, scanned))


class LaTeXScannerTestCase1(unittest.TestCase):
    def runTest(self) -> None:
        env = DummyEnvironment(LATEXSUFFIXES = [".tex", ".ltx", ".latex"])
        s = SCons.Scanner.LaTeX.LaTeXScanner()
        path = s.path(env)
        deps = s(env.File('test1.latex'), env, path)
        headers = ['inc1.tex', 'inc2.tex', 'inc6.tex',
                   'subdir/inc3.tex', 'subdir/inc3a.tex',
                   'subdir/inc3b.tex', 'subdir/inc3c.tex',
                   'subdir/inc3d.tex', 'subdir/inc3e.tex']
        deps_match(self, deps, headers)

class LaTeXScannerTestCase2(unittest.TestCase):
     def runTest(self) -> None:
         env = DummyEnvironment(TEXINPUTS=[test.workpath("subdir")],LATEXSUFFIXES = [".tex", ".ltx", ".latex"])
         s = SCons.Scanner.LaTeX.LaTeXScanner()
         path = s.path(env)
         deps = s(env.File('test2.latex'), env, path)
         headers = ['inc1.tex', 'subdir/inc3.tex']
         deps_match(self, deps, headers)

class LaTeXScannerTestCase3(unittest.TestCase):
     def runTest(self) -> None:
         env = DummyEnvironment(TEXINPUTS=[test.workpath("subdir")],LATEXSUFFIXES = [".tex", ".ltx", ".latex"])
         s = SCons.Scanner.LaTeX.LaTeXScanner()
         path = s.path(env)
         deps = s(env.File('test3.latex'), env, path)
         files = ['inc5.xyz', 'subdir/inc4.eps']
         deps_match(self, deps, files)

class LaTeXScannerTestCase4(unittest.TestCase):
     def runTest(self) -> None:
         env = DummyEnvironment(TEXINPUTS=[test.workpath("subdir")],LATEXSUFFIXES = [".tex", ".ltx", ".latex"])
         s = SCons.Scanner.LaTeX.LaTeXScanner()
         path = s.path(env)
         deps = s(env.File('test4.latex'), env, path)
         files = ['inc1.tex', 'inc2.tex', 'inc5.xyz', 'inc7.png']
         deps_match(self, deps, files)

class LaTeXScannerTestCase5(unittest.TestCase):
     def runTest(self) -> None:
         env = DummyEnvironment(TEXINPUTS=[test.workpath("subdir")],LATEXSUFFIXES = [".tex", ".ltx", ".latex"])
         s = SCons.Scanner.LaTeX.LaTeXScanner()
         path = s.path(env)
         deps = s(env.File('test5.latex'), env, path)
         files = ['beamer' + _ + 'themescons.sty' for _ in
                  ('color', 'font', 'inner', 'outer', '')]
         deps_match(self, deps, files)

class LaTeXScannerTestCase6(unittest.TestCase):
     def runTest(self) -> None:
         env = DummyEnvironment(TEXINPUTS=[test.workpath("subdir")],LATEXSUFFIXES = [".tex", ".ltx", ".latex"])
         s = SCons.Scanner.LaTeX.LaTeXScanner()
         path = s.path(env)
         deps = s(env.File('test6.latex'), env, path)
         files = ['inc1.tex', 'inc2.tex', 'subdir/inc3.tex', 'subdir2/inc3.tex']

         # on windows the paths used to sort are all caps and use backslash
         # due to this only on windows subdir2 < subdir\, so this is the expected order
         files_win = ['inc1.tex', 'inc2.tex', 'subdir2/inc3.tex', 'subdir/inc3.tex']

         if sys.platform == 'win32':
             deps_match(self, deps, files_win)
         else:
             deps_match(self, deps, files)

class LaTeXScannerTestCase7(unittest.TestCase):
     def runTest(self) -> None:
         env = DummyEnvironment(TEXINPUTS=[test.workpath("subdir")],LATEXSUFFIXES = [".tex", ".ltx", ".latex"])
         s = SCons.Scanner.LaTeX.LaTeXScanner()
         path = s.path(env)
         deps = s(env.File('test7.latex'), env, path)
         files = ["other.sty", "scons.sty"]
         deps_match(self, deps, files)

class LaTeXScannerTestCase8(unittest.TestCase):
    def runTest(self) -> None:
        """Files of glossary entries are found (issue #4506)"""
        env = DummyEnvironment(
            TEXINPUTS=[test.workpath("subdir")],
            LATEXSUFFIXES=[".tex", ".ltx", ".latex"],
        )
        s = SCons.Scanner.LaTeX.LaTeXScanner()
        path = s.path(env)
        deps = s(env.File('test8.latex'), env, path)
        deps_match(self, deps, ['inc1.tex', 'inc2.tex', 'subdir/inc3.tex'])

if __name__ == "__main__":
    unittest.main()
