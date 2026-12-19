#! /bin/bash

if [ x"${PROJ_ROOT_DIR}" == x"" ]
then
    echo "PROJ_ROOT_DIR is not defined, it is required"
    exit 1
fi

tmp="${PROJ_ROOT_DIR}/.env"

if [ -f "${tmp}" ]
then
    echo "Reading: ${tmp}"
    # force all things in this file to be exported.
    set -a
    source "${tmp}"
    set +a
else
    echo "Nothing to do" >> /dev/null
fi

if [ x"${APP_DATA}" == x"" ]
then
    # Unix like platform.
    tmp="${PROJ_VENV_DIR}/bin/activate"
else
    # Windows is so difficult.
    tmp="${PROJ_VENV_DIR}/Scripts/activate"
fi

if [ ! -f "${tmp}" ]
then
    echo "Does the VENV exist? Cannot find activate script"
    echo "${tmp}: No such file or directory"
    exit 1
fi

echo "[wrap_python.sh] Activating: ${tmp}"
source "${tmp}"

# because we have activated, we know that
# OUR desired Python is in the front of the path.

# Pass what ever script, and what ever other options to the script.
python "${@}"
exit $?
