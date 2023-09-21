#!/bin/bash

set -eu


# Set PARAM_LINE from the first argument to this script
# PARAM_LINE is the string containing the model parameters for a run.
TRANSM_X=$1

# Set EMEWS_ROOT to the root directory of the project (i.e. the directory
# that contains the scripts, swift, etc. directories and files)
XML_FILE=$2

INSTANCE_DIRECTORY=$( dirname $XML_FILE)

cd $INSTANCE_DIRECTORY

# TODO: Define the command to run the model. For example,
# MODEL_CMD="python"
MODEL_CMD="$TRANSM_X"
# TODO: Define the arguments to the MODEL_CMD. Each argument should be
# surrounded by quotes and separated by spaces. For example,
# arg_array=("$EMEWS_ROOT/python/my_model.py" "$PARAM_LINE")
arg_array=( "--cepac" "../../INFILES" "$XML_FILE" )

# Turn bash error checking off. This is
# required to properly handle the model execution
# return values and the optional timeout.
set +e
echo "Running $MODEL_CMD ${arg_array[@]}"
echo "TODO: actually run it"
# TODO: uncomment to actually run it
# "$MODEL_CMD" "${arg_array[@]}"

# TODO: move results and then delete instance dir?


# $? is the exit status of the most recently executed command (i.e the
# line above)
RES=$?
if [ "$RES" -ne 0 ]; then
	echo "---> Error in $COMMAND"
fi

