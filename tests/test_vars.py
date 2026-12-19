import os
import inspect
import unittest

from projhelpers.variables import Variables, VarError
from projhelpers.globals import get_debug_output
from types import FrameType 

class VarTestCase( unittest.TestCase ):
    def create(self):
        tmp = Variables()
        tmp.add_variable("DOG","WALTER")
        tmp.add_variable("CAT","GARFIELD")
        get_debug_output().set_unit_test_mode(True)
        return tmp

    def test_basic(self):
        dut = self.create()
        result = dut.resolve_vars("${DOG}")
        self.assertEqual("WALTER",result)
        print("SUCCESS")

    def test_two(self):
        dut = self.create()
        result = dut.resolve_vars("There is a ${DOG} and ${CAT} here")
        print("result: %s" % result)
        self.assertEqual("There is a WALTER and GARFIELD here",result )

    def test_function( self ):
        dut = self.create()
        result = dut.resolve_vars("${${str.upper(dog)}}")
        self.assertEqual("WALTER",result)
        print("SUCCESS")

    def _create_test_v(self):
        v = Variables()
        get_debug_output().set_unit_test_mode(True)
        # Simple replacement.
        v.add_variable('dog3', 'walter') # my 3rd dog
        v.add_variable('dog1', 'shatzi') # cspell: ignore: shazi aka: my first dog
        v.add_variable('dog2', 'dolly')  # my second dog
        v.add_variable("DOG", "${str.upper(${dog1})}")
        # create a loop
        v.add_variable("A", "${B}")
        v.add_variable("B", "${C}")
        v.add_variable("C", "${A}")
        return v

    def _standard_case(self,input_text : str, expected_text: str):
        DUT = self._create_test_v()
        answer = DUT.resolve_vars(input_text)
        assert (answer == expected_text)
        tmp : FrameType | None = inspect.currentframe().f_back # type: ignore
        assert( tmp is not None )
        print("Success: %s" % tmp.f_code.co_name)

    def _expect_error(self,text : str, errcode : int):
        DUT = self._create_test_v()
        try:
            DUT.resolve_vars(text)
            # should have asserted
            assert (False)
        except VarError as E:
            assert (E.type_code == errcode)
        # All is well
        cur_frame = inspect.currentframe()
        tmp : FrameType | None = cur_frame.f_back # type: ignore
        assert( tmp is not None )
        print("Success: %s" % tmp.f_code.co_name)

    def _test_case1(self):
        '''Simple...'''
        self._standard_case("${dog3}", "walter")

    def _test_case2(self):
        ''' Nested.. '''
        DUT = self._create_test_v()
        DUT.replace("C", "${dog3}")
        answer = DUT.resolve_vars("${A}")
        assert (answer == 'walter')
        print("success: _test_case2")

    def _test_case3(self):
        self._expect_error("${cat}", VarError.UNDEF_VAR)

    def _test_case4(self):
        self._expect_error("${A}", VarError.RECURSION)

    def _test_case5(self):
        self._standard_case("my dogs name is: ${dog3}", 'my dogs name is: walter')

    def _test_case6(self):
        self._standard_case("${dog3} is my dogs name", 'walter is my dogs name')

    def _test_case7(self):
        self._standard_case("first ${dog1} second: ${dog2} third: ${dog3} today",
                       "first shatzi second: dolly third: walter today")

    def _test_case8(self):
        self._expect_error("var ${dog without close", VarError.SYNTAX)

    def _test_case9(self):
        self._standard_case("${dog1} ${dog2} ${dog3}", "shatzi dolly walter")

    def _test_case10(self):
        self._standard_case("${DOG}", "SHATZI")

    def _test_case11(self):
        tmp = os.getcwd()
        self._standard_case("${os.getcwd()}", tmp)
        expect = "before %s after" % tmp
        self._standard_case("before ${os.getcwd()} after", expect)

    def _test_case12(self):
        tmp = "dog %s cat" % os.getcwd()
        self._standard_case("dog ${os.path.abspath(.)} cat", tmp)

    def _test_case13(self):
        vars = Variables()
        _dict : dict[str,str]= {}
        k : str = ""
        v : str = ""
        for k,v in os.environ.items():
            _dict[k]=v
        vars.add_dict(_dict)
        s = vars.resolve_vars("Your HOME dir is ${HOME}")
        print("Result: %s" % s)
        t = "Your HOME dir is %s" % os.environ['HOME']
        assert( s == t )

    def test_old_way(self):
        """
        Unit test for this module is here.
        """
        self._test_case1()
        self._test_case2()
        self._test_case3()
        self._test_case4()
        self._test_case5()
        self._test_case6()
        self._test_case7()
        self._test_case8()
        self._test_case9()
        self._test_case10()
        self._test_case11()
        self._test_case12()
        self._test_case13()
        print("var selftest complete")
