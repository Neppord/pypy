import py
from rpython.jit.metainterp.test import test_string
from rpython.jit.backend.arm.test.support import JitARMMixin

class TestString(JitARMMixin, test_string.TestLLtype):
    # for the individual tests see
    # ====> ../../../metainterp/test/test_string.py
    pass
