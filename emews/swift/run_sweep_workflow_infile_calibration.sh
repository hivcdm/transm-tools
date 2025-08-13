#! /usr/bin/env bash
set -eu

if [ "$#" -ne 2 ]; then
  script_name=$(basename $0)
  echo "Usage: ${script_name} exp_id cfg_file"
  exit 1
fi

# Uncomment to turn on swift/t logging. Can also set TURBINE_LOG,
# TURBINE_DEBUG, and ADLB_DEBUG to 0 to turn off logging
# export TURBINE_LOG=1 TURBINE_DEBUG=1 ADLB_DEBUG=1
export EMEWS_PROJECT_ROOT=$( cd $( dirname $0 )/.. ; /bin/pwd )
# export EMEWS_PROJECT_ROOT="/data/escudero_lab/Lab/transm-tools/emews/"
# source some utility functions used by EMEWS in this script
source "${EMEWS_PROJECT_ROOT}/etc/emews_utils.sh"

export EXPID=$1
export TURBINE_OUTPUT=$EMEWS_PROJECT_ROOT/experiments/$EXPID
check_directory_exists

CFG_FILE=$2
source $CFG_FILE

echo "--------------------------"
echo "WALLTIME:              $CFG_WALLTIME"
echo "PROCS:                 $CFG_PROCS"
echo "PPN:                   $CFG_PPN"
echo "MEMORY PER CPU:        $CFG_MEM_PER_CPU"
echo "QUEUE:                 $CFG_QUEUE"
echo "PROJECT:               $CFG_PROJECT"
echo "LTFU_RANGES:           $CFG_LTFU_RANGES"
echo "RTC_RANGES:            $CFG_RTC_RANGES"
echo "N_SAMPLES:             $CFG_N_SAMPLES"
echo "--------------------------"

export PROCS=$CFG_PROCS
export QUEUE=$CFG_QUEUE
export PROJECT=$CFG_PROJECT
export WALLTIME=$CFG_WALLTIME
export PPN=$CFG_PPN
export TURBINE_JOBNAME="${EXPID}_job"
export TURBINE_MPI_THREAD=1 

mkdir -p $TURBINE_OUTPUT/instances
cp $CFG_FILE $TURBINE_OUTPUT/cfg.cfg

# TODO: If R cannot be found, then these will need to be
# uncommented and set correctly.
# export R_HOME=/path/to/R
# export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$R_HOME/lib

# TODO: If Python cannot be found or there are "Cannot find 
# X package" type errors then these two environment variables
# will need to be uncommented and set correctly.
# export PYTHONHOME=/path/to/python
export PYTHONPATH=$EMEWS_PROJECT_ROOT/python:$EMEWS_PROJECT_ROOT/../post-scripts/grab-calibs:$PYTHONPATH


# TODO: Set MACHINE to your schedule type (e.g. pbs, slurm, cobalt etc.),
# or empty for an immediate non-queued unscheduled run
MACHINE="$CFG_MACHINE"

if [ -n "$MACHINE" ]; then
  MACHINE="-m $MACHINE"
fi

EMEWS_EXT=$EMEWS_PROJECT_ROOT/ext/emews


TRANSM_X=$TURBINE_OUTPUT/$( basename $CFG_TRANSM_X )
# echo "TODO: uncomment transm copy: $CFG_TRANSM_X to $TRANSM_X"
cp $CFG_TRANSM_X $TRANSM_X

LTFU_RANGES=$TURBINE_OUTPUT/ltfu_ranges.csv
cp $EMEWS_PROJECT_ROOT/data/$CFG_LTFU_RANGES $LTFU_RANGES

RTC_RANGES=$TURBINE_OUTPUT/rtc_ranges.csv
cp $EMEWS_PROJECT_ROOT/data/$CFG_RTC_RANGES $RTC_RANGES

CMD_LINE_ARGS="$* -ltfu_ranges=$LTFU_RANGES --rtc_ranges=$RTC_RANGES --n_samples=$CFG_N_SAMPLES --xml_file=$CFG_XML_FILE --transm_x=$TRANSM_X"

# CMD_LINE_ARGS can be extended with +=:
# CMD_LINE_ARGS+="-another_arg=$ANOTHER_VAR"

# TODO: Some slurm machines may expect jobs to be run
# with srun, rather than mpiexec (for example). If
# so, uncomment this export.
export TURBINE_LAUNCHER=srun
export TURBINE_SBATCH_ARGS="--constraint=$CFG_CPU_CONSTRAINT --mem-per-cpu=$CFG_MEM_PER_CPU"


# TODO: Add any script variables that you want to log as
# part of the experiment meta data to the USER_VARS array,
# for example, USER_VARS=("VAR_1" "VAR_2")
USER_VARS=()
# log variables and script to to TURBINE_OUTPUT directory
log_script
# echo's anything following this to standard out
set -x
SWIFT_FILE=sweep_workflow_infile_calibration.swift
swift-t -n $PROCS $MACHINE -p \
    -I $EMEWS_EXT -r $EMEWS_EXT \
    -e TURBINE_MPI_THREAD \
    -e TURBINE_OUTPUT \
    -e EMEWS_PROJECT_ROOT \
    $EMEWS_PROJECT_ROOT/swift/$SWIFT_FILE \
    $CMD_LINE_ARGS
