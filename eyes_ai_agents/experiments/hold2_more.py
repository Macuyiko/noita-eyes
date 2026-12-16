from hold2_range import *
import inspect
exec(inspect.getsource(attempt).replace('180000','700000').replace('hold2_range_','hold2_more_'))
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=6)as ex:list(ex.map(attempt,[46,47,48,62,66,70]))
