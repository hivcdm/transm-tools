   
    toolkit of pre/post-processing for transm
     _                        _     _  _   
    | |                      | |   (_)| |  
    | |_  _ __   __ _  _ __  | | __ _ | |_ 
    | __|| '__| / _` || '_ \ | |/ /| || __|
    | |_ | |   | (_| || | | ||   < | || |_ 
     \__||_|    \__,_||_| |_||_|\_\|_| \__|

                  v1.0

TRANKIT is repository of collection of Python and BASH scripts that cover model preparation, job submission, and post-processing for transm code.

### [Post Processing Tools](post-scripts/README.md) 

#### Analysing ART Outcome with art_checks.py: 

The script is a post-processing tool for analyzing simulation results related to ART care and treatment continuum. The simulation results are stored in Excel files, but the code reads them as text files for easier parsing. The data is in a tabular format with statistics on the number of people in care, the number of people with suppressed viral load, and the number of people enrolled in treatment within the last month. The data represents monthly changes over a 100-year period, and the code is designed to aggregate the data to a yearly level and compare it to baseline data from 2014-2020 in the form of ratios.

The code generates plots of the simulation results compared to baseline data for various demographic groups, including men, women, white, Hispanic, and black populations. Additionally, the code indicates whether any simulated results for a specific year and demographic group have passed or failed within a 10 percent distance from the baseline.

#### Grabbing Calibration Status with grab_calib_stats.py:
The code is a python script that takes input from a command line argument, processes the data in the specified directory and generates an output file with calibration statistics of the model runs. The code walks through the specified directory, extracts the relevant output files, extracts specific data from those files and writes the extracted data to an output file.

The code has one function named `check_pass_fail`, which takes a row of calibration data as input and checks whether the calibration run passed or failed based on specific criteria. The function returns True if the run passed, otherwise False.

The code starts by parsing command line arguments using the `argparse` module. The directory containing the model output files is specified as a positional argument, and the directory to output the summary file is specified using the optional argument `-o`.

The code then uses the os module to walk through the specified directory and find all files with the name format `*-CalibStats.xls`. It then extracts the ID part of the filename, reads the file, extracts the relevant data, and adds the ID and pass/fail status to the output list.

Finally, the code writes the extracted data to an output file named `CalibOutputs_list.csv` and writes the IDs of the runs that passed calibration to an output file named `PassedIDs_list.csv`. The output files are written to the directory specified by the `-o` argument.
