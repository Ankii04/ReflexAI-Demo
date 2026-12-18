"""A native Win32 target panel. Only this panel can be rendered or clicked."""
import ctypes as C
from ctypes import wintypes as W
import random
from .native import Win,bind

WIDTH, HEIGHT = 600, 224
LABELS = ("alpha","bravo","delta","echo","hotel","tango")
RECTS = [(10+i%3*196,10+i//3*106,196+i%3*196,108+i//3*106) for i in range(6)]

def hit(x,y):
    for index,(left,top,right,bottom) in enumerate(RECTS):
        if left+2 <= x < right-2 and top+2 <= y < bottom-2:
            return index
    raise ValueError("Point outside a button")

def patch(raw,index):
    left,top,right,bottom = RECTS[index]
    return b"".join(raw[(y*WIDTH+left)*4:(y*WIDTH+right)*4] for y in range(top,bottom))

def validate(old,new,x,y):
    index = hit(x,y)
    signature = patch(old,index)
    matches = [i for i in range(6) if patch(new,i)==signature]
    if len(matches)!=1:
        raise ValueError("Target missing or ambiguous")
    return matches[0]

def center(index):
    a,b,c,d = RECTS[index]
    return (a+c)//2,(b+d)//2

H,I,U,S,P = W.HANDLE,C.c_int,C.c_uint,C.c_wchar_p,C.c_void_p

class Window(Win):
    def __init__(self, title, hidden=False):
        super().__init__()
        u,g = C.windll.user32,C.windll.gdi32
        u.SetProcessDPIAware()
        proc = C.WINFUNCTYPE(C.c_ssize_t,H,U,W.WPARAM,W.LPARAM)
        class WC(C.Structure):
            _fields_=[("style",U),("proc",proc),("extra",I),("win",I),
                      ("inst",H),("icon",H),("cursor",H),("brush",H),("menu",S),("name",S)]
        self.default = bind(u,"DefWindowProcW",C.c_ssize_t,H,U,W.WPARAM,W.LPARAM)
        self.create_window = bind(u,"CreateWindowExW",H,U,S,S,U,I,I,I,I,H,H,H,P)
        self.fill = bind(u,"FillRect",I,H,P,H)
        self.brush = bind(g,"CreateSolidBrush",H,U)
        self.text = bind(u,"DrawTextW",I,H,S,I,P,U)
        self.ink = bind(g,"SetTextColor",U,H,U)
        self.bg = bind(g,"SetBkMode",I,H,I)
        self.begin = bind(u,"BeginPaint",H,H,P)
        self.end = bind(u,"EndPaint",I,H,P)
        self.update = bind(u,"InvalidateRect",I,H,P,I)
        self.destroy = bind(u,"DestroyWindow",I,H)
        self.set = bind(u,"SetWindowTextW",I,H,S)
        self.gettext = bind(u,"GetWindowTextW",I,H,S,I)
        self.visible = bind(u,"ShowWindow",I,H,I)
        self.dispatch = bind(u,"DispatchMessageW",C.c_ssize_t,P)
        self.peek = bind(u,"PeekMessageW",I,P,H,U,U,U)
        self.translate = bind(u,"TranslateMessage",I,P)
        self.labels = list(LABELS)
        random.shuffle(self.labels)
        self.selected = self.panel = self.main = None
        self.running = True
        self.events = []
        self.callback = proc(self.route)
        self.inst = bind(C.windll.kernel32,"GetModuleHandleW",H,S)(None)
        cursor = bind(u,"LoadCursorW",H,H,P)(None,32512)
        self.name = "Reflex"+str(id(self))
        wc = WC(0,self.callback,0,0,self.inst,None,cursor,6,None,self.name)
        if not bind(u,"RegisterClassW",U,P)(C.byref(wc)):
            raise C.WinError()
        self.main = self.create_window(0,self.name,title,0x00CA0000,80,80,658,505,None,None,self.inst,None)
        if not self.main:
            raise C.WinError()
        self.child("STATIC","Private capture  /  Say or enter click alpha, shuffle, type hello or stop.",18,16,610,24)
        self.panel = self.child(self.name,"",18,46,WIDTH,HEIGHT)
        self.entry = self.child("EDIT","click alpha",18,286,324,28,0,0x00800080)
        self.child("BUTTON","Run",350,284,70,32,1)
        self.child("BUTTON","Shuffle",426,284,84,32,2)
        self.child("BUTTON","STOP (F8)",516,284,102,32,3)
        self.child("STATIC","Private scratchpad",18,330,170,24)
        self.pad = self.child("EDIT","",180,328,438,26,0,0x00800880)
        self.status = self.child("STATIC","Ready",18,370,600,76)
        if not hidden:
            self.visible(self.main,5)

    def child(self,label,title,x,y,w,h,num=0,style=0):
        handle = self.create_window(0,label,title,0x50000000|style,x,y,w,h,self.main,num,self.inst,None)
        if not handle:
            raise C.WinError()
        return handle

    def value(self,hwnd):
        buf = C.create_unicode_buffer(256)
        self.gettext(hwnd,buf,len(buf))
        return buf.value

    def paint(self,dc):
        self.bg(dc,1)
        self.ink(dc,0xFFFFFF)
        for i,coords in enumerate([(0,0,WIDTH,HEIGHT)]+RECTS,-1):
            rect = W.RECT(*coords)
            brush = self.brush(0x22170f if i==-1 else 0x667b00 if self.selected==i else 0x51372a)
            self.fill(dc,C.byref(rect),brush)
            self.delete(brush)
            if i>=0:
                self.text(dc,self.labels[i].upper(),-1,C.byref(rect),0x25)

    def route(self,hwnd,msg,w,l):
        if hwnd==self.panel:
            if msg==15:
                ps = C.create_string_buffer(128)
                dc = self.begin(hwnd,ps)
                self.paint(dc)
                self.end(hwnd,ps)
                return 0
            if msg==0x318:
                self.paint(w)
                return 0
            if msg==0x202:
                try:
                    self.selected = hit(l&65535,(l>>16)&65535)
                    self.update(hwnd,None,False)
                except ValueError:
                    pass
                return 0
        if hwnd==self.main:
            if msg==0x111 and w in (1,2,3):
                self.events.append({1:self.value(self.entry),2:"shuffle",3:"stop"}[w])
                return 0
            if msg==16:
                self.running=False
                return 0
        return self.default(hwnd,msg,w,l)

    def pump(self):
        msg = W.MSG()
        for _ in range(80):
            if not self.peek(C.byref(msg),None,0,0,1):
                break
            if msg.message==256 and msg.wParam==13 and msg.hWnd==self.entry:
                self.events.append(self.value(self.entry))
            else:
                self.translate(C.byref(msg))
                self.dispatch(C.byref(msg))

    def shuffle(self):
        random.shuffle(self.labels)
        self.selected=None
        self.update(self.panel,None,False)

    def frame(self):
        return self.capture(self.panel,WIDTH,HEIGHT)
