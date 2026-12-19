import re
import socket
import sys
import getpass
import os
import time
from typing import Callable, Any

from os import stat_result

from projhelpers.globals import provide_global_vars
from projhelpers.debug import DebugHelper

__ALL__ = ['Variables', 'get_global_vars',
    "VarError", "VarSyntaxError", "Var_UndefinedFunc", "Var_UndefinedVar",
    "Var_RecursionError", "Var_DuplicateError"]

def my_extension(s: str):
    parts = os.path.splitext(s)
    return parts[1]


def no_extension(s: str):
    parts = os.path.splitext(s)
    return parts[0]


def stat_st_mtime(fn: str) -> str:
    stat_value = os.stat(fn)
    return str(stat_value.st_mtime)


def stat_st_size(fn: str) ->str:
    stat_value : stat_result = os.stat(fn)
    return str(stat_value.st_size)

# I wish I know how to fix this in pylance.
# I have given up and disabled the warning.
# the key is a string.
# the value is tuple.
#   Tuple[0] is a callable that (A) takes a string and returns a string.
#   Tuple[1] is is for now an "s" which means the function expects a string.
#            s,s means it takes 2 strings.

func_table : dict[ str, tuple[Callable[ ...,str | bool ],str] ] = {} # pyright: ignore[reportUnknownVariableType]
# I have tried really hard to get PYLANCE to S.T.F.U.
# But I have failed.. this is an abominable mess.
# and if i sneeze on it - or look at it funny it turns red.
# I do not like this but i value pylance telling me when I am wrong.
func_table['str.upper'] = (str.upper, "s")
func_table["str.lower"] =  (str.lower, "s")
def my_endswith( s1 : str, s2 : str ) -> str:
    return str( s1.endswith(s2 ) )
func_table["str.endswith"] =  (my_endswith, "s,s")
def my_startswith( s1 : str, s2 : str ) -> str:
    return str( s1.startswith(s2) )

func_table["str.startswith"] =  (str.startswith, "s")
def my_find( s1 : str, s2 : str ):
    return str( s1.find(s2) )
func_table["str.find"] =  (my_find, "s")
func_table["str.isalpha"] =  (str.isalpha, "s")
func_table["str.isalnum"] =  (str.isalnum, "s")
func_table["str.isascii"] =  (str.isascii, "s")
func_table["str.isdecimal"] =  (str.isdecimal, "s")
def my_isdigit( s : str ) -> str:
    return str( str.isdigit(s) )
func_table["str.isdigit"] =  (str.isdigit, "s")
func_table["str.islower"] =  (str.islower, "s")
func_table["str.isupper"] =  (str.isupper, "s")
func_table["str.join"] =  (str.join, "s,l")
func_table["str.lstrip"] =  (str.lstrip, "s")
func_table["str.rstrip"] =  (str.rstrip, "s")
func_table["str.strip"] =  (str.strip, "s")
func_table["str.removeprefix"] =  (str.removeprefix, "s,s")
func_table["str.removesuffix"] =  (str.removesuffix, "s,s")
func_table["str.replace"] =  (str.replace, "s,s")
# for some reason: "str.len" will not work here
# so I create a little wrapper.
def _my_strlen( s : str ) -> str:
    return str(len(s))
func_table["str.len"] = (_my_strlen, "s")
func_table["os.getcwd"] = (os.getcwd, "")
def my_abspath( s : str ) -> str:
    return str( os.path.abspath(s) )
func_table["os.path.abspath"] = (my_abspath, "s")
func_table["os.path.join"] = (os.path.join, "*")
def my_dirname( s : str ) -> str:
    return str( os.path.dirname(s) )
func_table["os.path.dirname"] = (my_dirname, "s")
def my_basename( s : str ) -> str:
    return str( os.path.basename(s) )
func_table["os.path.basename"] = (my_basename, "s")
def my_get_size( s : str ) -> str:
    return str( os.path.getsize(s) )
func_table["os.path.getsize"] = (my_get_size, "s")
func_table["os.path.isdir"] = (os.path.isdir, "s")
def my_normcase( s : str ) -> str:
    return os.path.normcase( s )
