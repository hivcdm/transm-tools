   
    toolkit of pre/post-processing for transm
     _                        _     _  _   
    | |                      | |   (_)| |  
    | |_  _ __   __ _  _ __  | | __ _ | |_ 
    | __|| '__| / _` || '_ \ | |/ /| || __|
    | |_ | |   | (_| || | | ||   < | || |_ 
     \__||_|    \__,_||_| |_||_|\_\|_| \__|

                  v1.0

TRANKIT is repository of collection of Python and BASH scripts that cover model preparation, job submission, and post-processing for transm code.
##post-scripts
Post proceesing scripts:
###art_checks.py
This is the script to analyse the ART output from the CDM code (a.k.a `ARTRollOut.xls`). It gives out two separate `txt` files one shows checks either passed or failed `check_summary_passfail_<DEMSTR>.txt` and the other shows the numerical outputs `check_summary_numerics_<DEMSTR>.txt`. Also it generates the plots showing the outcome of simulation between 2014 and 2019 and compare to baseline data. The `<DEMSTR>` is a suffix for racial demography of interest.

An example of running the script:

    python3 art-checks.py <year> <time_step> <path_to_excel> <demographic_type>

`<year>`: is the delayed prevalence year when initial infections were seeded. e.g. 2007

`<time_step>`: is the corresponding time step to the delayed prevalence year.

`<path_to_excel>`: this is the path to the directory for the script to search for `ARTRollOut.xls` files. It will find all the excel files in subdirectories as well.

`<demographic_type>`: this is to process data of a certain racial demography. Options are: `WHITE`, `BLACK`, `HISPANIC` and `OTHER`. For total population use `TOTAL`.

an example of the script for MAMI analysis is:

    python3 art-checks.py 2007 600 . WHITE
### grab_calib_stats.py
The following script retrieves the PASS/FAIL status of the behavioral checks performed during calibration runs. It produces two output files: `CalibOutputs_list.csv`, which gathers the calculated created population characteristics (e.g. prevalence of different partnerships) and whether they passed or failed the behavioral checks; and `PassedID_list.csv`, which records the run IDs of the successful runs.

An example of running the script:

    python3 grab_calib_stats.py tests/ -o ./

which looks for results to grab in `tests/` directory and store the output file in `./`

###combine_csv.py
This small script generates an output file called `combined.csv`, which contains the input parameters selected during the Bayesian Melding process (as listed in `BM_list.csv`) and their corresponding results (as found in `CalibOutputs_list.csv`), all merged together.

This will be helpful for running learner codes where machine learning codes reconstruct passing runs!

### weights_runs.py
This script weights all passed runs after the calibration run is finished. By calling the `PassedID_list.csv` and locating passed files and look inside the population and art rollout solution files.

and example of running the script:

    python3 run-Weighter.py <arg_year> <arg_month> <arg_path_to_batch> <arg_generic_filename>

where

`<arg_year>`: is the year and the (e.g. 2007)

`<arg_month>`: is the time step that corresponds to that year (e.g. 600)

`<arg_path_to_batch>`: is path to the batch results giving the current path (e.g. results/)

`<arg_generic_filename>`: is a string to input the generic filenames. (e.g. MIAMI_test0_)
