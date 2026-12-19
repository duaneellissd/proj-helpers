# cspell: ignore: projhelpers
from projhelpers.globals import get_debug_output

    
def verbose_print( level : int, msg : str ):
    """
    If level == 0 then the print (log) the message
    If level <= DebugHelper.verbose  then print (log) the message
    Otherwise do not print the message
    """
    get_debug_output().verbose_print( level, msg )


