#! /bin/bash
# GITHUB dos not set our magic "PROJ_PYTHON_EXE" variable
# so we set this for our self.

# since we are on a Virtual Machine (github runner)
# our PROJ_ROOT_DIR is not set, it is required by our scripts
# so we set it.
tmp=`realpath ${BASH_SOURCES[0]}`
tmp=`dirname "${tmp}"`
export PROJ_ROOT_DIR="${tmp}"

# Since we are on a Virtual machine (github runner)
# Our PROJ_PYTHON_EXE is not set, it is required by our scripts
# so we set it.
if [ x"${PROJ_PYTHON_EXE}" == x"" ]
then
    # On my MAC, the one I need is "python3"
    for name in python3 python
    do
        answer=`which $name`
        if [ x"${answer}" != x"" ]
        then
            # found set it.
            export PROJ_PYTHON_EXE="${answer}"
            break
        fi
    done
fi

# If we cannot find PYTHON we are dead
if [ x"${PROJ_PYTHON_EXE}" == x"" ]
then
    echo "Cannot find PYTHON, exit failure"
    exit 1
fi

# Let the poor human know htis detail.
echo "Using PYTHON: $PROJ_PYTHON_EXE"

# this wraps our test scripts.
function python_test( ) {
    abs_script=`realpath "${1}"`
    dir_script=`dirname "${abs_script}"`
    file_script=`basename "${abs_script}"`

    pushd "${dir_script}"
    if [ x"${PROJ_PYTHON_EXE}" == x"" ]
    then
        echo "Variable: PROJ_PYTHON_EXE is not set, it is required"
        exit 1
    fi
    # run the unittest framework on this test file.
    ${PROJ_PYTHON_EXE} -m unittest "${file_script}"
    # Did we succed?
    exitcode=$?
    if [ $exitcode -ne 0 ]
    then
        printf "***FAIL*** %s\n" "${abs_script}"
        exit 1
    else
        printf "***PASS*** %s\n" "${abs_script}"
    fi
    popd
}

# RUN bash self tests.
pushd ./bash
bash ./test_all.sh
if [ $? -ne 0 ]
then
    echo "BASH tests fail."
    exit 1
fi
popd

# Run our python tests.
tmp=`realpath python/modules`
# All of the modules need to be installed
# into the PYTHONPATH .. we do that here.
export PYTHONPATH="${tmp}:${PYTHONPATH}"
for x in tests/test_*.py
do
    python_test "${x}"
done
