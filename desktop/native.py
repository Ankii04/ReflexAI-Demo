"""Win32 client rendering to BGRX bytes. No desktop-wide capture or input."""
import ctypes as C
from ctypes import wintypes as W
import struct
import zlib

def png(pixels, width, height):
    if len(pixels) != width*height*4:
        raise ValueError("Invalid bitmap")
    def chunk(tag,data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I", zlib.crc32(tag+data))
    rgb = bytearray(3*width*height)
    for j in range(3):
        rgb[j::3] = pixels[2-j::4]
    rows = b"".join(b"\0"+rgb[i:i+3*width] for i in range(0,len(rgb),3*width))
    return (b"\x89PNG\r\n\x1a\n"
            +chunk(b"IHDR",struct.pack(">IIBBBBB",width,height,8,2,0,0,0))
            +chunk(b"IDAT",zlib.compress(rows,1))+chunk(b"IEND",b""))

def bind(dll,name,out,*args):
    f = getattr(dll,name)
    f.restype, f.argtypes = out, args
    return f

class Win:
    def __init__(self):
        u,g = C.windll.user32, C.windll.gdi32
        H,I,U,P = W.HANDLE,C.c_int,C.c_uint,C.c_void_p
        self.get = bind(u,"GetDC",H,H)
        self.release = bind(u,"ReleaseDC",I,H,H)
        self.create = bind(g,"CreateCompatibleDC",H,H)
        self.bitmap = bind(g,"CreateCompatibleBitmap",H,H,I,I)
        self.choose = bind(g,"SelectObject",H,H,H)
        self.delete = bind(g,"DeleteObject",I,H)
        self.close = bind(g,"DeleteDC",I,H)
        self.render = bind(u,"PrintWindow",I,H,H,U)
        self.read = bind(g,"GetDIBits",I,H,H,U,U,P,P,U)
        self.fg = bind(u,"GetForegroundWindow",H)
        self.root = bind(u,"GetAncestor",H,H,U)
        self.key = bind(u,"GetAsyncKeyState",C.c_short,I)
        self.send = bind(u,"SendMessageW",C.c_ssize_t,H,U,W.WPARAM,W.LPARAM)
        self.process = bind(u,"GetWindowThreadProcessId",U,H,C.POINTER(U))

    def private(self, hwnd):
        import os
        pid = C.c_uint()
        self.process(hwnd,C.byref(pid))
        if pid.value != os.getpid():
            raise PermissionError("Only this process's canvas may be used")

    def capture(self, hwnd, width, height):
        self.private(hwnd)
        dc = self.get(hwnd)
        if not dc:
            raise OSError("No window DC")
        mem = bmp = old = None
        try:
            mem = self.create(dc)
            bmp = self.bitmap(dc,width,height)
            if not mem or not bmp:
                raise OSError("No bitmap")
            old = self.choose(mem,bmp)
            if not old:
                raise OSError("Client render failed")
            self.send(hwnd,0x318,mem,4)
            self.choose(mem,old)
            old = None
            info = struct.pack("<IiiHHIIiiII",40,width,-height,1,32,0,0,0,0,0,0)
            buf = C.create_string_buffer(width*height*4)
            if self.read(mem,bmp,0,height,buf,info,0) != height:
                raise OSError("Incomplete capture")
            return buf.raw
        finally:
            if old:
                self.choose(mem,old)
            if bmp:
                self.delete(bmp)
            if mem:
                self.close(mem)
            self.release(hwnd,dc)

    def active(self,hwnd):
        return self.fg() == self.root(hwnd,2)

    def click(self,hwnd,x,y):
        self.private(hwnd)
        if not self.active(hwnd):
            raise PermissionError("Focus changed")
        point = x | (y << 16)
        self.send(hwnd,0x201,1,point)
        self.send(hwnd,0x202,0,point)

