## Job Submission and Scheduling Tools
These sets of scripts are created for Harvard's computing cluster FASRC, but it should work with any slurm scheduler such as Vanderbilt's ACCRE.
### transm_array.sbatch
This script is used to submit transm runs in Harvard's FASRC slurm taking advantage of job array. For using the script you should have the transm binary copied in the directory (e.g `transm-v.4.6.0`). Also the directory `INFILES` where all of the `.in` files reside should exist. The scripts takes two argumnts `<name_of_template_file>` and `<path_to_put_batches>`. These two arguments are set in the [B-Melder](https://github.com/hsphcdm/B-Melder) tool:
    
    sbatch --array=0-20 transm_array.sbatch <path_to_put_batches> <name_of_template_file>
    
For example:

    sbatch -array=0-9 transm_array.sbatch MIA_1K MIAMI_test0_
  
submits all the follwing batch jobs at the following directories:

    ./MIA_1K/MIAMI_test0__batch_0
    ./MIA_1K/MIAMI_test0__batch_1
    ./MIA_1K/MIAMI_test0__batch_2
    ./MIA_1K/MIAMI_test0__batch_3
    ./MIA_1K/MIAMI_test0__batch_4
    ./MIA_1K/MIAMI_test0__batch_5
    ./MIA_1K/MIAMI_test0__batch_6
    ./MIA_1K/MIAMI_test0__batch_7
    ./MIA_1K/MIAMI_test0__batch_8
    ./MIA_1K/MIAMI_test0__batch_9
    
Results of completed runs then copied to `results` directory.

### submit_n.sh
This script submits ten jobs at a time to the cluster. Only takes one argment. For example:

    bash submit_tens.sh 2000
   
submits 2000 runs with batch IDs from 0 to 1999.

### grab_passed_runs.py
This script grabs all the runs passed the behavioral checks

Example:

    python3 grab_passed_runs.py -g <template_name> -i <path_to_runs> -o <path_to_results> -f <directory_to_save_results>
    
### find_failed_ids.py
This script finds all the job IDs that were failed during submission by the scheduler. The output can be used to resubmit the jobs using the same `transm_array.sbatch` script.

Example:

    sbatch -array=34,57,78,86 transm_array.sbatch MIA_1K MIAMI_test0_
