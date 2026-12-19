import os
import sys
import json
from json import JSONDecodeError
import glob
import time
import shutil
import platform
"""
Where is VSCODE installed?
"""

# if --force is on the command line, we force delete and recreate things.
gbl_FORCE=False
for tmp in sys.argv:
    if tmp in ('--force','-force'):
        gbl_FORCE=True

if 'PROJ_VSCODE_EXE' not in os.environ:
    print("Variable: PROJ_VSCODE_EXE is not set, VsCode Additions are disabled")
    sys.exit(0)

class VsCodeHelper():
    def __init__(self):
        self.json_filename : str = ""
        self.vars : dict[str,str] = {}
        self.vars['PROJ_PYTHON_EXE'] = self.required_var('PROJ_PYTHON_EXE')
        self.vars['PROJ_ROOT_DIR'] = self.required_var('PROJ_ROOT_DIR')
        self.vars['PROJ_VENV_DIR'] = self.required_var('PROJ_VENV_DIR')
        self.vars['PROJ_VSCODE_DIR'] = self.required_var('PROJ_VSCODE_DIR')
        self.vars['PROJ_HELPER_DIR']=self.required_var('PROJ_HELPER_DIR')
        self.vars['PROJ_VSCODE_EXE'] =self.required_var('PROJ_VSCODE_EXE')
        # these have to be handled differently.
        self.LOCAL_VSCODE_DIR=os.path.join( self.vars['PROJ_HELPER_DIR'], 'vscode' )
        self.PYTHONPATH=self.required_var('PYTHONPATH')

    def fatal1( self, msg : str ):
        print( msg )
        sys.exit(1)

    def fatal2( self, lineno : int, msg : str ):
        sys.stdout.write("%s:%d: " % (self.json_filename, lineno ))
        self.fatal1( msg )

    def required_var( self, name : str):
        if name not in os.environ:
            self.fatal1("%s is not defined it is required" % name )
        return os.environ[name]

    def configure_files(self):
        tmp = self.vars['PROJ_VSCODE_DIR']
        if gbl_FORCE:
            if os.path.isdir( tmp ):
                print("FORCE: remove: %s" % tmp )
                shutil.rmtree( tmp )
        if not os.path.isdir(tmp):
            os.makedirs( tmp )
        else:
            print("%s: Directory exists - skipping\n" % tmp)
            return
        # we do all json files in our local directory.
        tmp = os.path.join( self.LOCAL_VSCODE_DIR, "*.json" )
        file_list : list[str] = glob.glob( tmp )
        if len(file_list) == 0:
            self.fatal1( "no files: %s" % tmp )
        for i_fn in file_list:
            # construct output filename.
            bn = os.path.basename( i_fn )
            o_fn = os.path.join( self.vars['PROJ_VSCODE_DIR'], bn )
            # do the file
            self.configure_this_file( i_fn, o_fn )
        # We have a few NON-JSON files too.
        # Namely the cspell custom dictionary.

        file_list = glob.glob( os.path.join( self.LOCAL_VSCODE_DIR, "*.txt" ) )
        for i_fn in file_list:
            bn = os.path.basename( i_fn )
            o_fn = os.path.join( self.vars['PROJ_VSCODE_DIR'], bn)
            print("Copy From: %s" % i_fn )
            print("Copy   To: %s" % o_fn )
            shutil.copyfile( i_fn, o_fn )


    def _do_str_replacements( self, value : str ) -> str:
        """
        If the value is "@NAME@" replace with the text.
        If NOT then leave it alone.
        """
        if value[0] != '@':
            return value
        if value[-1] != '@':
            return value

        # remove @ signs
        var_name = value[1:-1]
        var_value = self.vars.get(var_name)
        if var_value is None:
            self.fatal2(1,"No match: %s" % var_name )
        return var_value


    def configure_this_file( self, i : str, o : str ):
        """
        Read the JSON, modify it, and write it to the new place.
        """
        self.json_filename = i
        print("%s: Reading..." % i )
        with open( i, "rt" ) as f:
            text =  f.read()
        # Parse the json and capture syntax errors.
        try:
            old_data : dict[str,str|list[str]|bool] = json.loads( text )
            print("i=%s" % i )
            assert( isinstance( old_data, dict ) )
        except JSONDecodeError as E:
            print("%s" % str(E) )
            print("%s:%d: parse error: %s" % (i,E.lineno, E.msg))
            sys.exit(1)
        # create new data by copying each item.
        new_data : dict[str,bool|list[str]|str] = dict()
        k : str = ""
        v : str | list[str] | bool = ""
        for k,v in old_data.items():
            if isinstance(v, str):
                new_v = self._do_str_replacements(v)
                new_data[k] = new_v
                continue
            if isinstance(v,(list,bool)):
                new_data[k] = v
                continue
            self.fatal2(1,"unrecognized k=%s,v=%s" % (k,v) )
        # new_data is what we save
        print("%s: Saving..." % o )
        with open( o, "wt" ) as f:
            json.dump( new_data, f, indent=4 )

    def create_bat_file( self, fn : str ):
        print("Creating: %s" % fn )
        with open( fn, "wt" ) as f:
            f.write( "@echo off\n" )
            f.write( "rem Load project environment variables\n")
            tmp = os.path.join( self.vars['PROJ_ROOT_DIR'], '.env.bat')
            f.write( "%s\n" % tmp )
            f.write( "rem This is a generated file it should not be checked into version control\n")
            f.write( "rem HINT: add this filename to your .gitignore file\n")
            # We put this here so GIT sees this as a modified file and will want to check it in.
            f.write( "rem created: %s\n" % time.ctime() )
            f.write( "rem PROJ_VENV_DIR is defined in the above .env.bat file\n")
            f.write( 'call "%PROJ_VENV_DIR%\\Scripts\\activate.bat"\n')
            f.write( '\n' )
            f.write( 'REM Launch VS CODE\n')
            f.write( 'REM PROJ_VSCODE_EXE and PROJ_ROOT_DIR are defined .env.bat file above\n')
            f.write( 'REM and are quoted incase there are spaces in path names\n')
            f.write( '"%PROJ_VSCODE_EXE%" "%PROJ_ROOT_DIR%"\n' )
            # thats it.

    def create_ps1_file( self, fn : str ):
        print("Creating: %s" % fn )
        with open( fn, "wt" ) as f:
            f.write( "# This is a generated file it should not be checked into version control\n")
            f.write( "# HINT: add this filename to your .gitignore file\n")
            # We put this here so GIT sees this as a modified file and will want to check it in.
            f.write( "# created: %s\n" % time.ctime() )
            f.write( '. "%s"\n' % os.path.join( self.vars['PROJ_ROOT_DIR'], '.env.ps1' ))
            f.write( '. "%s"\n' % os.path.join( self.vars['PROJ_VENV_DIR'], 'Scripts','activate.ps1' ) )
            f.write( "# Powershell does not support 'exec' so this is the closest example of that\n")
            f.write( '& "%s" @args ; exit $LASTEXITCODE\n' % self.vars['PROJ_VSCODE_EXE'] ) # cspell: ignore LASTEXITCODE



    def create_bash_file( self, fn : str ):
        # this works for Linux and Darwin.
        print("Creating: %s" % fn )
        with open( fn, "wt" ) as f:
            f.write("#! /bin/bash\n")
            f.write( "#\n")
            tmp = os.path.join( self.vars['PROJ_ROOT_DIR'], ".env.sh" )
            f.write( '. "%s"\n' % tmp )
            f.write('. "%s/bin/activate" \n' % self.vars['PROJ_VENV_DIR'] )
            f.write('exec "${PROJ_VSCODE_EXE}" "${PROJ_ROOT_DIR}"\n' )
        os.chmod(fn, 0o777 ) # yep octal.

    def write_launcher( self ):
        if platform.system() == 'Windows':
            f = os.path.join( self.vars['PROJ_ROOT_DIR' ], 'run_vscode.bat' )
            self.create_bat_file(f)
            f = os.path.join( self.vars['PROJ_ROOT_DIR' ], 'run_vscode.ps1' )
            self.create_ps1_file(f)
        # We create the sh file on windows because some use gitbash.
        f = os.path.join( self.vars['PROJ_ROOT_DIR' ], 'run_vscode.sh' )
        self.create_bash_file(f)

if __name__ == '__main__':
    gbl_FORCE = True
    tool = VsCodeHelper()
    tool.configure_files()
    tool.write_launcher()
    print("Done.")
    sys.exit(0)
