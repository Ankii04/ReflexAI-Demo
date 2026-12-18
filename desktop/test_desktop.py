import sys
import unittest
import zlib
from .surface import WIDTH, HEIGHT, RECTS, hit, center, validate
from .native import png


def fake_frame(values):
    data = bytearray(WIDTH*HEIGHT*4)
    for value,(left,top,right,bottom) in zip(values,RECTS):
        data[(top*WIDTH+left)*4]=value
    return bytes(data)


class TestPanel(unittest.TestCase):
    def test_png(self):
        data = png(bytes([54,32,11,0]),1,1)
        self.assertEqual(zlib.decompress(data[data.index(b"IDAT")+4:]),b"\x00\x0b\x20\x36")
        with self.assertRaises(ValueError):
            png(b"",2,3)

    def test_hit(self):
        for i in range(6):
            self.assertEqual(hit(*center(i)),i)
        for point in ((0,0),(-1,20),(WIDTH,HEIGHT),(200,90)):
            with self.assertRaises(ValueError):
                hit(*point)

    def test_relocate(self):
        a = fake_frame(range(6))
        self.assertEqual(validate(a,fake_frame([3,2,0,4,1,5]),*center(3)),0)
        self.assertEqual(validate(a,fake_frame([0,1,2,3,4,9]),*center(3)),3)

    def test_reject(self):
        a = fake_frame(range(6))
        for values in ([0,1,2,5,4,5],[0,1,2,3,4,3]):
            with self.assertRaises(ValueError):
                validate(a,fake_frame(values),*center(3))

    @unittest.skipUnless(sys.platform=="win32","Win32 only")
    def test_native(self):
        from .__main__ import self_test
        self_test()
