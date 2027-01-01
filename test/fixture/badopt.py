# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

# 'options' is reserved for a callable entry point; using it for data
# should produce a clear error, not a TypeError.
options = {'not': 'callable'}

def generate(env):
    pass

def exists(env):
    return True
