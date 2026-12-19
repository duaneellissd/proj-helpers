#! /bin/bash
#==================================================
# This is to be sourced by your ${PROJ_ROOT_DIR}/setup.sh
# It does common things for you.
#==================================================
# We assume this module is a git-submodule of the PROJ.
# and it is located here:  ${PROJ_ROOT_DIR}/projhelpers
#
# Thus, PROJ_HELPER_DIR=${PROJ_ROOT_DIR}/projhelpers
# and this file is: $${PROJ_HELPER_DIR}/setup_helper.sh
#
#==================================================


if [ "x${BASH_VERSION}" == x"" ]
then
    printf "This does not appear to be BASH.\n"
    printf "These scripts require BASH\n"
    exit 1
fi

# scripts should DIE/exit-non-zero on any simple error.
set -e

if [ x"${VIRTUAL_ENV}" == x"" ]
then
    echo "All is well" >> /dev/null
else
    echo "A Virtual ENV is active, we cannot use this"
    echo "VIRTUAL_ENV=${VIRTUAL_ENV}"
    exit 1
fi


if [ x"${PROJ_ROOT_DIR}" == x"" ]
then
    export PROJ_ROOT_DIR=${proposed_PROJ_ROOT_DIR}
fi

# Windows DOS/thing - C:\somedir is not the same as c:\SoMeDir
# BUT we need to make that work. GRRR!
a=`echo ${proposed_PROJ_ROOT_DIR} | tr [:upper:] [:lower:]`
actual=`realpath "${BASH_SOURCE[0]}"`
actual=`dirname "${actual}"`
b=`echo "${actual}" | tr [:upper:] [:lower:]`
if [ "${a}" != "${b}" ]
then
    echo "Expected: ${proposed_PROJ_ROOT_DIR}}"
    echo "  Actual: ${actual}"
    echo "These must match"
    exit 1
fi

tmp=`realpath "${BASH_SOURCE[0]}"`
tmp=`dirname "${tmp}"`
export PROJ_HELPER_DIR="${tmp}"

if [ x"${PROJ_PYTHON_EXE}" == x"" ]
then
    echo PROJ_PYTHON_EXE is not defined. it is required.
    echo For more detail see: ${PROJ_HELPER_DIR}/docs/ALL_ABOUT_PYTHON.md
    exit 1
fi

export PROJ_VENV_DIR="${PROJ_ROOT_DIR}/.venv"

export PROJ_VSCODE_DIR="${PROJ_ROOT_DIR}/.vscode"

exec ${PROJ_PYTHON_EXE} ${PROJ_HELPER_DIR}/setup_helper.py "$@"
