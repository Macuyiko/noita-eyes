from hold2 import *
import inspect
src=inspect.getsource(solve).replace("if mode=='schedule':","if mode=='schedule' or (mode=='four' and k in ('W1','E2','W4','E4')) or (mode=='two' and k in ('W1','E2')):")
exec(src)
if __name__=='__main__':
    import sys
    for mode in sys.argv[2:]:solve(int(sys.argv[1]),mode,25)
