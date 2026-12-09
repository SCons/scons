# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

import sys

with open(sys.argv[1], 'w') as f:
    f.write(sys.argv[2] + '\n')
