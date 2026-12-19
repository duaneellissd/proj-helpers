#! /bin/bash

#----------------------------------------=
# Normally an application would use this as a git-submodule.
# BUT there are times when we want to test or develop this module
# in a standalone way
#
# And we want to setup a python venv for that purpose.
#
# The toplevl module would normally do that.
# BUT now we are operating in standalone mode.
# so we have to do that.
#----------------------------------------

if [ "x${BASH_VERSION}" == x"" ]
then
    printf "This does not appear to be BASH.\n"
    printf "These scripts require BASH\n"
    exit 1
fi

# Where is this file Located?
ftmp=`realpath "${BASH_SOURCE[0]}"`
dtmp=`dirname "${ftmp}"`

proposed_PROJ_ROOT_DIR="${dtmp}"
export PROJ_HELPER_DIR="${dtmp}"

# use the common setup script.
source "${PROJ_HELPER_DIR}/setup_helper.sh"
