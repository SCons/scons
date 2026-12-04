# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

def options(opts):
    opts.AddVariables(
        ('GOODOPT', 'A test variable', 'default'),
    )

def generate(env):
    env['GOODOPT_RESULT'] = env.get('GOODOPT')

def exists(env):
    return True
