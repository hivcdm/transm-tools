#!/bin/bash
#SBATCH -J transm # A single job name for the array
#SBATCH -n 1 # Number of cores
#SBATCH -N 1
#SBATCH -p production # Partition
#SBATCH --mem 18000 # Memory request (18Gb)
#SBATCH -t 2-00:00 # Maximum execution time (D-HH:MM)
#SBATCH -o transm_%A_%a.out # Standard output
#SBATCH -e transm_%A_%a.err # Standard error

export WORK_DIR=/nobackup/escudero_lab/${USER}/${SLURM_JOB_ID}/${SLURM_ARRAY_TASK_ID}
mkdir -pv ${WORK_DIR}
mkdir -pv ${WORK_DIR}/INFILES
echo "+----------------------------+"
echo "| SCRATCH PATHS WERE CREATED |"
echo "+----------------------------+"

cd ${WORK_DIR}
cp ${SLURM_SUBMIT_DIR}/${1}/${2}_batch_${SLURM_ARRAY_TASK_ID}/*.xml ./
cp ${SLURM_SUBMIT_DIR}/transm-v4.6.0 ./
echo "+--------------------------------------------------------+"
echo "| TRANSM BINARY AND INPUT FILE(S) WERE COPIED TO SCRATCH.|"
echo "+--------------------------------------------------------+"

# This is to copy all .in files in case the model requires multiple .in files
cp ${SLURM_SUBMIT_DIR}/INFILES/*.in INFILES/
echo "+------------------------------------------+"
echo "| ALL OF .IN FILES WERE COPIED TO SCRATCH. |" 
echo "+------------------------------------------+"

# This is for FASRC later we change to ACCRE this will get changed
module load GCC/10.2

echo "+-----------------+"
echo "| MODULES LOADED! |"
echo "+-----------------+"

# Running all of the .xml files in the directory
./transm-v4.6.0 --cepac INFILES/ ./
echo "+--------------------+"
echo "| MODEL(S) FINISHED! |"
echo "+--------------------+"

mv results_*/ ${SLURM_SUBMIT_DIR}/results
echo "+---------------------------------+"
echo "| ALL RESULTS WERE COPIED BACK TO |"
echo "+---------------------------------+"

rm -rf ${WORK_DIR}
echo "+----------------------+"
echo "| SCRATCH WAS DELETED! |"
echo "+----------------------+"
