"""
The idea here is to execute: "pip install -r FILENAME.txt"

Due to how some things work in some platforms.
"""

# the idea
import os
import sys
import glob
import platform

def fatal( s ):
    print(s.rstrip())
    sys.exit(1)

def required_var( name ):
    if name not in os.environ:
        fatal("%s: Missing env var, it is required" % name )
    return os.environ[name]

PROJ_PYTHON_EXE=required_var('PROJ_PYTHON_EXE')
PROJ_HELPER_DIR=required_var('PROJ_HELPER_DIR')

pip_dir = os.path.join( PROJ_HELPER_DIR, 'python', 'pip-modules' )


def execute_requirements( filename ):
    args = []
    args.append( PROJ_PYTHON_EXE )
    args.append( "-m" )
    args.append( "pip" )
    args.append( "install" )
    tmp=os.environ.get( 'PROJ_PIP_OPTIONS' )
    if tmp:
        args.extend( tmp.split(' ') )
    args.append( "-r" )
    args.append( filename )

    cmdline = " ".join(args)
    here=os.getcwd()
    global pip_dir
    print("cd %s" % pip_dir )
    os.chdir( pip_dir )
    print("execute: %s" % cmdline )
    r = os.system( cmdline )
    os.chdir( here )
    if r != 0:
        print("PIP fails with exitcode: %d" % r )

#
# Whats going on here? Why are there multiple requirements.txt files?
# In some cases, when you are performing an "offline" pip install
# you require *SOME* packages installed completely *BEFORE* others are
# installed - otherwise you cannot install packages.
#
# The work around is to have two seperate requirements files
# the first one installs - in this example: 'setup tools'
# the second one installs - in this examle: 'wexpect'
#
# Details / confirmation here:
#
# https://github.com/pypa/pip/issues/14436
#

pattern = os.path.join( pip_dir, '*.txt' )
system_name = platform.system()
# Sort these so we can force some order of installation.
file_list = sorted(glob.glob( pattern ))

for this_filename in file_list:
    if "requirements" not in this_filename:
        print("Ignore: [not requirements]: %s" % this_filename )
        continue
    if system_name not in this_filename:
        print("Ignore: [not %s]: %s" % (system_name, this_filename))
        continue
    # Ok we have one
    execute_requirements( this_filename )
