
__all__ = ["DebugOutput", 
           "DebugHelper", 
           "set_unit_test_mode", 
           "OurDebugException", 
           "verbose_print", 
           "fatal" 
           ]

# cspell: ignore: debughelper
from .debughelper import DebugOutput 
from .debughelper import DebugHelper 
from .debughelper import set_unit_test_mode
from .debughelper import OurDebugException

# cspell: ignore: verboseprint
from .verboseprint import verbose_print


def fatal( msg : str ):
    verbose_print( 0, msg )
    import sys
    sys.exit(1)