func_table["os.path.normcase"] = (my_normcase, "s")
def my_normpath( s : str ) -> str:
    return os.path.normpath(s)
func_table["os.path.normpath"] = (my_normpath, "s")
def my_realpath(s: str)->str:
    return os.path.realpath(s)
func_table["os.path.realpath"] = (my_realpath, "s")
func_table["pathtool.extension"] = (my_extension, "s") #cspell: ignore: pathtool
func_table["pathtool.no_extension"] = (no_extension, "s")
func_table["stat.st_mtime"] =  (stat_st_mtime, "s")
func_table["stat.st_size"] = (stat_st_size, "s")



class VarError(Exception):
    '''
    A common Exception for all VAR errors.
    (so you can catch one, not many errors)
    '''
    SYNTAX = 1
    UNDEF_FUNC = 2
    UNDEF_VAR = 3
    RECURSION = 4
    DUPLICATE = 5

    def __init__(self, type_code: int, msg: str, history: list[str]):
        m = [msg]
        n : int = 0
        h : str = ""
        for n , h in enumerate(history):
            m.append("%d) %s" % (n, h))
        m = '\n'.join(m)
        Exception.__init__(self, m)
        self.msg = m
        self.history : list[str] = history
        self.type_code : int = type_code


class Var_SyntaxError(VarError):
    '''
    Raised when we find an obvious syntax error.
    '''

    def __init__(self, history: list[str], text: str):
        VarError.__init__(self, VarError.SYNTAX, "Syntax error: %s" % text, history)
        self.text = text


class Var_UndefinedFunc(VarError):
    '''
    Raised when an undefined variable function is called.
    '''

    def __init__(self, name: str, history: list[str]):
        VarError.__init__(self, VarError.UNDEF_FUNC, "undefined function: %s" % name, history)
        self.name = name


class Var_UndefinedVar(VarError):
    '''
    Raised when an undefined variable is referenced
    '''

    def __init__(self, name: str, history: list[str]):
        VarError.__init__(self, VarError.UNDEF_VAR, "ERROR undefined var: %s" % name, history)
        self.name = name


class Var_RecursionError(VarError):
    '''
    Raised when a variable is recursive
    example: ${A}->${B}->${A} endlessly.
    '''

    def __init__(self, history: list[str]):
        VarError.__init__(self, VarError.RECURSION, "Recursive stop %d tries" % len(history), history)


class Var_DuplicateError(VarError):
    '''
    Raised when defining a variable and it is a duplicate
    '''

    def __init__(self, new_name : str, old_name : str, history : list[str] ):
        # One day, the new/old will have "where defined" attribute.
        VarError.__init__(self, VarError.DUPLICATE,
                          "Duplicate variable: %s" % new_name, history)
        self.new_name = new_name
        self.old_name = old_name

# SIMPLE-MATCH:
#   Match <LHS> ${ CONTENT } <RHS>
#   Note: LHS or RHS might be empty.
_re_simple_var = re.compile(r'(?P<LHS>^.*)[$][{](?P<CONTENTS>.*)[}](?P<RHS>.*$)')
# Match a function call like: ${os.path.abspath(${OBJ_DIR})}
#   note that: ${OBJ_DIR} would be resolved first...
#   Then the function os.path.abspath() would be called.
_re_function_call = re.compile(r'^(?P<fname>[a-zA-Z_][A-Z0-9a-z_.]*)[(](?P<params>.*)[)]$')
# This matches a basic variable name, ie: ${OBJ_DIR}
# used to determine if we have a VARNAME or FUNCTION_CALL
_re_basic_name = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')

# These are variables we do not want the user to use.
# The KEY is the bad (not-desired) name, the value is error message
_bad_var_names = {
    "__file__" : "Do not use ${__file__}, use ${__FILE__} instead"
}

