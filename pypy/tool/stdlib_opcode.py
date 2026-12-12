"""
Opcodes PyPy compiles Python source to.
"""

# load opcode.py as pythonopcode from our own lib

__all__ = ['opmap', 'opname', 'HAVE_ARGUMENT',
           'hasconst', 'hasname', 'hasjrel', 'hasjabs',
           'haslocal', 'hascompare', 'hasfree', 'cmp_op']

# Initialization

from rpython.rlib.unroll import unrolling_iterable
from rpython.tool.stdlib_opcode import BytecodeSpec

def load_pypy_opcode():
    from pypy.tool.lib_pypy import LIB_PYTHON
    opcode_path = LIB_PYTHON.join('opcode.py')
    d = {}
    with open(str(opcode_path)) as f:
        source = f.read()
    exec(compile(source, str(opcode_path), 'exec'), d)
    for name in __all__:
        if name in d:
            globals()[name] = d[name]
    return d

load_pypy_opcode()
del load_pypy_opcode

bytecode_spec = BytecodeSpec('pypy', opmap, HAVE_ARGUMENT)
bytecode_spec.to_globals(globals())

opcode_method_names = bytecode_spec.method_names
opcodedesc = bytecode_spec.opcodedesc

unrolling_opcode_descs = unrolling_iterable(
    bytecode_spec.ordered_opdescs)
