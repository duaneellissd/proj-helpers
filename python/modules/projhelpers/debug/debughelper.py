import sys
import os
import time
import socket
import getpass
from argparse import ArgumentParser, Namespace
# cspell: ignore: projhelpers
from projhelpers.globals import get_debug_output
from projhelpers.globals import provide_debug_output
from typing import TextIO
class OurDebugException( Exception ):
    """
    Python has its own DEBUG exception so we make ours.
    """
    pass

class DebugOutput(object):
    """
    ALl debug output and fatal things go through this class.
    Note:
        1) This is class is effectively a singleton.
        2) Below we have a global: "debug_output"
        3) Other things use VerbosePrint() which uses the single common DebugOutput class.
    """

    def __init__(self):
        self._debugger_present : bool = False # not known yet.
        # Determine if we are running under a debugger or not.
        self._is_debugger_present()
        # what is our verbosity level?
        self._verbosity: int = 0
        # log file handle, None=Means no log file.
        self._log_fh : TextIO | None = None
        # if we write the log to a file, this is the filename.
        self._log_filename : str = "" 
        # Where in the output are? Do we print time?
        self._column = 0
        # How many warnings have occurred
        self._warn_count = 0
        # error filename.
        self._fatal_filename: str | None = ""
        # error lineno
        self._fatal_lineno: int | None = 0
        # Do we log to the console also or the file only?
        self._console_echo :bool = True
        # when did we start?
        self._time_start : float = time.time()
        # unit test mode - if True we always raise the exception.
        self._unit_test_mode : bool = False
        # Captured text for unittest mode.
        self._captured_text : str = ""
        # Enable timestamps at column 0.
        self._col0_timestamps : bool = True

    def set_console_echo( self, enabled : bool ):
        """
        By default, we echo(log) to the console.
        This function lets you disable that or re-enable it.
        """
        self._console_echo = enabled

    def set_timestamp_mode( self, enabled : bool ):
        """
        By default, this prints the seconds + milliseconds in column 0 of the log.
        This function can be used to disable or re-enable that feature.
        """
        self._col0_timestamps = enabled

    def _log_write( self, txt : str ):
        """
        This is the log choke function. 
        All Log output goes through this function.
        """
        # In unittest mode we append to the captured text.
        if self._unit_test_mode:
            self._captured_text += txt
        # if we have a file, then write to the file
        if self._log_fh is not None:
            self._log_fh.write( txt )
            self._log_fh.flush()
        # if we are echoing to the console, then echo to the console
        if self._console_echo:
            sys.stdout.write( txt )
            sys.stdout.flush()

    def log_open( self, filename : str ):
        """
        Open a log file
        """
        self._log_filename = filename
        self._log_fh = open( filename, "wt" )
        self._add_breadcrumbs()

    def _add_breadcrumbs( self ):
        """
        Here we add helpful stuff to the log file
        so that we can find where he log was created.
        # cspell: ignore: logfiles
        This is helpful when you sorting through multiple logfiles.
        """
        if self._log_fh is None:
            return
        self._log_write("#---------------------------------------\n")
        msg = str("# HOSTNAME=%s\n" % socket.gethostname()) #cspell: ignore: gethostname
        self._log_write(msg)
        self._log_write("# USER: %s\n" % getpass.getuser() )
        self._log_write("# sys.argv= %s\n" % " ".join(sys.argv) )
        msg = str( os.getcwd() ) # pylance does not like this
        self._log_write("# CWD: %s\n" % msg )
        self._log_write("# DATE: %s" % time.ctime() )
        self._log_write("#---------------------------------------\n")

    def log_close( self ):
        """
        Close the log file 
        """
        self._add_breadcrumbs()    

    def log_add_argparse_params( self, ap : ArgumentParser ):
        """
        If you are using argparse() - call this and it will add some parameter types
        """
        ap.add_argument("-v", dest='verbose',help="increase verbosity", default=0, action='count')
        ap.add_argument('--logfilename', dest='log_filename', default=None, help="specify log file" ) # cspell: ignore: logfilename 

    def log_handle_argparse( self, ap : ArgumentParser, args : Namespace ):
        """
        After you have called ap.parse_args() - you get namespace back.
        Pass that namespace to this function to handle its parameters.
        """
        _ = ap # use this.
        self.set_verbosity( args.verbose )
        if args.log_filename is not None:
            self.log_open( args.log_filename )

    def set_unit_test_mode( self, enable_flag: bool ) -> None:
        """
        During unit tests we want the exceptions to be raised.
        This lets us override the debugger mode.
        """
        self._unit_test_mode = enable_flag
    
    def _timestamp_write( self, msg : str ):
        """
        Write the timestamp at column 0 + the text to the output.
        """
        if (self._col0_timestamps) and (self._column == 0):
            time_now : float = time.time()
            time_delta = time_now - self._time_start
            m_seconds = int( (time_delta + 0.0005) * 1000.0 )
            seconds = m_seconds // 1000
            m_seconds = m_seconds % 1000
            self._log_write( "%3d.%03d | " % (seconds, m_seconds))
            self._column = 10
        self._log_write( msg )
        if self._col0_timestamps:
            self._column += len(msg)


    def log_write( self, msg : str ):
        """
        write text to the log, with timestamps
        """
        msg = str(msg)
        # break up
        parts = msg.split( '\n' )
        last = parts.pop()

        # for each part of the message
        for p in parts:
            # print it.
            self._timestamp_write(p)
            self._timestamp_write('\n')
            self._column = 0
        if len(last) == 0:
            # text ended with a newline do nothing.
            self._column = 0
        else:
            # does not end with newline
            self._timestamp_write( last )
            self._column = len(last)

    def write( self, msg : str ):
        """
        Provide a standard write function.
        """
        self.log_write( msg )

    def log_print( self, msg : str):
        if msg.endswith('\n'):
            self.log_write( msg)
        else:
            self.log_write( msg + '\n' )

    def fatal_or_raise( self, e : Exception ):
        if self._unit_test_mode:
            raise e
        s = str(e)
        if s[-1] == '\n':
            s = s[:-1]
        if self._debugger_present:
            raise OurDebugException
        else:
            self.verbose_print( 0, s )
        sys.exit(1)

    def _is_debugger_present(self):
        """
        set the value of: self._debugger_present
        """
        tmp = sys.gettrace()
        if tmp is not None:
            self.debugger_present = True
            return
        # VS Code and others sometimes work very differently!
        present = False
        for k,_ in sys.modules.items():
            if k.startswith("debugpy."):
                present = True
                break
        if present:
            # it is but is the debugger attached?
            import debugpy as tmp # pyright: ignore[reportMissingImports] 
            tmp2 = tmp.is_client_connected()  # pyright: ignore[reportUnknownMemberType,reportUnknownVariableType]
            self._debugger_present = tmp2

    def warning(self, msg : str):
        self._warn_count = self._warn_count =  + 1
        self.verbose_print(0, msg)

    def fatal_set_lineno(self, lineno: int):
        self.fatal_lineno = lineno

    def fatal_set_filename(self, filename: None | str, lineno: int):
        """

        If we are going to die, it is more helpful to the user if the
        error message included a filename and line number that they
        can click within their IDE.

        This is contrary to normal Pythonic way:
            Normal Python is to just throw and exception
            IMHO that is nasty Python Vomit and not helpful.

        Instead, we assume users are working within an IDE of some type
        and they want IDE clickable error messages that are friendly.

        They user may have a typo or other logic error in their data
        files being processed or parsed. Like any C compiler, it should
        not "vomit" a compiler seg fault or exception. A good compiler gives
        a good (IDE clickable) error message.

        If any tool generates VOMIT I consider that a bug in the tool.
        The user should report such an issue as a bug.
        """
        if filename is None:
            filename = ""
        self.fatal_filename = filename
        self.fatal_lineno = lineno

    def set_verbosity(self, verbosity: int):
        """
        Often called from the command line arg parser
        to set the collected(counted) -v options.
        """
        self._verbosity = verbosity

    def get_verbosity( self ) -> int:
        """
        Returns the current verbosity level.
        (mostly present for unittest purposes)
        """
        return self._verbosity

    def inc_verbosity(self) -> None:
        """
        Often called from the command line -v option.
        """
        self.set_verbosity(self._verbosity + 1)

    def verbose_print(self, level : int, msg : str ):
        """
        verbose_print() acts like print. but with a level.
        if the LEVEL == 0  we always print.
        if the LEVEL is <= self._verbosity, then print/log
        Otherwise - do not print/log
        """
        # remove the terminal NEWLINE if it exists.
        # We are not stripping we want to leave any extra white space
        if ( msg[-1] == '\n' ):
            msg = msg[0:-1]
        if (level == 0) or (self._verbosity > level):
            self.log_print(msg)
            sys.stdout.flush()
            if self._log_fh is not None:
                 self._log_fh.flush()


    def fatal(self, msg: str) -> None:
        """
        We are going to die, give a user a helpful message.
        and if it is related to a file, give the filename and lineno too.
        The goal is an error message should be clickable in the users IDE
        """
        if self._unit_test_mode:
            raise Exception( msg )
        fn = self._fatal_filename
        # FN might be None.
        if isinstance(fn, str):
            use_fn = len(fn) > 0
        else:
            use_fn = False
        # lineno might be None.
        if self._fatal_lineno is None:
            use_fn = False
            ln = 1 # files start with line 1.
        else:
            ln = int(self._fatal_lineno)
        if use_fn:
            self.fatal_here(str(fn), ln, msg)
        else:
            self.verbose_print(0, msg)
        if self._is_debugger_present():
            raise Exception("Bang - fatal")
        sys.exit(1)

    def fatal_here(self, filename: str, lineno: int, msg: str) -> None:
        msg = "%s:%d Fatal: %s" % (filename, lineno, msg)
        self.fatal(msg)



