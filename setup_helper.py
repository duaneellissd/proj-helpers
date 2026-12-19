"""
This is a helper python script that can assume nothing.
Other then the following:

1) We do not know if we are running Python 2 or 3.
2) We want Python 3.10 or better.
3) We do know if our variables we disire are set or not.
4) The JOB Of this script is to do the complete toplevel project setup.
5) In the bad 2.7 or < 310 case we shall not produce python vomit
"""
# DO NOT import more then these four modules.
import os
import sys
import shutil
import platform
import re
from abc import ABC, abstractmethod

print(os.environ['PROJ_HELPER_DIR'])

PYTHON_MIN_VERSION=310
#----------------------------------------
# WHY NOT? We want this file to "reasonably" work with old pythons.
#
# EXAMPLE:
#
#   If the user is running a REALLY old version of python (ie: 2.7)
#   Then we want this script to DIE with "human friendly" error message
#   We do not want: "python vomit" ever.
#   Python Vomit might be the pythonic way of doing things
#   BUT Python Vomit is a bad thing for a noobie human to deal with.
#
# Thus we have these two rules:
#--------------------------------------------------
# RULE: Python2.7 shall be able to PARSE the ENTIRE file without error.
#                 PARSE means PARSE only.
#                 PARSE does not mean EXECUTE the entire file.
#
# RULE: Python2.7 shall be able to begin executing this file
#                 BUT the checks below discover Python <= PYTHON_MIN_VERSION
#
# RULE: Nice to have, an earlier version of python?
#       I choose Python2.7 as a line in the sand to draw this line.
#
# RULE: if <= PYTHON_MIN_VERSION then error messages shall be printed.
#
# RULE: All error messages shall not be PYTHON VOMIT.
#       PYTHON VOMIT is defined as a crash, a exception back trace, etc.
#
# RULE: Python(PYTHON_MIN_VERSION) or better can exist under these rules:
#       Rule #1 - the above rules work.
#       Rule #2 - Python(PYTHON_MIN_VERSION) things can exist only AFTER
#                 the point of DEMARCATION.
#--------------------------------------------------

#==================================================
THIS_FILE=os.path.abspath( __file__ )
THIS_DIR=os.path.dirname( THIS_FILE )

#==================================================
# We will export these vars upon success (write them to the .env file)
exported_vars : dict[str,str] = dict()

#==================================================
# If "--force" is in the command line, then enable FORCE mode
tmp_found = False
for tmp in sys.argv:
    if tmp in ('--force', '-force'):
        tmp_found=True
FORCE = tmp_found

def which_exe( VAR_NAME : str, exe_name : str ):
    # if user has provided a fixed value to use, then that is our answer.
    if VAR_NAME in os.environ:
        tmp = os.environ[VAR_NAME]
        print("%s=%s" % (VAR_NAME,tmp))
        return tmp
    # otherwise we search.
    # Ok formal which with extensions.
    extensions = []
    if platform.system() == 'Windows':
        extensions = [ '.bat', '.ps1', '.exe' ]
    else:
        extensions = [ ' ' ] # This is a dummy it is stripped below.
    path=os.environ.get('PATH')
    assert( path is not None )
    for this_dir in path.split(os.pathsep):
        tmp = os.path.join( this_dir, exe_name )
        for ext in extensions:
            tmp = tmp + ext
            tmp = tmp.strip()
            if os.path.isfile( tmp ):
                print("%s=%s" % (VAR_NAME,tmp))
                return tmp
    print("%s=not-found" % VAR_NAME )
    return None

tmp = which_exe( "PROJ_VSCODE_EXE", 'code' )
if tmp is None:
    print("VSCODE not found, it will be disabled")
    print("Set the variable PROJ_VSCODE_EXE to override this")
PROJ_VSCODE_EXE = tmp
assert( tmp is not None )
exported_vars['PROJ_VSCODE_EXE'] = tmp

