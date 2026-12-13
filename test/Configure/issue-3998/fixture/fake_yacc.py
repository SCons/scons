# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""Minimal stand-in for yacc, used by the Issue 3998 regression test."""

import getopt
import sys

cmd_opts, args = getopt.getopt(sys.argv[1:], 'o:')
for opt, arg in cmd_opts:
    if opt == '-o':
        out = arg

with open(out, 'w') as ofp:
    ofp.write("""\
#include <stdio.h>
int main(void)
{
    printf("HELLO\\n");
    return 0;
}
""")
