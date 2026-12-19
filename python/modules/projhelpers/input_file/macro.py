from projhelpers.debug import verbose_print, fatal 
from typing import NamedTuple, Any

all_macros : dict[str,"Macro" ]= dict()

class Macro( NamedTuple ):
    """
    For Makefiles we often use a "macro". # cspell: ignore: Makefiles
    a Macro is defined as follows:
        @MACROBEGIN(name)@  # cspell: ignore: MACROBEGIN
        ... numerous lines of text ...
        @MACROEND(name)@.   # cspell: ignore: MACROEND
    This is that captured data.
    """
    macro_name : str
    filename : str
    lineno : int
    lines : list[str]

def all_macro_items():
    return all_macros.items()

def macro_exists( name : str ) -> bool:
    return (name in all_macros)

def get_macro(name: str) -> Macro:
    """
    Lookup and get this macro by name.
    If it does not exist, it raises a KeyError
    """
    return all_macros[name]

def remember_macro( name: str, fn : str, ln :int , lines : list[str] ):
    if name in all_macros:
        old = all_macros[name]
    else:
        old = None
    if old is None:
        tmp = Macro(macro_name=name, filename=fn, lineno=ln, lines=lines[:])
        all_macros[name] = tmp
        return
    verbose_print(0, "%s:%d: ERROR: Duplicate macro named: %s" % (fn, ln, name))
    verbose_print(0, "%s:%d: ERROR: Old definition here" % (old.filename, old.lineno))
    fatal("Sorry, cannot continue")


