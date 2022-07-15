# /usr/bin/python3

# Essentials
import os
from os import path
import argparse
import math

import numpy as np
import csv

# This is the headers of the CalibStats excel output file
fields = ['ID', 'Steady Partnership Prevalence', 'Casual Partnership Prevalence', 'CSW Partnership Prevalence',
          'MSM Steady Partnership Prevalence', 'MSM Regular Partnership Prevalence', 'MSM Casual Partnership Prevalence',
          'Prop in Concurrent', 'Num Acts (per person per month)', 'Casual Partnership Prev Ratio (FtM)',
          'Prop in Concurrent Ratio (FtM)', 'Avg Num Acts Ratio (LR to HR Females)', 'Steady Partnership Prev',
          'Casual Partnership Prevalence', 'CSW Partnership Prevalence', 'MSM Steady Partnership Prev',
          'MSM Regular Partnership Prev', 'MSM Casual Partnership Prev', 'Prop In Concurrent', 'Num Acts',
          'Casual Partnership Prev Ratio (FtM)', 'Prop in Concurrent Ratio (FtM)',
          'Avg Num Acts Ratio (LR to HR Females)']


# This function creates a new column of pass/fail of the calibration run
def check_pass_fail(calib_output_row):
    if (calib_output_row[11] == calib_output_row[12] == calib_output_row[13] == calib_output_row[14] ==
        calib_output_row[15] == calib_output_row[16] == calib_output_row[17] == calib_output_row[18] == 
        calib_output_row[19] == calib_output_row[20] == calib_output_row[21] == "1"):
        return True


# Main Entry
if __name__ == '__main__':

    # Parse arguments from the command line
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', action='store', help='Directory containing results data')
    parser.add_argument('-o', '--output', action='store', help='Directory to output summary')
    parser.add_argument('--debug', action='store_true', default=False)
    args = parser.parse_args()

    data_dir = args.directory
    output_dir = args.output

    # This loop walks through from the root directory given as data_dir and finds all the output files ending with
    # -CalibStats.xls, then it extracts the ID part of the filename. For example:
    #
    #  'MIAMI_test0_345-CalibStats.xls' spits out '345'
    #  'MIAMI_test_0_0-CalibStats.xls' spits out '0'
    calib_rows = []
    calib_passed_ids = []
    for root, dirs, files in os.walk(data_dir, followlinks=True):
        for calib_file in files:
            if calib_file.endswith("-CalibStats.xls"):

                # Extracting the root name
                file_root_name = path.splitext(calib_file)[0].split("-")[0]
                # Extracting the ID
                file_id = file_root_name.split("_")[-1]

                # Now reading the file and extracting the outputs
                with open(os.path.join(root, calib_file), newline='') as opened_calib_file:
                    try:
                        opened_calib_file_reader = csv.reader(opened_calib_file, delimiter='\t')
                        calib_output_row = list(opened_calib_file_reader)[2]
                    except (Exception,):
                        print('Cannot open', calib_file, "!")
                        continue

                # Here we add the ID number to the row
                calib_output_row_with_ID = [file_id] + calib_output_row[:-1]

                # Create another column for the total pass and fail status of the calibration
                if check_pass_fail(calib_output_row):
                    calib_output_row_with_ID = calib_output_row_with_ID + ['PASS']
                    calib_passed_ids = calib_passed_ids + [[file_id]]
                else:
                    calib_output_row_with_ID = calib_output_row_with_ID + ['FAIL']

                # This is the main list storing all the calibration outputs
                calib_rows = calib_rows + [calib_output_row_with_ID]

    with open(os.path.join(output_dir, 'CalibOutputs_list.csv'), 'w') as calib_output_csv:

        # Using csv.writer method from CSV package to write the calib_rows to a file
        write_calib_input_csv = csv.writer(calib_output_csv)
        write_calib_input_csv.writerow(fields + ['Status'])
        write_calib_input_csv.writerows(calib_rows)

    # Writing all the passed IDs into a file
    calib_passed_ids.sort()
    with open(os.path.join(output_dir, 'PassedIDs_list.csv'), 'w') as calib_passed_csv:
        write_calib_passed_csv = csv.writer(calib_passed_csv)
        write_calib_passed_csv.writerows(calib_passed_ids)

