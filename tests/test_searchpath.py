import os
import unittest
from projhelpers.debug import set_unit_test_mode
from projhelpers.searchpath import SearchPath

class SearchPath_Test( unittest.TestCase  ):
    def __init__( self, methodName : str  ):
        unittest.TestCase.__init__( self, methodName )

    def create_dut(self) -> SearchPath:
        set_unit_test_mode(True)
        dut = SearchPath()
        prd = os.environ.get('PROJ_ROOT_DIR')
        
        assert( prd is not None )
        # Where we are located
        dut.add_search_dir( os.path.join( prd, 'tests' ) )
        # where setup.sh is located
        dut.add_search_dir( prd )
        # Where ALL_ABOUT_PYTHON.md is located.
        dut.add_search_dir( os.path.join( prd, 'docs' ) )
        return dut
    
    def test_find_self( self ):
        # We should be able to find our self too.
        dut = self.create_dut()
        my_abs_fn = os.path.abspath( __file__ )
        bn = os.path.basename( my_abs_fn )
        found = dut.find_file_or_fatal( bn )
        self.assertTrue( found == my_abs_fn )

    def test_find_doc( self ):
        # this file should exist in the docs directory
        dut = self.create_dut()
        fn = dut.find_file_or_fatal( "ALL_ABOUT_PYTHON.md" )
        assert( fn is not None )

    def test_root( self ):
        # this should be in the root.
        dut = self.create_dut()
        fn = dut.find_file_or_fatal( "setup.sh" )
        assert( fn is not None )

    def test_notfound( self ):
        dut = self.create_dut()
        bn = "NOPE_" + os.path.basename( __file__ )
        fn = dut.find_file_or_None(bn)
        assert( fn is None )

    def test_notfound_fatal(self):
        dut = self.create_dut()
        bn = "NOPE_" + os.path.basename( __file__ )
        self.assertRaises( Exception, dut.find_file_or_fatal, (bn) )
      



        

    