# /usr/bin/python3
# This script grabs all the passed runs on behavioral checks and place them in a separate directories for a complete
# if necessary.
#
# Example:
# python3 grab_passed_runs.py -g example -i /home/saman/Codes/hiv-CDM/B-Melder/example/FIRST_100 -o ./ -f PASSED_RUNS

# Essentials
import os
from os import path
import math
import shutil
import argparse

import numpy as np
import pandas as pd

# Extracting run ID
def extracting_id(extension, generic, filename):
    removed_extension_filename = filename.split('_')[-1].replace(extension, '')
    return int(removed_extension_filename.replace(generic, ''))


if __name__ == '__main__':

    # Parse arguments from the command line
    parser = argparse.ArgumentParser()
    parser.add_argument('-g', '--template', action='store', help='The template filename used for creating runs.')
    parser.add_argument('-i', '--input', action='store', help='Path to all the .xml input run files.')
    parser.add_argument('-o', '--output', action='store', help='Path to create the directory for copying passed runs.')
    parser.add_argument('-f', '--directory', action='store', help='Directory name for putting passed runs')
    args = parser.parse_args()

    template_filename = args.template
    path_to_runs = args.input
    path_to_pass_runs = args.output
    file_ext = '.xml'
    passed_directory = args.directory

    complete_path_to_passed_runs = os.path.join(path_to_pass_runs, passed_directory)
    os.mkdir(complete_path_to_passed_runs)

    passed_ids = pd.read_csv("PassedIDs_list.csv")
    passed_id_list = passed_ids["passed_id"].tolist()
    batch_size = math.ceil(len(passed_id_list) / 5) # Finding numbers of batches
    batch_directories_list = []
    for i in range(0, batch_size):
        batch_directory = os.path.join(complete_path_to_passed_runs, template_filename + "_batch_" + str(i))
        os.mkdir(batch_directory)
        batch_directories_list.append(batch_directory)

    # This walks through all the runs and grab the passed ones
    file_counts = 0
    for root, dirs, files in os.walk(path_to_runs):
        for run_filename in files:
            if run_filename.endswith(file_ext):
                for id_num in passed_id_list:
                    if id_num == extracting_id(file_ext, template_filename, run_filename):
                        shutil.copy2(os.path.join(root, run_filename), batch_directories_list[int(file_counts/5)])
                        file_counts = file_counts + 1