class _resolver(DebugHelper):
    '''
    This is the variable resolver.
    You don't use this directly, the Variable class uses this to resolve vars.
    Generally, the idea is to call: "_resolver.do_pass()" in a loop.
    '''

    def __init__(self, parent : "Variables", starting_text : str, vars: dict[str,str]):
        DebugHelper.__init__(self)
        self._parent = parent
        self._vars = vars
        self.history = [starting_text]

    def _do_replacement(self, lhs : str, value : str, rhs : str) -> tuple[bool,str]:

        result = lhs + value + rhs
        self.history.append(result)
        return (True, result)

    def _basic_var(self, lhs : str, varname : str, rhs : str):
        '''
        Once a basic variable is found, this does the replacement.
        '''
        if varname in _bad_var_names:
            self.fatal("Sorry: %s" % _bad_var_names[ varname ] )
        value = self._vars.get(varname, None)
        if value is None:
            e = Var_UndefinedVar(varname, self.history)
            self.fatal_or_raise(e)
        # make pylance shut up.
        value = str(value)
        result = self._do_replacement(lhs, value, rhs)
        return result

    def _get_params(self, fname: str, _f_entry: Any, param_text: str): # pyright: ignore[reportUnknownParameterType]
        '''
        Given the function table entry (a tuple)
        Where: fentry[0] = the function pointer # cspell: ignore fentry
        And:   fentry[1] = the parameter list, ie: 's', or 's,s'
        RETURN an LIST of parameters.

        TODAY: I am a lazy bastard, so we split on commas
        FUTURE: we might add quoted strings and fancy stuff
        '''
        
        assert( isinstance(_f_entry[1],str) )
        # Just split our params up simple style.
        if len(param_text) == 0:
            our_params = []
        else:
            our_params = param_text.split(',')

        # TODO:
        #    Determine what the actual implementation requires.
        #    For some detail, see:
        #        https://docs.python.org/3/library/inspect.html
        # The idea is some type of syntax checking..

        return our_params

    def _do_function_call(self, lhs : str, func_match : re.Match[str], rhs : str):
        '''
        This handles a function call, for example: ${str.upper(${A})}
        '''
        func_name = str(func_match['fname'])
        entry : tuple = func_table.get(func_name) # pyright: ignore
        if entry is None: # pyright: ignore
            raise Var_UndefinedFunc(func_name, self.history)
        params = str( func_match['params'] )
        param_list = self._get_params(func_name, entry, params) # pyright: ignore 
        func_ptr = entry[0]  # pyright: ignore[reportUnknownVariableType]
        result = func_ptr(*param_list)  # pyright: ignore[reportUnknownVariableType]
        if not isinstance(result, str):
            result = str(result)  # pyright: ignore[reportUnknownArgumentType]
        text = self._do_replacement(lhs, result, rhs)
        return text

    def do_pass(self, text : str ) -> tuple[bool,str]:
        '''
        this performs the simple and function type replacement.
        This does ONE and only ONE replacement.
        This function returns a tuple, (BOOL, Result)
        This function also tracks "history"
        where:
           Result is the current text string.
           BOOL is TRUE if a replacement was made (forward progress)
           BOOL is FALSE if no replacement was found (ie: done)
        '''
        # stop the recursive case where:  ${A}->${B}->${A} endlessly.
        if len(self.history) > 20:
            raise Var_RecursionError(self.history)
        lh_loc = 0
        rh_loc = len(text)
        done = False
        while not done:
            start = text.find("${", lh_loc)
            if start < 0:
                # No further progress can be made.
                return (False, text)
            # See if there is another further ahead, ie: ${${inside}}
            tmp = text.find("${", start + 2)
            if tmp >= 0:
                # There is another var so keep searching
                lh_loc = tmp  # +2 skips the opening ${
                continue
            done = True
            lh_loc = start
        # find the closing curly brace
        rh_loc = text.find('}', lh_loc)
        if rh_loc < 0:
            # Missing closing curly brace?
            raise Var_SyntaxError(self.history, text)
        lhs = text[0:lh_loc]  #
        # The +2 skips the opening ${
        varname = text[lh_loc + 2:rh_loc].strip()
        rhs = text[rh_loc + 1:]  # +1 skips the } close.
        if _re_basic_name.match(varname):
            return self._basic_var(lhs, varname, rhs)

        # If not a var, is this a function call?
        content = varname.strip()
        # FUTURE: support NESTED function calls??
        # ie:  ${os.path.abspath(os.path.join('dog','cat','frog'))}
        func_match = _re_function_call.match(content)
        if func_match is None:
            # otherwise it is a syntax error.
            raise Var_SyntaxError(self.history, text)
        # YES - then do the function call.
        return self._do_function_call(lhs, func_match, rhs)



