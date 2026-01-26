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
# echo "PROJECT:               $CFG_PROJECT"
echo "ME CONFIG FILE:        $CFG_ALGO_PARAMS_FILE"
echo "--------------------------"

ALGO_PARAMS=$EMEWS_PROJECT_ROOT/$CFG_ALGO_PARAMS_FILE

echo "------ME CONFIG-----------"
cat $ALGO_PARAMS
echo "--------------------------"

export PROCS=$CFG_PROCS
# export QUEUE=$CFG_QUEUE
# export PROJECT=$CFG_PROJECT
export WALLTIME=$CFG_WALLTIME
export PPN=$CFG_PPN
export TURBINE_JOBNAME="${EXPID}_job"
export TURBINE_MPI_THREAD=1

# --- ACCRE + ComputeCanada OpenMPI: force PMI2 and avoid pmix-ext3x ---
export OMPI_MCA_pmix=^ext3x
export SLURM_MPI_TYPE=pmi2



# If your HPC system aborts with a fork() related error when trying to run the job,
# uncomment this export, and add "-e RDMAV_FORK_SAFE" to the swift-t arguments
# at the end this file.
# export RDMAV_FORK_SAFE=1

mkdir -p $TURBINE_OUTPUT
cp $CFG_FILE $TURBINE_OUTPUT/cfg.cfg

# TODO: If R cannot be found, then these will need to be
# uncommented and set correctly.
# export R_HOME=/path/to/R
# export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$R_HOME/lib

# EQ/R location
EQR=/data/escudero_lab/sfw/gcc-11.3.0/openmpi-4.1.4/swift-t-04012024/turbine/ext/eqr

# TODO: If Python cannot be found or there are "Cannot find 
# X package" type errors then these two environment variables
# will need to be uncommented and set correctly.
# export PYTHONHOME=/path/to/python
# post-scripts/grab-calibs
export PYTHONPATH=$EMEWS_PROJECT_ROOT/python:$EMEWS_PROJECT_ROOT/../post-scripts/grab-calibs:$PYTHONPATH

# Resident task workers and ranks
export TURBINE_RESIDENT_WORK_WORKERS=1
export RESIDENT_WORK_RANKS=$(( PROCS - 2 ))

# TODO: Set MACHINE to your schedule type (e.g. pbs, slurm, cobalt etc.),
# or empty for an immediate non-queued unscheduled run
MACHINE="slurm"

if [ -n "$MACHINE" ]; then
  MACHINE="-m $MACHINE"
fi

EMEWS_EXT=$EMEWS_PROJECT_ROOT/ext/emews

# Copies ME config file to experiment directory
FNAME=$(basename $ALGO_PARAMS)
ALGO_PARAMS_CP=$TURBINE_OUTPUT/$FNAME
cp $ALGO_PARAMS $ALGO_PARAMS_CP


SRC_TARGETS_FILE=$EMEWS_PROJECT_ROOT/$CFG_TARGETS
DST_TARGETS_FILE=$TURBINE_OUTPUT/targets.csv
cp $SRC_TARGETS_FILE $DST_TARGETS_FILE

PRIORS_FILE_SOURCE=$EMEWS_PROJECT_ROOT/$CFG_PRIORS
PRIORS_FILE=$TURBINE_OUTPUT/priors.csv
cp $PRIORS_FILE_SOURCE $PRIORS_FILE

ALGO_R_FILE=$EMEWS_PROJECT_ROOT/R/imabc.R
AR_FILE=$TURBINE_OUTPUT/algo.R
cp $ALGO_R_FILE $AR_FILE

ALGO_PARAMS_FILE=$EMEWS_PROJECT_ROOT/$CFG_ALGO_PARAMS_FILE
AP_FILE=$TURBINE_OUTPUT/algo.params.R
# cp $ALGO_PARAMS_FILE $AP_FILE
source "${EMEWS_PROJECT_ROOT}/etc/algo_params_utils.sh"
resolve_algo_params $ALGO_PARAMS_FILE $AP_FILE

echo -e "\n--- SKIPPING COPYING INFILES. UNCOMMENT WHEN READY --\n"
cp -r $CFG_INFILES $TURBINE_OUTPUT

TRANSM_X=$TURBINE_OUTPUT/$( basename $CFG_TRANSM_X )
# echo "TODO: uncomment transm copy: $CFG_TRANSM_X to $TRANSM_X"
cp $CFG_TRANSM_X $TRANSM_X
XML_TEMPLATE=$TURBINE_OUTPUT/template.xml
cp $EMEWS_PROJECT_ROOT/$CFG_XML_TEMPLATE $XML_TEMPLATE

CMD_LINE_ARGS="$* -algo_file=$AR_FILE -algo_params_file=$AP_FILE "
CMD_LINE_ARGS+="-xml_template=$XML_TEMPLATE -transm_x=$TRANSM_X"

# CMD_LINE_ARGS can be extended with +=:
# CMD_LINE_ARGS+="-another_arg=$ANOTHER_VAR"

# TODO: Some slurm machines may expect jobs to be run
# with srun, rather than mpiexec (for example). If
# so, uncomment this export.
export TURBINE_LAUNCHER="srun --mpi=pmi2"
export TURBINE_SBATCH_ARGS="--constraint=$CFG_CPU_CONSTRAINT --mem-per-cpu=$CFG_MEM_PER_CPU"
if [[ -n "${CFG_ACCOUNT:-}" ]]; then
  export TURBINE_SBATCH_ARGS="--account=$CFG_ACCOUNT $TURBINE_SBATCH_ARGS"
fi

# TODO: Add any script variables that you want to log as
# part of the experiment meta data to the USER_VARS array,
# for example, USER_VARS=("VAR_1" "VAR_2")
USER_VARS=()
# log variables and script to to TURBINE_OUTPUT directory
log_script
# echo's anything following this to standard out
set -x
SWIFT_FILE=imabc_workflow.swift
swift-t -n $PROCS $MACHINE -p -I $EQR -r $EQR \
    -I $EMEWS_EXT -r $EMEWS_EXT \
    -e TURBINE_MPI_THREAD \
    -e TURBINE_OUTPUT \
    -e EMEWS_PROJECT_ROOT \
    -e PYTHONPATH \
    $EMEWS_PROJECT_ROOT/swift/$SWIFT_FILE \
    $CMD_LINE_ARGS
