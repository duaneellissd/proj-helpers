#
# This module exists to solve circular imports.
# While some may say circular imports indicate a pour structure.
# I think they are wrong.
# 
# Because: I have a few core modules, Debug, which uses "variables"
#          So it must import the Variables module.
#
#          And - variables wants to use Debug for logging purposes
#
#          AND - I want a a Singleton Variable and singleton Debug module.
#
# The solution that works for me is this:
#    Step 1 - Each thing that wants to be a singleton calls:  provide_THING()
#    
#    Step 2 - That function remembers THING in a global.
#
#    Step 3 - When other things need that global singleton - they call a get_THING.
#             which returns the SINGLETON for that THING.
#
from typing import TYPE_CHECKING

# our Global/Singletons.
_g_vars = None
_g_dbg_out = None

# cspell: ignore projhelpers

if TYPE_CHECKING:
    # at least PYTHON TYPING has a means to solve circular imports!
    from projhelpers.variables import Variables
    from projhelpers.debug import DebugOutput

def set_unit_test_mode( enabled : bool ):
    """
    In unit tests, we want to capture verbose_print() and friends.
    Turns on capture ONLY for unit test mode.
    """
    assert( _g_dbg_out is not None )
    _g_dbg_out.set_unit_test_mode( enabled )


def provide_debug_output( thing : "DebugOutput" ):
    global _g_dbg_out
    if _g_dbg_out is None:
        _g_dbg_out = thing

def get_debug_output() -> "DebugOutput":
    assert _g_dbg_out is not None
    return _g_dbg_out


def provide_global_vars( thing : "Variables" ):
    global _g_vars
    if _g_vars is None:
        _g_vars = thing


def get_global_vars( ) -> "Variables":
    assert( _g_vars is not None )
    return _g_vars