tmp = which_exe("PROJ_PYCHARM_EXE", 'pycharm' )
if tmp is None:
    print("PYCHARM not found, it will be disabled")
    print("Set the variable PROJ_PYCHARM_EXE to override this")
    #========================================
    # On my MAC it is: /Applications/PyCharm.app/Contents/MacOS/pycharm
    #========================================
else:
    exported_vars['PROJ_PYCHARM_EXE'] = tmp


#==================================================
# This is more of a windows issue, sometimes things are in "C:\Program Files"
# and that means they must be quoted, but other times we need them without quote
def remove_quotes( name : str, s : str | None) -> str | None:
    """
    If the string is quoted, remove the quotes.
    Also verify there no inconsistent quotes

    Also see: add_quotes()
    """
    if s is None:
        return None
    msg : list[str] = []
    msg.append("name: %s->%s" % (name,s))
    # We do not accept single quotes.
    if "'" in s:
        msg.append("single quotes are not supported")
    # How many double quotes exist?
    n = s.count('"')
    # no quotes, yea! done.
    if( n == 0 ):
        return s
    if n != 2:
        msg.append("invalid double quotes(1)")
    else:
        # n=2
        # Quotes must be the first and last
        if (s[0] != '"') or (s[-1] != '"'):
            msg.append("invalid double quotes(2)")
        else:
            # Remove the quotes
            s = s[1:-1]
            return s
    # Ok we are dead.
    fatal(msg)
    return s


def add_quotes( name : str, s : str ):
    """
    parameter s is a path name that might contain a space
    If it is already wrapped with a quote - leave it as is.
    If not wrapped, then wrap it

    Also see: remove_quotes()
    """
    assert( len(s) > 0 )
    # remove any quotes that may exist
    # This also checks inconsistent quotes.
    tmp = remove_quotes(name,s)
    assert( tmp is not None )
    s = tmp
    msg : list[str] =[]
    msg.append("%s -> %s" % (name,s) )
    if ' ' in s:
        s = '"%s"' % s
    return s


#==================================================
def my_print( msg : str | list[str] ):
    """
    This exists so that it works under Python2 and Python3
    """
    if isinstance( msg, list ):
        msg = "\n".join( msg )
    sys.stdout.write( msg )
    if not msg.endswith('\n'):
        sys.stdout.write('\n')
    sys.stdout.flush()

#==================================================
# We do it this way so we work with python2 and python3.
def fatal( msg : str | list[str] ):
    """
    We are going to die here.
    """
    my_print( msg )
    my_print("The script with the error is: %s" % THIS_FILE )
    sys.exit(1)

#==================================================
# if we have an active virtual environment then die now
VIRTUAL_ENV=remove_quotes("VIRTUAL_ENV", os.environ.get('VIRTUAL_ENV'))
if VIRTUAL_ENV is not None:
    msg : list[str] = []
    msg.append("A VIRTUAL_ENV is active")
    msg.append("The VIRTUAL_ENV=%s" % VIRTUAL_ENV )
    msg.append("Please do not activate and run this script")
    fatal(msg)

#==================================================
# We require this VAR to be predefined
# It should have been set by the top level setup.sh (or setup.bat) script.
tmp = os.environ.get('PROJ_ROOT_DIR')
if tmp is None:
    fatal("PROJ_ROOT_DIR is not set, it is required")
tmp = remove_quotes( 'PROJ_ROOT_DIR', tmp )
# str() is not required, but to shut up pylance we use str() here.
PROJ_ROOT_DIR : str = str(tmp)

# We'll need this later
exported_vars['PROJ_ROOT_DIR']=PROJ_ROOT_DIR

#==================================================
# get the PYTHON version.
v = (sys.version_info[0]*100) + sys.version_info[1]
# Is it ok?
if v < PYTHON_MIN_VERSION:
    msg = []
    msg.append( "This is python: %s" % sys.version )
    msg.append( "python.exe = %s" % sys.executable )
    msg.append( "We require Python 3.10" )
    msg.append( "Sorry.")
    fatal( msg )

#==================================================
# At this point, we know we are running Python 3.10.
#==================================================

