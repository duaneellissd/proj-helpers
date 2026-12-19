import os
from projhelpers.debug import DebugHelper

class SearchPath( DebugHelper ):
    """
    This helps finding "include files" in a tool. 
    For example an include file.
    If the file is not found it might fatal error or return None.
    It is not a FileNotFoundError exception. (that is python vomit)
    we want a user IDE friendly error message instead.
    """
    def __init__(self):
        DebugHelper.__init__(self)
        self._search_dirs : list[str] = []
        self._tried : list[str] = []

    def add_search_dir(self, path : str ) -> None:
        if not os.path.isdir(path):
            self.warning("%s: no such directory" % path )
        self._search_dirs.append(path)

    def find_file_or_None(self, base_name : str ) -> str|None:
        """
        Find this file in the search dirs.
        If not found, returns None.
        """
        # clear our tried list.
        self._tried : list[str] = []
        # search.
        for dname in self._search_dirs:
            fn = os.path.join( dname, base_name )
            if os.path.isfile( fn ):
                return fn
            self._tried.append(fn)
        # Not found, return None
        return None
    
    def find_file_or_fatal( self, fn : str ):
        """
        Finds this file, if not found it calls fatal.
        """
        found : str | None = self.find_file_or_None(fn)
        if found is not None:
            return found
        self._fatal_not_found( fn )

    def _fatal_not_found(self, find_me : str ):
        """
        Common code to handle the not found fatal case.
        """
        self.verbose_print(0,"Cannot find: %s" % find_me )
        for x,tmp in enumerate( self._tried ):
            self.verbose_print(0,"Tried: %2d) %s" % (x,tmp) )
        self.fatal("Cannot find: %s" % find_me )
        

    def find_relative_to_or_fatal(self, find_me : str, current_filename : str ) -> str | None:
        result = self.find_relative_to_or_None( find_me, current_filename )
        if result is not None:
            return result
        self._fatal_not_found( find_me )

    def find_relative_to_or_None(self, find_me : str, current_filename : str ) -> str | None:
        """
        Find this filename.

        current_filename should be an absolute path.

        The idea is in the C language, the statement #include "fn.h"
        does this:
           First look relative to the CURRENT(_source_)FILENAME.
           Then look in the search path.
        That is what this helps do.

        Returns NONE if not found.
        """
        self._tried = [find_me]
        # FIRST TEST: Is specified file absolute?
        if os.path.isabs(find_me):
            return find_me

        # SECOND TEST: is it relative to the current file?
        dn = os.path.dirname( current_filename )
        fn = os.path.join( dn, find_me )
        if os.path.isfile(fn):
            # Found!
            return fn
        self._tried.append(fn)
        # Hunt our search directories.
        for dn in self._search_dirs:
            fn = os.path.join( dn, find_me )
            if os.path.isfile(fn):
                # Found!
                return fn
            # Track what we tried.
            self._tried.append(fn)
        # not Found.
        return None
    
