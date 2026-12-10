# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

import sys

with open(sys.argv[1], 'w', newline='') as f:
    f.write(sys.argv[2].replace('\\', '/') + '\n')