#==================================================
# verify that THIS_FILE is under/within the PROJ_ROOT_DIR
# This file must be under the PROJ_ROOT_DIR.
# If not - then die a horrible death.
if not THIS_FILE.startswith( PROJ_ROOT_DIR ):
    msg=[]
    msg.append("PROJ_ROOT_DIR=%s" % PROJ_ROOT_DIR )
    msg.append("    THIS_FILE=%s" % THIS_FILE )
    msg.append("Why is THIS_FILE not within PROJ_ROOT_DIR?")
    fatal(msg)

#==================================================
# where is our .env files?
PROJ_ENV_FILE : str = os.path.join( PROJ_ROOT_DIR, ".env" )

#==================================================
# Where is or should our PROJ_VENV_DIR be located?
PROJ_VENV_DIR=os.path.join( PROJ_ROOT_DIR, '.venv' )
os.environ['PROJ_VENV_DIR'] = PROJ_VENV_DIR
exported_vars['PROJ_VENV_DIR']=PROJ_VENV_DIR


#==================================================
# Where is this directory located?
# PROJ_HELPER_DIR is where this file is located.
PROJ_HELPER_DIR=os.path.dirname(os.path.realpath(__file__))
exported_vars['PROJ_HELPER_DIR']=PROJ_HELPER_DIR

#==================================================
# We must have a PROJ_PYTHON_EXE defined.
tmp = os.environ.get( 'PROJ_PYTHON_EXE' )
if tmp is None:
    fatal("Env variable: PROJ_PYTHON_EXE is not defined it is required\n")
tmp = remove_quotes( 'PROJ_PYTHON_EXE', tmp )
assert( tmp is not None )
non_const_PROJ_PYTHON_EXE=os.path.abspath( tmp  )
# Make sure we are using exactly that python not something else
tmp=sys.executable
# And we should be running that exact copy of python
if non_const_PROJ_PYTHON_EXE.lower() != tmp.lower():
    # the above .lower() things is to solve windows bullshit: c:\ is not C:\
    msg=[]
    msg.append("PROJ_PYTHON_EXE: %s" % non_const_PROJ_PYTHON_EXE)
    msg.append("         actual: %s" % tmp )
    msg.append("These must match")
    fatal(msg)
exported_vars['PROJ_PYTHON_EXE']= non_const_PROJ_PYTHON_EXE

#==================================================
# do we have a PYTHON PATH yet?
tmp=os.environ.get('PYTHONPATH')
if tmp is None:
    old_PYTHONPATH = []
else:
    # if it is outside quoted
    # ie: PYTHONPATH="this;that;dir1;dir2"

    # remove outside quotes.
    if (tmp[0]== '"') and (tmp[-1] == '"'):
        tmp = tmp[1:-1]

    # There may be "inside quoted items too"
    # ie: PYTHONPATH=this;"that";"dir1";dir2

    # this is harder to do.
    old_PYTHONPATH : list[str] =[]
    for this_entry in tmp.split(os.pathsep):
        s = remove_quotes( "PYTHONPATH", this_entry )
        assert(s is not None)
        old_PYTHONPATH.append( s )
# ok now create the new Python path.
PYTHONPATH : list[str] =[]
for tmp in old_PYTHONPATH:
    # skip the system install directories.
    if tmp.startswith( sys.base_exec_prefix ):
        continue
    # Ok we add this one.
    PYTHONPATH.append(tmp)

#==================================================
# Our "private uninstalled modules" are located here.
tmp = os.path.join( PROJ_HELPER_DIR, 'python', 'modules' )

# is it already in the PYTHONPATH, then remove it.
if tmp in PYTHONPATH:
    PYTHONPATH.remove( tmp )
# and always add our modules dir to the front of the list.
PYTHONPATH.insert( 0, tmp )
tmp = os.pathsep.join(PYTHONPATH)
tmp = add_quotes('PYTHONPATH', tmp)
os.environ['PYTHONPATH'] = tmp
exported_vars['PYTHONPATH'] = tmp

