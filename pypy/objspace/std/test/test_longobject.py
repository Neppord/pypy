import py
from pypy.objspace.std import longobject as lobj
from rpython.rlib.rbigint import rbigint

class TestW_LongObject:
    def test_bigint_w(self):
        space = self.space
        fromlong = lobj.W_LongObject.fromlong
        assert isinstance(space.bigint_w(fromlong(42)), rbigint)
        assert space.bigint_w(fromlong(42)).eq(rbigint.fromint(42))
        assert space.bigint_w(fromlong(-1)).eq(rbigint.fromint(-1))
        w_obj = space.wrap("hello world")
        space.raises_w(space.w_TypeError, space.bigint_w, w_obj)
        w_obj = space.wrap(123.456)
        space.raises_w(space.w_TypeError, space.bigint_w, w_obj)

        w_obj = fromlong(42)
        assert space.unwrap(w_obj) == 42

    def test_overflow_error(self):
        space = self.space
        fromlong = lobj.W_LongObject.fromlong
        w_big = fromlong(10**900)
        space.raises_w(space.w_OverflowError, space.float_w, w_big)

    def test_rint_variants(self):
        from rpython.rtyper.tool.rfficache import platform
        space = self.space
        for r in platform.numbertype_to_rclass.values():
            if r is int:
                continue
            print(r)
            values = [0, -1, r.MASK>>1, -(r.MASK>>1)-1]
            for x in values:
                if not r.SIGNED:
                    x &= r.MASK
                w_obj = space.newlong_from_rarith_int(r(x))
                assert space.bigint_w(w_obj).eq(rbigint.fromlong(x))


