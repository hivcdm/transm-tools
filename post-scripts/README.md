## Post Processing Tools

### art_checks.py

This script analyzes the ART output from the TRANSM code, also known as `ARTRollOut.xls`. It generates two separate txt files, one indicating whether checks have passed or failed (`check_summary_passfail_<demographic_type>.txt`), and the other displaying the numerical outputs (`check_summary_numerics_<demographic_type>.txt`). In addition, the script creates plots that show the simulation results between 2014 and 2020 and compares them to baseline data. The `<demographic_type>` suffix corresponds to the racial demography of interest.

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

### combine_csv.py

This small script generates an output file called `combined.csv`, which contains the input parameters selected during the Bayesian Melding process (as listed in `BM_list.csv`) and their corresponding results (as found in `CalibOutputs_list.csv`), all merged together.

This will be helpful for running learner codes where machine learning codes reconstruct passing runs!

### weights_runs.py

This script weights all passed runs after the calibration run is finished. By calling the `PassedID_list.csv` and locating passed files and look inside the population and art rollout solution files.

and example of running the script:

    python3 weights_run.py <arg_year> <arg_month> <arg_path_to_batch> <arg_generic_filename>

where

`<arg_year>`: is the year and the (e.g. 2007)

`<arg_month>`: is the time step that corresponds to that year (e.g. 600)

`<arg_path_to_batch>`: is path to the batch results giving the current path (e.g. results/)

`<arg_generic_filename>`: is a string to input the generic filenames. (e.g. MIAMI_test0_)

an example of the script for MAMI analysis is:

    python3 weights_run.py 2007 600 test/ MIAMI_test_