def execute_this( chdir : str, cmdline_args : list[str] ):
    if platform.system() == 'Windows':
        cmdline_args.insert(0,"/c")
        cmdline_args.insert(0,"cmd.exe")
    # We do not need to add a cmd.exe on other platforms.
    cmdline_str = " ".join( cmdline_args )
    pop_dir = os.getcwd()
    print("cd %s" % chdir )
    os.chdir( chdir )
    print("%s" % cmdline_str )
    r = os.system( cmdline_str ) # pyright: ignore[reportDeprecated]
    print("cd %s" % pop_dir )
    os.chdir( pop_dir )
    if r != 0:
        msg : list[str] = []
        msg.append("command failed with exit code: %d" % r )
        msg.append("cd %s" % chdir )
        msg.append( cmdline_str )
        msg.append("The above failed")
        fatal(msg)
    print("Success")

#==================================================
# Rewrite the ${PROJ_ROOT_DIR}/.env file.
#==================================================


#==================================================
# create the .env output file.

re_at_name_at=re.compile(r'.*[@][A-Za-z_][A-Za-z0-9_]*[@].*$')

class BaseFormatter( ABC ):
    """
    This is the base formatter for all .env files we create
    """
    def __init__( self, input_filename : str, output_filename : str ):
        ABC.__init__(self)
        assert( isinstance( input_filename, str ))
        self.input_filename = input_filename
        self.output_filename = output_filename
        self.input_lines : list[str] = []
        self.lineno : int = 0
        self.output_lines : list[str] = []

    @abstractmethod
    def add_blankline( self ) -> None:
        """
        Add a blank line to the output env file.
        """
        assert(False) ; #abstract method was called

    @abstractmethod
    def add_comment( self, text : str ) -> None:
        """
        Add a comment to the output env file.
        """
        assert(False) ; #abstract method was called

    @abstractmethod
    def add_variable( self, name : str, value : str ) -> None:
        """
        Add a env var to the output env file.
        """
        assert(False) ; #abstract method was called

    def read_input( self ):
        """
        Generally this reads the PROJ_ENV_EXAMPLE_FILE.
        Which is UNIX shell like file with
        hash comments
        and name=value lines.
        """
        # read the .env.example file.
        print("%s: Reading..." % self.input_filename)
        with open( self.input_filename, "rt") as f:
            self.input_lines = f.readlines()

    def transform_file(self):
        """
        This does all the transform steps from .env.example to .env
        """
        self.read_input()
        self.generate_output_lines()
        self.write_output()

    def parse_name_value( self, text : str ) -> tuple[str,str]:
        """
        the env file contains exactly:
           Blank lines
           HASH comment lines
           Or exactly NAME=VALUE lines
        here we are parsing the NAME=VALUE text
        """
        parts = text.split('=',1)
        if len(parts) != 2:
            print("Input: %s" % text )
            fatal("%s:%d: Syntax error expected NAME=VALUE" % (self.input_filename, self.lineno))
        name = parts[0].strip()
        value = parts[1].strip()
        # mark this NAME as done.
        return (name,value)

    def do_replacements( self, text : str ):
        """
        scan VALUE for @REPLACEMENTS@
        replace @FOO@ with the value of FOO.
        Try to replace all exported vars.
        """
        global exported_vars
        for name, value in exported_vars.items():
            # given FOO, create @FOO@
            tmp = '@' + name + '@'
            if tmp not in text:
                # @FOO@ is not found, so try next variable.
                continue

            # @FOO@ is present in this_value so replace it.
            assert( isinstance( value, str ) )
            text = text.replace( tmp, value )
        # make certain we did not miss one
        if re_at_name_at.match( text ):
            print("text is: %s" % text)
            fatal("%s:%d: text does not resolve, @name@ remains" % (self.input_filename, self.lineno) )

        return text


    def generate_output_lines( self ):
        """
        Transform the input_lines to the output_lines
        """
        # for every line in the example file
        for self.lineno,text in enumerate(self.input_lines):
            text = text.strip()
            # ignore blank lines and comment lines
            if len(text)== 0:
                self.add_blankline()
                continue
            # We also support comments
            if text[0] == '#':
                self.add_comment( text[1:] )
                continue
            # ALL other lines must be in the form NAME=VALUE
            name,value = self.parse_name_value( text )
            pass_counter = 0
            done = False
            # so it does not match add some text
            # This loop exists to handle the case of @FOO_@BAR@@
            # we will replace @BAR@ first, which might become @FOO_xxx@
            # then we will replace what ever @FOO_xxx@ is.
            while not done:
                pass_counter = pass_counter + 1
                if pass_counter > 20:
                    fatal("%s:%d: Endless loop detected" % (self.input_filename, self.lineno) )
                # do all replacements on the line.
                value = self.do_replacements(value)
                if re_at_name_at.match( value ):
                    done = False
                else:
                    done = True 
            # Ok we now output the converted and resolved variable.
            self.add_variable( name, value )

    def write_output( self ):
        """
        This writes the output_lines to the ".env" NEW file
        """
        global FORCE
        if FORCE:
            if os.path.isfile( self.output_filename ):
                print("%s: Removing old" % self.output_filename)
                os.unlink( self.output_filename )
        if os.path.isfile( self.output_filename ):
            print("%s: Exists, skip overwriting file" % self.output_filename)
        else:
            # Overwrite
            print("%s: Writing..." % self.output_filename )
            with open( self.output_filename, "wt" ) as f:
                for tmp in self.output_lines:
                    f.write("%s\n" % tmp )


