#
# This really does not do much..
# it really only creates the "run_pycharm.sh" scripts.
import sys
import os
import platform
import time

def fatal( msg : str ):
    print( msg )
    sys.exit(1)

tmp = os.environ.get('PROJ_PYCHARM_EXE')
if tmp is None:
    print("PYCHARM is not installed(not found) - skipped\n")
    print("Please set the variable: PROJ_PYCHARM_EXE\n")
    sys.exit(0)
PROJ_PYCHARM_EXE=tmp

tmp = os.environ.get('PROJ_ROOT_DIR')
if tmp is None:
    fatal("PROJ_ROOT_DIR is not defined it is required")
assert( isinstance( tmp, str ))
PROJ_ROOT_DIR : str = tmp
if not os.path.isdir( PROJ_ROOT_DIR ):
    fatal("PROJ_ROOT_DIR=%s - not a directory" % PROJ_ROOT_DIR )
    
tmp = os.environ.get('PROJ_VENV_DIR')
if tmp is None:
    fatal("PROJ_VENV_DIR is not defined it is required\n")
assert( isinstance( tmp, str ) )
PROJ_VENV_DIR=tmp
if not os.path.isdir( PROJ_VENV_DIR ):
    fatal("PROJ_VENV_DIR=%s - not a directory" % PROJ_VENV_DIR )

if platform.system() == 'Windows':
    fn = os.path.join(PROJ_ROOT_DIR, "run_pycharm.bat" )
    with open( fn, "wt") as f:
        f.write("@echo off\n")
        tmp=os.path.join( PROJ_ROOT_DIR, ".env.bat" )
        f.write("rem Get our global env vars\n")
        f.write('cd "%s"\n' % PROJ_ROOT_DIR )
        f.write('".env.bat"\n' % tmp )
        f.write("REM This is a generated file do not check into version control\n")
        f.write("REM created: %s" % time.ctime() )
        f.write('"%PROJ_VENV_DIR%\\Scripts\\activate.bat"\n')
        f.write('"%PROJ_PYCHARM_EXE%" "%PROJ_ROOT_DIR%"\n' )
    fn = os.path.join( PROJ_ROOT_DIR, "run_pycharm.ps1" )
    with open( fn, "wt" ) as f:
        f.write("# This is a generated file do not check into version control\n")
        f.write("# created: %s" % time.ctime() )
        f.write('. "%s"\n' % os.path.join( PROJ_VENV_DIR, "Scripts", "activate.ps1" ) )
        f.write('& "%s" @args ; exit $LASTEXITCODE\n' % PROJ_PYCHARM_EXE ) # cspell: ignore: LASTEXITCODE
# Do bash scripts for windows and linux and darwin
# Windows because of gitbash.

fn = os.path.join( PROJ_ROOT_DIR, "run_pycharm.sh" )
with open(fn,"wt") as f:
    f.write("#/bin/bash\n")
    f.write("# This is a generated file do not check into version control\n")
    f.write("# created: %s" % time.ctime() )
    f.write('. "%s"\n' % os.path.join( PROJ_VENV_DIR, "bin", "activate" ) )
    f.write('exec "%s"\n' % PROJ_PYCHARM_EXE )
os.chmod( fn, 0o777 ) # yes that is octal.