class AppTestLong:
    def test_trunc(self):
        import math
        assert math.trunc(long(1)) == long(1)
        assert math.trunc(-long(1)) == -long(1)

    def test_add(self):
        x = long(123)
        assert int(x + long(12443)) == 123 + 12443
        x = -20
        assert x + 2 + long(3) + True == -long(14)

    def test_sub(self):
        assert int(long(58543) - long(12332)) == 58543 - 12332
        assert int(long(58543) - 12332) == 58543 - 12332
        assert int(58543 - long(12332)) == 58543 - 12332
        x = long(237123838281233)
        assert x * 12 == x * long(12)

    def test_mul(self):
        x = long(363)
        assert x * 2 ** 40 == x << 40

    def test_truediv(self):
        d = {}
        exec("from __future__ import division; a = 31415926L / 10000000L", d)
        assert d['a'] == 3.1415926

    def test_floordiv(self):
        x = long(31415926)
        a = x // long(10000000)
        assert a == long(3)

    def test_int_floordiv(self):
        import sys

        x = long(3000)
        a = x // 1000
        assert a == long(3)

        x = long(3000)
        a = x // -1000
        assert a == -long(3)

        x = long(3000)
        raises(ZeroDivisionError, "x // 0")

        n = sys.maxint+1
        assert n / int(-n) == -long(1)

    def test_numerator_denominator(self):
        assert (long(1)).numerator == long(1)
        assert (long(1)).denominator == long(1)
        assert (long(42)).numerator == long(42)
        assert (long(42)).denominator == long(1)

    def test_compare(self):
        Z = 0
        ZL = long(0)

        assert Z == ZL
        assert not (Z != ZL)
        assert ZL == Z
        assert not (ZL != Z)
        assert Z <= ZL
        assert not (Z < ZL)
        assert ZL <= ZL
        assert not (ZL < ZL)

        for BIG in (long(1), long(1) << 62, long(1) << 9999):
            assert not (Z == BIG)
            assert Z != BIG
            assert not (BIG == Z)
            assert BIG != Z
            assert not (ZL == BIG)
            assert ZL != BIG
            assert Z <= BIG
            assert Z < BIG
            assert not (BIG <= Z)
            assert not (BIG < Z)
            assert ZL <= BIG
            assert ZL < BIG
            assert not (BIG <= ZL)
            assert not (BIG < ZL)
            assert not (Z <= -BIG)
            assert not (Z < -BIG)
            assert -BIG <= Z
            assert -BIG < Z
            assert not (ZL <= -BIG)
            assert not (ZL < -BIG)
            assert -BIG <= ZL
            assert -BIG < ZL
            #
            assert not (BIG <  int(BIG))
            assert     (BIG <= int(BIG))
            assert     (BIG == int(BIG))
            assert not (BIG != int(BIG))
            assert not (BIG >  int(BIG))
            assert     (BIG >= int(BIG))
            #
            assert     (BIG <  int(BIG)+1)
            assert     (BIG <= int(BIG)+1)
            assert not (BIG == int(BIG)+1)
            assert     (BIG != int(BIG)+1)
            assert not (BIG >  int(BIG)+1)
            assert not (BIG >= int(BIG)+1)
            #
            assert not (BIG <  int(BIG)-1)
            assert not (BIG <= int(BIG)-1)
            assert not (BIG == int(BIG)-1)
            assert     (BIG != int(BIG)-1)
            assert     (BIG >  int(BIG)-1)
            assert     (BIG >= int(BIG)-1)
            #
            assert not (int(BIG) <  BIG)
            assert     (int(BIG) <= BIG)
            assert     (int(BIG) == BIG)
            assert not (int(BIG) != BIG)
            assert not (int(BIG) >  BIG)
            assert     (int(BIG) >= BIG)
            #
            assert not (int(BIG)+1 <  BIG)
            assert not (int(BIG)+1 <= BIG)
            assert not (int(BIG)+1 == BIG)
            assert     (int(BIG)+1 != BIG)
            assert     (int(BIG)+1 >  BIG)
            assert     (int(BIG)+1 >= BIG)
            #
            assert     (int(BIG)-1 <  BIG)
            assert     (int(BIG)-1 <= BIG)
            assert not (int(BIG)-1 == BIG)
            assert     (int(BIG)-1 != BIG)
            assert not (int(BIG)-1 >  BIG)
            assert not (int(BIG)-1 >= BIG)

    def test_conversion(self):
        class long2(long):
            pass
        x = long(1)
        x = long2(x<<100)
        y = int(x)
        assert type(y) == long
        assert type(+long2(5)) is long
        assert type(long2(5) << 0) is long
        assert type(long2(5) >> 0) is long
        assert type(long2(5) + 0) is long
        assert type(long2(5) - 0) is long
        assert type(long2(5) * 1) is long
        assert type(1 * long2(5)) is long
        assert type(0 + long2(5)) is long
        assert type(-long2(0)) is long
        assert type(long2(5) // 1) is long

    def test_shift(self):
        assert long(65) >> long(2) == long(16)
        assert long(65) >> 2 == long(16)
        assert 65 >> long(2) == long(16)
        assert long(65) << long(2) == long(65) * 4
        assert long(65) << 2 == long(65) * 4
        assert 65 << long(2) == long(65) * 4
        raises(ValueError, "1L << -1L")
        raises(ValueError, "1L << -1")
        raises(OverflowError, "1L << (2 ** 100)")
        raises(ValueError, "1L >> -1L")
        raises(ValueError, "1L >> -1")
        raises(OverflowError, "1L >> (2 ** 100)")

    def test_pow(self):
        x = long(0)
        assert pow(x, long(0), long(1)) == long(0)
        assert pow(-long(1), -long(1)) == -1.0
        assert pow(2 ** 68, 0.5) == 2.0 ** 34
        assert pow(2 ** 68, 2) == 2 ** 136
        raises(TypeError, pow, long(2), -1, 3)
        raises(ValueError, pow, long(2), 5, 0)

        # some rpow tests
        assert pow(0, long(0), long(1)) == long(0)
        assert pow(-1, -long(1)) == -1.0

    def test_int_pow(self):
        x = long(2)
        assert pow(x, 2) == long(4)
        assert pow(x, 2, 2) == long(0)
        assert pow(x, 2, long(3)) == long(1)

    def test_getnewargs(self):
        assert  long(0) .__getnewargs__() == (long(0),)
        assert  (-long(1)) .__getnewargs__() == (-long(1),)

    def test_divmod(self):
        def check_division(x, y):
            q, r = divmod(x, y)
            pab, pba = x*y, y*x
            assert pab == pba
            assert q == x // y
            assert r == x % y
            assert x == q*y + r
            if y > 0:
                assert 0 <= r < y
            else:
                assert y < r <= 0
        for x in [-long(1), long(0), long(1), long(2) ** 100 - 1, -long(2) ** 100 - 1]:
            for y in [-long(105566530), -long(1), long(1), long(1034522340)]:
                print("checking division for %s, %s" % (x, y))
                check_division(x, y)
                check_division(x, int(y))
                check_division(int(x), y)
        # special case from python tests:
        s1 = 33
        s2 = 2
        x = 16565645174462751485571442763871865344588923363439663038777355323778298703228675004033774331442052275771343018700586987657790981527457655176938756028872904152013524821759375058141439
        x >>= s1*16
        y = 10953035502453784575
        y >>= s2*16
        x = long(0x3FE0003FFFFC0001FFF)
        y = long(0x9800FFC1)
        check_division(x, y)
        raises(ZeroDivisionError, "x // 0L")
        raises(ZeroDivisionError, "x % 0L")
        raises(ZeroDivisionError, divmod, x, long(0))
        raises(ZeroDivisionError, "x // 0")
        raises(ZeroDivisionError, "x % 0")
        raises(ZeroDivisionError, divmod, x, 0)

    def test_int_divmod(self):
        q, r = divmod(long(100), 11)
        assert q == long(9)
        assert r == long(1)

    def test_format(self):
        assert repr(12345678901234567890) == '12345678901234567890L'
        assert str(12345678901234567890) == '12345678901234567890'
        assert hex(long(0x1234567890ABCDEF)) == '0x1234567890abcdefL'
        assert oct(long(0o1234567012345670)) == '01234567012345670L'

    def test_bits(self):
        x = long(0xAAAAAAAA)
        assert x | long(0x55555555) == long(0xFFFFFFFF)
        assert x & long(0x55555555) == long(0x00000000)
        assert x ^ long(0x55555555) == long(0xFFFFFFFF)
        assert -x | long(0x55555555) == -long(0xAAAAAAA9)
        assert x | long(0x555555555) == long(0x5FFFFFFFF)
        assert x & long(0x555555555) == long(0x000000000)
        assert x ^ long(0x555555555) == long(0x5FFFFFFFF)

    def test_hash(self):
        # ints have the same hash as equal longs
        for i in range(-4, 14):
            assert hash(i) == hash(long(i)) == long(i).__hash__()
        # might check too much -- it's ok to change the hashing algorithm
        assert hash(long(123456789)) == 123456789
        assert hash(long(1234567890123456789)) in (
            -1895067127,            # with 32-bit platforms
            1234567890123456789)    # with 64-bit platforms

    def test_math_log(self):
        import math
        raises(ValueError, math.log, long(0))
        raises(ValueError, math.log, -long(1))
        raises(ValueError, math.log, -long(2))
        raises(ValueError, math.log, -(long(1) << 10000))
        #raises(ValueError, math.log, 0)
        raises(ValueError, math.log, -1)
        raises(ValueError, math.log, -2)

    def test_long(self):
        import sys
        n = -sys.maxint-1
        assert long(n) == n
        assert str(long(n)) == str(n)
        a = buffer('123')
        assert long(a) == long(123)

    def test_huge_longs(self):
        import operator
        x = long(1)
        huge = x << long(40000)
        raises(OverflowError, float, huge)
        raises(OverflowError, operator.truediv, huge, 3)
        raises(OverflowError, operator.truediv, huge, long(3))

    def test_just_trunc(self):
        class myint(object):
            def __trunc__(self):
                return 42
        assert long(myint()) == 42

    def test_override___long__(self):
        class mylong(long):
            def __long__(self):
                return long(42)
        assert long(mylong(21)) == long(42)
        class myotherlong(long):
            pass
        assert long(myotherlong(21)) == long(21)

    def test___long__(self):
        class A(object):
            def __long__(self):
                return 42
        assert long(A()) == long(42)
        class B(object):
            def __int__(self):
                return 42
        raises(TypeError, long, B())

        class LongSubclass(long):
            pass
        class ReturnsLongSubclass(object):
            def __long__(self):
                return LongSubclass(long(42))
        n = long(ReturnsLongSubclass())
        assert n == 42
        assert type(n) is LongSubclass

    def test_trunc_returns(self):
        # but!: (blame CPython 2.7)
        class Integral(object):
            def __int__(self):
                return 42
        class TruncReturnsNonLong(object):
            def __trunc__(self):
                return Integral()
        n = long(TruncReturnsNonLong())
        assert type(n) is long
        assert n == 42

        class LongSubclass(long):
            pass
        class TruncReturnsNonInt(object):
            def __trunc__(self):
                return LongSubclass(42)
        n = long(TruncReturnsNonInt())
        assert n == 42
        assert type(n) is LongSubclass

    def test_long_before_string(self):
        class A(str):
            def __long__(self):
                return 42
        assert long(A('abc')) == 42

    def test_long_errors(self):
        raises(TypeError, long, 12, 12)
        raises(ValueError, long, 'xxxxxx?', 12)

    def test_conjugate(self):
        assert (long(7)).conjugate() == long(7)
        assert (-long(7)).conjugate() == -long(7)

        class L(long):
            pass

        assert type(L(7).conjugate()) is long

        class L(long):
            def __pos__(self):
                return 43
        assert L(7).conjugate() == long(7)

    def test_bit_length(self):
        assert long(8).bit_length() == 4
        assert (-1<<40).bit_length() == 41
        assert ((2**31)-1).bit_length() == 31

    def test_negative_zero(self):
        x = eval("-0L")
        assert x == long(0)

    def test_mix_int_and_long(self):
        class IntLongMixClass(object):
            def __int__(self):
                return long(42)

            def __long__(self):
                return 64

        mixIntAndLong = IntLongMixClass()
        as_long = long(mixIntAndLong)
        assert type(as_long) is long
        assert as_long == 64

    def test_long_real(self):
        class A(long): pass
        b = A(5).real
        assert type(b) is long

    def test__int__(self):
        class A(long):
            def __int__(self):
                return 42

        assert int(long(3)) == long(3)
        assert int(A(13)) == 42

    def test_long_error_msg(self):
        e = raises(TypeError, long, [])
        assert str(e.value) == (
            "long() argument must be a string or a number, not 'list'")

    def test_coerce(self):
        assert long(3).__coerce__(long(4)) == (long(3), long(4))
        assert long(3).__coerce__(4) == (3, 4)
        assert long(3).__coerce__(object()) == NotImplemented

    def test_linear_long_base_16(self):
        # never finishes if long(_, 16) is not linear-time
        size = 100000
        n = "a" * size
        expected = (2 << (size * 4)) // 3
        assert long(n, 16) == expected

    def test_error_message_wrong_self(self):
        unboundmeth = long.__str__
        e = raises(TypeError, unboundmeth, 42)
        assert "long" in str(e.value)
        if hasattr(unboundmeth, 'im_func'):
            e = raises(TypeError, unboundmeth.im_func, 42)
            assert "'long'" in str(e.value)
