import ctypes, sys
lib=ctypes.CDLL('libngspice.so.0')
CB=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_void_p)
EXIT=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.c_int,ctypes.c_bool,ctypes.c_bool,ctypes.c_int,ctypes.c_void_p)
@CB
def out(s,n,p):
    print(s.decode(errors='replace'));return 0
@CB
def stat(s,n,p):return 0
@EXIT
def ex(a,b,c,d,e):return 0
lib.ngSpice_Init.argtypes=[CB,CB,EXIT,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p]
lib.ngSpice_Init(out,stat,ex,None,None,None,None)
lib.ngSpice_Command.argtypes=[ctypes.c_char_p]
for cmd in sys.argv[1:]:
    ret=lib.ngSpice_Command(cmd.encode())
    if ret: raise SystemExit(ret)
