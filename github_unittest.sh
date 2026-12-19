#! /bin/bash
# GITHUB dos not set our magic "PROJ_PYTHON_EXE" variable
# so we set this for our self.

set -x
which python
python --version

if [ x"${PROJ_PYTHON_EXE}" == x"" ]
then
    # On my MAC, the one I need is "python3"
    for name in python3 python
    do
        answer=`which $name`
        if [ x"${answer}" == x"" ]
        then
            # found set it.
            export PROJ_PYTHON_EXE="${x}"
            continue
        else
            break
        fi
    done
fi

# If not found..
if [ x"${PROJ_PYTHON_EXE}" == x"" ]
then
    echo "Cannot find PYTHON, exit failure"
    exit 1
fi

echo "Using PYTHON: $PROJ_PYTHON_EXE"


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
    ${PROJ_PYTHON_EXE} -m unittest "${file_script}"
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

pushd ./bash
bash ./test_all.sh
if [ $? -ne 0 ]
then
    echo "BASH tests fail."
    exit 1
fi
popd

tmp=`realpath python/modules`
# All of the modules need to be installed
# into the PYTHONPATH .. we do that here.
export PYTHONPATH="${tmp}:${PYTHONPATH}"
for x in tests/test_*.py
do
    python_test "${x}"
done
