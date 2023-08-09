   
    toolkit of pre/post-processing for TRANSM
     _                                       _              _     
    | |_ _ __ __ _ _ __  ___ _ __ ___       | |_ ___   ___ | |___ 
    | __| '__/ _` | '_ \/ __| '_ ` _ \ _____| __/ _ \ / _ \| / __|
    | |_| | | (_| | | | \__ \ | | | | |_____| || (_) | (_) | \__ \
     \__|_|  \__,_|_| |_|___/_| |_| |_|      \__\___/ \___/|_|___/
                                                              
                  v1.0

transm-tools is a repository containing a collection of Python and BASH scripts designed to facilitate model preparation, job submission, pre-processing and post-processing models for the [TRANSM](https://github.com/hsphcdm/transm) code. Please click the links for instructions of how to use these scripts.

### [Post Processing Tools](post-scripts/README.md) 

#### Analysing ART Outcome with [art_checks.py](post-scripts/art-checks/): 

The script serves as a post-processing tool to analyze simulation results concerning the ART (Antiretroviral Therapy) care and treatment continuum. These simulation results are initially stored in Excel files; however, the code reads them as text files to facilitate parsing. The data is presented in a tabular format, providing statistics on the number of individuals in care, the number of individuals with suppressed viral load, and the number of people enrolled in treatment within the last month.

The data represents monthly changes spanning a 100-year period. The primary purpose of the code is to aggregate this data to an annual level and then compare it to baseline data from 2014-2020, expressed as ratios.

To visualize the comparison, the code generates plots of the simulation results against the baseline data for different demographic groups. These groups include men, women, white, Hispanic, and black populations. Moreover, the code assesses whether any simulated results for a specific year and demographic group have passed or failed within a 10 percent range of the baseline.

#### Grabbing Calibration Status with [grab_calib_stats.py](post-scripts/grab-calibs/):

The code is a Python script designed to grab finished runs from a the results directory, using a command-line argument, and produce an output file containing the summary of status of each run and whther they passed or failed the step known as "behavroial check". The process involves walking through the designated directory, extracting relevant output files, and collecting specific data from these files, which is then written to an output file.

The extracted data is written to an output file named `CalibOutputs_list.csv`, and the IDs of the runs that passed calibration are written to another output file named `PassedIDs_list.csv`. These output files are later used to weight the passed runs based on calibration points or create sets of re-runs for further analysis.

#### Combining input parameters with behavioral checks with [grab_calib_stats.py](post-scripts/grab-calibs/):

The purpose of this concise script is to create a file named "combined.csv," which consolidates the input parameters selected in the Bayesian Melding process (listed in BM_list.csv) and their corresponding results (found in CalibOutputs_list.csv).

Having this combined file will prove beneficial for executing [lerarner](pre-script/learner) code, where a machine learning algorithm can reconstruct successful runs without running large calibration jobs!

#### Calibrating with [weights_runs.py](post-scripts/weighting/):

This script represents the concluding phase of calibrated run identification. It assigns ranks or weights to the runs by calculating their Euclidean distance from the calibration points. These calibration points are derived from the HIV positive rates in Miami-Dade for the period 2014-2021, categorized by gender and demographics. 

### [Pre Processing Tools](pre-scripts/README.md) 

#### Monte Carlo Pre-Processing Parameter Exploration with [bayesian_melding.py](pre-scripts/bm/)
This pre-processing script is designed to generate sets of batches, each containing a few TRANSM model input files. The script employs random sampling from user selected distributions to select values for uncertain input parameters, commonly referred to as BM parameters. The specifications for these parameters, including their ranges and distributions (which may be uniform), are defined within an input `.bm` file.

Using the values drawn from the distributions, the script populates the corresponding parameters, identified with names starting with '@', in the template `.XML` file of the same name.

As part of its functionality, the script also creates a file named `BM_list.csv`, which provides a summary of all the generated files and their respective values for each BM parameter.

Once this pre-processing step is complete, these parameter combinations can be utilized in a Monte Carlo simulation or Bayesian analysis. The simulation's outcomes can then be evaluated against specific criteria to assess the model's performance and determine the optimal ranges and distributions for the parameters that meet the desired criteria.
#### Optimizing Model Calibration with Active Learning with [learner.py](pre-scripts/learner)

`learner.py` is a powerful pieace of code designed to optimize TRANSM model calibration using the principles of Active Learning. Leveraging a carefully selected subset of successful Monte Carlo simulations, this intelligent code trains a machine learning model to comprehend the intricate relationships between input parameters and favorable outcomes.

By harnessing the knowledge gained from a smaller set of runs, `learner.py` efficiently generates candidate input files that are strategically chosen to explore the most promising areas of the parameter space. This iterative approach drastically reduces the number of required simulations while substantially increasing the likelihood of identifying additional successful runs.

### [Slurm Scripts Tools](slurm-scripts/README.md)

Look at the read the [README.md](slurm-scripts/README.md)