provide_debug_output(DebugOutput() )
_debug_output = get_debug_output()

class DebugHelper( object ):
    """
    The purpose of this class is for you use it in other classes.

    ie:
    ```
         from projhelpers.debug import DebugHelper 

         class YourClass( DebugHelper ):
            def __init__(self):
                DebugHelper.__init__(self)
        
        Then - in your class you can call "verbose_print()" or "fatal" directly.
                
    ```
    """
    def __init__( self ):
        self._debug_out = get_debug_output()
    def inc_verbosity(self):
        self._debug_out.inc_verbosity()
    def set_verbosity(self, verbosity: int)->None:
        self._debug_out.set_verbosity(verbosity)
    def verbose_print(self, level : int, msg: str )->None:
        self._debug_out.verbose_print(level, msg)
    def fatal_or_raise(self, exception : Exception ) -> None:
        self._debug_out.fatal_or_raise( exception )
    def fatal(self, msg : str)->None:
        self._debug_out.fatal(msg)
    def fatal_set_filename(self, filename : str, lineno : int ):
        self._debug_out.fatal_set_filename( filename, lineno )
    def fatal_set_lineno(self, lineno : int ):
        self._debug_out.fatal_set_lineno( lineno )
    def fatal_here(self, filename : str, lineno : int, msg : str)->None:
        self._debug_out.fatal_here(filename,lineno,msg)
    def warning(self, msg: str )->None:
        self._debug_out.warning(msg)

def set_unit_test_mode( enabled : bool ):
    """
    This function exists to help unit tests test fatal errors.
    """
    d = get_debug_output()
    d.set_unit_test_mode( enabled )