class BatFormatter( BaseFormatter ):
    # Traditional MS-DOS/Windows BATCH files output
    def __init__( self, input_filename : str , output_filename : str ):
        BaseFormatter.__init__( self, input_filename, output_filename )

    def add_comment( self, text : str ) -> None:
        self.output_lines.append("REM %s" % text)

    def add_blankline(self) -> None:
        self.output_lines.append("")

    def add_variable( self, name : str, value : str ) -> None:
        tmp = remove_quotes(name, value)
        assert( tmp is not None )
        value = add_quotes(name,tmp)
        self.output_lines.append( "set %s=%s" % (name, value ))

class BashFormatter( BaseFormatter ):
    # Unix style SHELL script output.
    def __init__( self, input_filename : str, output_filename : str ):
        BaseFormatter.__init__( self, input_filename, output_filename )

    def add_comment( self, text : str) -> None:
        self.output_lines.append( "# %s" % text )

    def add_variable( self, name : str, value : str ):
        tmp = remove_quotes(name,value)
        assert( tmp is not None )
        value = add_quotes(name,value)
        # We do not say: "export" here.. that is the .env standard.
        # if you need these exported, then do this in your bash script
        #   set -a
        #   source FILENAME
        #   set +a
        self.output_lines.append( "%s=%s" % (name, value ))

    def add_blankline(self) -> None:
        self.output_lines.append("")
class Ps1Formatter( BaseFormatter ):
    # Windows PowerShell output.
    def __init__( self, input_filename : str, output_filename : str ):
        BaseFormatter.__init__( self, input_filename, output_filename)

    def add_blankline( self ):
        self.output_lines.append("")

    def add_comment( self, text : str ):
        # Powershell uses '#' as comments.
        self.output_lines.append("# %s" % text )

    def add_variable( self, name : str , value : str ):
        tmp = remove_quotes(name,value)
        assert(tmp is not None)
        # power shell requires quotes around all variables.
        value = tmp
        if '"' in tmp:
            print("%s:%d: result: %s" % (self.input_filename,self.lineno, value ))
            fatal("%s:%d: extra quotes?" % (self.input_filename, self.lineno))
        self.output_lines.append("Remove-Item env:%s" % name)
        self.output_lines.append('$env:%s="%s"' % (name,value) )


if FORCE:
    if os.path.isfile( PROJ_ENV_FILE ):
        print("FORCE: remove %s" % PROJ_ENV_FILE )
        os.unlink( PROJ_ENV_FILE )

if os.path.isfile( PROJ_ENV_FILE ):
    # We do not want to overwrite a hand crafted env file.
    print("%s: Exists - Skipping" % PROJ_ENV_FILE )
