from pypy.interpreter.pyparser import parsestring
from rpython.tool.twothree import bytes2str
import py, sys

class TestParsetring:
    def parse_and_compare(self, literal, value, encoding=None):
        space = self.space
        w_ret = parsestring.parsestr(space, encoding, literal)
        assert space.type(w_ret) == space.w_bytes
        assert space.str_w(w_ret) == value

    def parse_and_compare_unicode(self, literal, expected_utf8, encoding=None):
        space = self.space
        w_ret = parsestring.parsestr(space, encoding, literal)
        assert space.type(w_ret) == space.w_unicode
        assert space.utf8_w(w_ret) == expected_utf8

    def test_simple(self):
        space = self.space
        for s in ['hello world', 'hello\n world']:
            self.parse_and_compare(repr(s), s)

        self.parse_and_compare("'''hello\\x42 world'''", 'hello\x42 world')

        # octal
        self.parse_and_compare(r'"\0"', chr(0))
        self.parse_and_compare(r'"\07"', chr(7))
        self.parse_and_compare(r'"\123"', chr(0o123))
        self.parse_and_compare(r'"\400"', chr(0))
        self.parse_and_compare(r'"\9"', '\\' + '9')
        self.parse_and_compare(r'"\08"', chr(0) + '8')

        # hexadecimal
        self.parse_and_compare(r'"\xfF"', chr(0xFF))
        self.parse_and_compare(r'"\""', '"')
        self.parse_and_compare(r"'\''", "'")
        for s in (r'"\x"', r'"\x7"', r'"\x7g"'):
            space.raises_w(space.w_ValueError,
                           parsestring.parsestr, space, None, s)

    def test_unicode(self):
        space = self.space
        for s in ['hello world', 'hello\n world']:
            self.parse_and_compare_unicode('u' + repr(s), s)

        self.parse_and_compare_unicode("u'''hello\\x42 world'''",
                                       'hello\x42 world')
        self.parse_and_compare_unicode("u'''hello\\u0842 world'''",
                                       bytes2str(u'hello\u0842 world'.encode('utf8')))

        s = bytes2str(b"u'\x81'".decode("koi8-u").encode("utf8"))
        w_ret = parsestring.parsestr(self.space, 'koi8-u', s)
        assert space.utf8_w(w_ret) == bytes2str(b"\x81".decode("koi8-u").encode("utf8"))

    def test_unicode_literals(self):
        space = self.space
        w_ret = parsestring.parsestr(space, None, repr("hello"), True)
        assert space.isinstance_w(w_ret, space.w_unicode)
        w_ret = parsestring.parsestr(space, None, "b'hi'", True)
        assert space.isinstance_w(w_ret, space.w_bytes)
        w_ret = parsestring.parsestr(space, None, "r'hi'", True)
        assert space.isinstance_w(w_ret, space.w_unicode)

    def test_bytes(self):
        space = self.space
        b = "b'hello'"
        w_ret = parsestring.parsestr(space, None, b)
        assert space.unwrap(w_ret) == "hello"
        b = "b'''hello'''"
        w_ret = parsestring.parsestr(space, None, b)
        assert space.unwrap(w_ret) == "hello"

    def test_simple_enc_roundtrip(self):
        space = self.space
        s = bytes2str(b"'\x81\\t'".decode("koi8-u").encode("utf8"))
        w_ret = parsestring.parsestr(self.space, 'koi8-u', s)
        ret = space.str_w(w_ret)
        assert ret == "\x81\t"

    def test_multiline_unicode_strings_with_backslash(self):
        space = self.space
        s = '"""' + '\\' + '\n"""'
        w_ret = parsestring.parsestr(space, None, s)
        assert space.str_w(w_ret) == ''

    def test_bug1(self):
        space = self.space
        expected = ['x', ' ', chr(0xc3), chr(0xa9), ' ', '\n']
        input = ["'", 'x', ' ', chr(0xc3), chr(0xa9), ' ', chr(92), 'n', "'"]
        w_ret = parsestring.parsestr(space, 'utf8', ''.join(input))
        assert space.str_w(w_ret) == ''.join(expected)

    def test_wide_unicode_in_source(self):
        if sys.maxunicode == 65535:
            py.test.skip("requires a wide-unicode host")
        self.parse_and_compare_unicode('u"\xf0\x9f\x92\x8b"',
                                       '\xf0\x9f\x92\x8b',
                                       encoding='utf-8')

    def test_decode_unicode_utf8(self):
        buf = parsestring.decode_unicode_utf8(self.space,
                                              'u"\xf0\x9f\x92\x8b"', 2, 6)
        assert buf == r"\U0001f48b"
