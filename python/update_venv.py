import os
import sys
import platform
from typing import Callable

def remove_quotes( s : str ) -> str:
    if (s[0] == '"') and (s[-1]=='"'):
        return s[1:-1]
    else:
        return s

def fatal( msg : str ):
    print( msg )
    sys.exit(1)

def required_env_var(name : str ) -> str:
    if name not in os.environ:
        fatal("env: %s is missing, it is required" % name )
    s = os.environ[name]
    return remove_quotes(s)

PROJ_ROOT_DIR=required_env_var("PROJ_ROOT_DIR")

PROJ_VENV_DIR=required_env_var("PROJ_VENV_DIR")

PROJ_ENV_FILE=os.path.join( PROJ_ROOT_DIR, ".env" )


def activate_sh( input_filename : str, input_lines : list[str] ) -> list[str]:

    """
    This updates the 'activate' unix shell(bash?) script.
    It is used for windows git-bash and linux and darwin(macos)
    """
    _ = input_filename # not used.
    # copy over the input lines.
    output_lines = input_lines[:]
    # All we do is add some comments and export two variables.
    output_lines.append("#")
    output_lines.append("# This was added by: %s" % os.path.abspath(__file__) )
    output_lines.append("#")
    output_lines.append("")
    output_lines.append("set -a")
    output_lines.append("source %s" % PROJ_ENV_FILE )
    output_lines.append("set +a")
    output_lines.append("")
    return output_lines

def activate_bat( filename : str, input_lines : list[str]) -> list[str]:
    """
    This updates the lines in the activate.bat file a standard windows batch file.
    """
    _ = filename # not used.
    # copy over the input lines.
    output_lines : list[str] = input_lines[:]
    # for a windows batch file we just add a few comments
    # and set the two variables.
    output_lines.append("rem")
    output_lines.append("rem This was added by: %s" % os.path.abspath(__file__) )
    output_lines.append("rem ")
    #
    output_lines.append("")
    tmp = PROJ_ENV_FILE + ".bat"
    output_lines.append( 'call "%s"' % tmp )
    output_lines.append("")
    return output_lines

def activate_ps1(filename : str, input_lines : list[str] ) -> list[str]:
    """
    This updates the lines of a power shell activation script.
    """
    # newer versions of "activate.ps1" have a digital signature block.
    # Older versions of "activate.ps1" does not have a signature block.
    #
    # Details here:
    # https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_signing?view=powershell-7.6
    #
    # We are modifying that activation script so we are going to break
    # that digital signature. thus we remove the "# SIG" block.
    #
    # We have little choice here because our Python modules are not "installed"
    #
    # WHY? They are just modules within this GIT REPO...
    # And thus by default python and other tools will not find them.
    # To make these "findable" we must set the PYTHONPATH
    # And for our own purposes we must re-point PROJ_PYTHON_EXE to the VENV.
    #
    # We cannot do this in our own wrapper because other tools (ie: VsCODE)
    # Will not execute our wrapper, and will instead re-auto-execute
    # the powershell activate.ps1 script canceling anything we do in our wrapper
    #
    # the signature block is very simple to parse.
    # the block begins/ends with a line that starts with '# SIG'
    state = 0 # before # SIG
    # state=1 at first # SIG
    # state=2 ignoring the sig block content.
    # state=3 at second # SIG
    # state=4 after the second # SIG.
    # any other state is invalid.
    output_lines : list[str] =[]
    ln : int = 0
    tmp : str = ""
    for ln,tmp in enumerate( input_lines ):
        if tmp.startswith('# SIG'):
            # Advance to the next state.
            state = state + 1
        if state == 0:
            # before first # SIG.
            output_lines.append( tmp )
            continue
        if state == 1:
            # at first "# SIG" advance to the next state.
            output_lines.append("# Note SIG block was removed by:")
            output_lines.append("# This script: %s" % os.path.abspath(__file__) )
            state = state + 1
            continue

        if state == 2:
            # ignoring the # SIG block.
            continue
        if state == 3:
            # at second "# SIG"
            state = state + 1
            continue
        if state == 4:
            output_lines.append(tmp)
            continue
        # if we are not in states 0...4 something is wrong with our logic.
        raise Exception("%s:%d: Illegal # SIG parse state(not-end) %d" % (filename,ln,state))
        sys.exit(1)
    # done parsing.
    if state != 4:
        # We should have found the # SIG marker 2 times.
        # and should have ended up in state 4.
        raise Exception("%s:%d: Illegal # SIG parse state(end): %d" % (filename,ln,state))

    output_lines.append("#")
    output_lines.append("# This was added by: %s" % os.path.abspath(__file__) )
    output_lines.append("#")
    output_lines.append("# we are sourcing the PS1 file below.")
    output_lines.append("")
    tmp = PROJ_ENV_FILE + ".ps1"
    output_lines.append('. "%s"' % tmp )
    output_lines.append("")
    return output_lines

def update_script( filename : str, handler : Callable[ [str, list[str]],list[str] ]) -> None:
    """
    Given a script - read lines of the script.
    Call the script-type-handler, which will modify/update the lines.
    Then re-write the script with the updated lines.
    """
    if not os.path.isfile( filename ):
        print("%s: No such file" % filename )
        sys.exit(1)
    # read the lines of the script
    with open( filename, "rt" ) as f:
        input_lines = f.readlines()
    # Call the file type handler.
    output_lines = handler( filename, input_lines )
    # Rewrite the script.
    with open( filename, "wt" ) as f:
        for tmp in output_lines:
            # We rstrip to remove all trailing cr/lf at End of Line.
            tmp = tmp.rstrip()
            f.write("%s\n" % tmp )
        # Alway end with an extra blank line.
        f.write("\n")
    # make it globally read/write/executable.
    os.chmod( filename, 0o777 )

def update_venv_dir( dirname : str ):
    """
    Inside the 'dirname' (aka: the venv) there are various activation scripts.
    The job here is to update the various "activate" scripts
    So that they point to *OUR* PYTHON PATH
    And reset our PROJ_PYTHON_EXE to come from the VENV.
    """

    pt = platform.system()
    if pt == 'Windows':
        update_script( os.path.join( dirname, "Scripts", "activate.bat" ), activate_bat )
        update_script( os.path.join( dirname, "Scripts", "activate.ps1" ), activate_ps1 )
        # this appears to be for "windows-gitbash"
        update_script( os.path.join( dirname, "Scripts", "activate"     ), activate_sh  )
        return
    if pt in ('Linux','Darwin'):
        update_script( os.path.join( dirname, "bin", "activate"        ), activate_sh  )
        return
    print("Unknown platform: %s" % pt)
    sys.exit(1)

if __name__== '__main__':
    update_venv_dir( PROJ_VENV_DIR )
    sys.exit(0)