else:
    # RULE - we read the ".env.example" - and replace things.
    #        we look for @NAME@ and replace things.
    PROJ_ENV_EXAMPLE_FILE = os.path.join( PROJ_ROOT_DIR, ".env.example" )
    if not os.path.isfile(PROJ_ENV_EXAMPLE_FILE):
        fatal("%s: Missing file" % PROJ_ENV_EXAMPLE_FILE )

    tmp = BatFormatter( PROJ_ENV_EXAMPLE_FILE, PROJ_ENV_FILE + ".bat" )
    tmp.transform_file()
    tmp = Ps1Formatter( PROJ_ENV_EXAMPLE_FILE, PROJ_ENV_FILE + ".ps1" )
    tmp.transform_file()
    tmp = BashFormatter( PROJ_ENV_EXAMPLE_FILE, PROJ_ENV_FILE )
    tmp.transform_file()


#--------------------------------------------------
# Create the VENV.
#--------------------------------------------------
if FORCE:
    if os.path.isdir( PROJ_VENV_DIR ):
        print("FORCE: rm -rf %s" % PROJ_VENV_DIR )
        try:
            shutil.rmtree( PROJ_VENV_DIR )
        except:
            fatal("FAIL: cannot rm -rf %s" % PROJ_VENV_DIR )


if os.path.isdir( PROJ_VENV_DIR ):
    fatal("%s: Directory exists. (Try: --force)" % PROJ_VENV_DIR )
else:
    args : list[str] = []
    args.append( add_quotes('PROJ_PYTHON_EXE', non_const_PROJ_PYTHON_EXE) )
    args.append( "-m" )
    args.append( "venv" )
    args.append( add_quotes('PROJ_VENV_DIR', PROJ_VENV_DIR) )
    execute_this( PROJ_ROOT_DIR, args )
    # Change PROJ_PYTHON_EXE point at the VENV.
    if platform.system() == 'Windows':
        tmp = os.path.join( PROJ_VENV_DIR, "Scripts", "python.exe"  )
    else:
        tmp = os.path.join( PROJ_VENV_DIR, "bin", "python" )
    non_const_PROJ_PYTHON_EXE=tmp
    os.environ['PROJ_PYTHON_EXE'] = add_quotes( 'PROJ_PYTHON_EXE', tmp )

# We will execute python scripts via a shell wrapper.
# the shell wrapper will activate the new VENV..
def wrapped_python_execute( script_name : str ):
    abs_fn = os.path.join( PROJ_HELPER_DIR, 'python', script_name )
    if not os.path.isfile( abs_fn ):
        fatal("%s: No such file or directory" % abs_fn)
    args : list[str] = []
    if platform.system() == 'Windows':
        args.append( "cmd.exe" )
        args.append( "/c" )
        args.append( "wrap_python.bat" )
    else:
        args.append( "bash" )
        args.append( "wrap_python.sh" )

    args.append( script_name )
    if FORCE:
        args.append( "--force" )
    execute_this( os.path.join( PROJ_HELPER_DIR, 'python' ), args )

wrapped_python_execute( "update_venv.py" )
wrapped_python_execute( "run_pip.py" )
wrapped_python_execute( "update_vscode.py" )
wrapped_python_execute( "update_pycharm.py" )

print(" ######  ##     ##  ######   ######  ########  ######   ######  ")
print("##    ## ##     ## ##    ## ##    ## ##       ##    ## ##    ## ")
print("##       ##     ## ##       ##       ##       ##       ##       ")
print(" ######  ##     ## ##       ##       ######    ######   ######  ")
print("      ## ##     ## ##       ##       ##             ##       ## ")
print("##    ## ##     ## ##    ## ##    ## ##       ##    ## ##    ## ")
print(" ######   #######   ######   ######  ########  ######   ######  ")

fn =os.path.join( PROJ_HELPER_DIR, "docs", 'getting-started-tldr.md')
with open( fn, "rt" ) as f:
    text = f.read()

print("FILE: %s" % fn )
sys.stdout.write( text )