class Variables(DebugHelper):
    '''
    This gives a crude "shell-like" text variables with some functions.
    Example:
        dog_name=Walter
        the text: "My Dog's name is ${dog_name}"
        when resolved, would be: "My Dog's name is Walter"
    '''

    def __init__(self):
        DebugHelper.__init__(self)
        self._vars : dict[str,str]= dict()
        self._once_vars : dict[str,str] = dict()

    def add_default_vars(self):
        self.add_variable( "CWD", os.getcwd() )
        self.add_variable( "HOSTNAME", socket.gethostname() )
        self.add_variable( "USER", getpass.getuser() )
        tmp = os.path.abspath(sys.argv[0])
        self.add_variable( "TOOL_ABS_PATH", tmp  )
        self.add_variable( "TOOL_DIR", os.path.dirname( tmp ) )
        self.add_variable( "UNIX_TIME", str(int(time.time())) )
        self.add_variable( "CTIME", time.strftime("%c", time.localtime()) )

    def reset(self):
        self._vars = dict()

    def items(self):
        return self._vars.items()

    def replace(self, name : str , value : str):
        '''
        Replace the definition of this var.
        '''
        if name in _bad_var_names:
            raise Exception("Bad variable '%s' ->%s" % (name,_bad_var_names[name]))
        assert( name not in self._once_vars )
        self._vars[name] = value

    def add_variable_once(self, name : str , value : str ):
        """
        There are some variables we want set once and only once.
        For example a ${TIME_NOW} variable contains the current time
        in seconds. As the tool runs, the current time changes.
        ie: 12:34:56 becomes 12:34:57...

        And some other module might - during its initialization process
        might choose to set the time again - we might not want that.

        Thus, if you call add_variable_once( "TIME_NOW", value )
        and something had already set the time you do not have
        that drifting clock problem.

        That is not always what we want.
        """
        if name in _bad_var_names:
            raise Exception("Bad variable '%s' ->%s" % (name,_bad_var_names[name]))
        if name in self._once_vars:
            # Ignore a second time.
            return
        # do not repeat.
        self._once_vars[name] = value
        # and set the value of the variable.
        if name not in self._vars:
            self._vars[name] = value

    def add_variable(self, name : str, value :str ) -> None:
        if name in self._vars:
            old = self._vars[name]
            raise Var_DuplicateError(name, old, [])
        self.replace(name, value)

    def resolve_all_vars(self):
        for n,v in self._vars.items():
            self.replace(n, self.resolve_vars(v))

    def add_dict(self, some_dict : dict[str,str]):
        """
        Given a dict of vars, ie: "name" : "value" add these.
        """
        for k, v in some_dict.items():
            self.add_variable(k, v)

    def resolve_vars(self, text : str ) -> str:
        '''
        Given text in the form: "hello ${planet}" perform var replacement.
        Also handles: "hello ${str.upper(${planet})}"
        '''
        tmp = _resolver(self, text, self._vars)
        progress = True
        while progress:
            (progress, text) = tmp.do_pass(text)
        return text
    def save_as_dict(self) -> dict[str,dict[str,str]]:
        """
        this is used when we are saving state to a file
        and need to preserve the vars and the OnceVars
        """
        result : dict[str,dict[str,str]] = dict()
        result['VARS'] = self._vars.copy()
        result['ONCE_VARS'] = self._once_vars.copy()
        return result
    def load_as_dict(self, data: dict[str,dict[str,str]]) -> None:
        """
        Used in reverse of "save_as_dict" above.
        """
        if 'VARS' not in data:
            self.fatal("Cannot load missing key: VARS")
        if 'ONCE_VARS' not in data:
            self.fatal("Cannot load missing key: ONCE_VARS")
        self._vars = data['VARS'].copy()
        self._once_vars = data['ONCE_VARS'].copy()

# This provides a single global set of ${VARS}

_done = False

if not _done:
    _done = True
    provide_global_vars( Variables() )
