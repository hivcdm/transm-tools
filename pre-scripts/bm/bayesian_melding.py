# /usr/bin/python3

# This script is to generate a batch of CDM input files. It takes a template .XML file and a parameter list called
# .bm file. The .bm file contains a list of parameter names and their corresponding distribution and a range. A sample
# of the parameter list in .bm file looks like:
#
# chance_CSW_F	    Uniform	    0.01	0.07
# prop_high_risk_M	Uniform	    0.10	0.31
# prop_high_risk_F	Beta	    0.08	0.26
#
# Same parameter names exist in the .XML template file with a prefix of "@", and the script replace them with the values
# randomly drawn by the script.
#
# Example of executing the script:
#
# python3 bayesian_melding.py -r example -o FIRST_100 -n 20 -m 5
#
# Started by: E. Surface
# Modified by: Saman Seifi, PhD
#
# Github:
# https://github.com/hsphcdm/BayesianMelding

# Essentials
import argparse
import csv
import os
import random
import shutil
from copy import deepcopy
from math import *
from os import path

# Requirements
from lxml import etree


def make_bm(run_path, output, num_batches, num_files_per_dir, copy_cepac):
    """creates a batch of xml files for Bayesian melding parameters"""

    # read the bm file and store the data
    bm_file_name = run_path + ".bm"
    bm_data = {}
    var_order = []
    with open(bm_file_name, 'r') as f:
        for line in f.readlines():
            if args.debug:
                print(line)
            line = line.strip()
            fields = line.split("\t")
            if len(fields) < 3:
                continue
            var_order.append(fields[0])
            if len(fields) == 3:
                bm_data[fields[0]] = (fields[1], fields[2], 0)
            else:
                bm_data[fields[0]] = (fields[1], fields[2], fields[3])

    make_bm_single(run_path, output, num_batches, num_files_per_dir, copy_cepac, bm_data, var_order)


def make_bm_single(run_path, output, num_batches, num_files_per_dir, copy_cepac, bm_data, var_order):
    """does bayesian melding for a single file (in a sequence or by itself)"""

    # create samples
    dir_name = ''
    num_total_files = num_files_per_dir*num_batches

    # A placeholder for storing dictionary of all BM parameters drawn randomly
    random_vars_list = []
    for i in range(num_total_files):
        random_vars = {'ID': i}
        for var in var_order:
            # the type of distribution and coefficients
            distribution_type, coeff1, coeff2 = bm_data[var]
            random_vars[var] = get_random_variable(distribution_type, coeff1, coeff2, deepcopy(random_vars))

        # Pushing the dictionary containing the BM parameters drawn randomly to a list.
        random_vars_list.append(random_vars)

        xml_file_name = run_path + ".xml"
        if not path.isfile(xml_file_name):
            break
        run_name = os.path.basename(run_path)
        if i % num_files_per_dir == 0:
            dir_name = output + "/" + run_name + "_batch_" + str(int(i / num_files_per_dir))
            os.mkdir(dir_name)

        tree = etree.parse(xml_file_name)
        # nodes that need replacing with random variables
        # looks for text fields starting with @
        replace_nodes = tree.xpath("//*[starts-with(.,'@')]")

        # the name of the variable to match in the .bm file
        for node in replace_nodes:
            node.text = str(random_vars[node.text[1:]])

        output_file_name = run_name + str(i) + ".xml"
        f = open(path.join(dir_name, output_file_name), 'wb')
        f.write(etree.tostring(tree, pretty_print=True))
        f.close()

        if copy_cepac:
            [shutil.copy(cepac_file_name, dir_name) for cepac_file_name in tree.xpath(
                "//cepacTreatmentFiles/treatmentFile/fileName/text()")]

    # This is where the .CSV file containing all the BM parameters of all batch input files are stored
    random_param_header = ['ID'] + var_order
    with open(output + '/' + 'BM_list.csv', 'w') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=random_param_header)
        writer.writeheader()
        writer.writerows(random_vars_list)


def get_random_variable(distribution_type, coeff1, coeff2, var_dict=None):
    if distribution_type == "Beta":
        return random.betavariate(float(coeff1), float(coeff2))
    elif distribution_type == "LogNormal":
        return random.lognormvariate(float(coeff1), float(coeff2))
    elif distribution_type == "Uniform":
        return random.uniform(float(coeff1), float(coeff2))
    elif distribution_type == "Integer":
        return int(random.uniform(float(coeff1), float(coeff2)))
    elif distribution_type == "Normal":
        return random.gauss(float(coeff1), float(coeff2))
    elif distribution_type == "Equation" or distribution_type == "Const":
        variables = dict(var_dict.items())
        variables.update([('sqrt', sqrt)])
        return eval(coeff1, variables)
    else:
        raise


if __name__ == '__main__':
    # Parse arguments from the command line
    parser = argparse.ArgumentParser()
    parser.add_argument('-r', '--templateXml', action='store', required=True)
    parser.add_argument('-o', '--output', action='store', required=True)
    parser.add_argument('-n', '--numBatches', action='store', default=1)
    parser.add_argument('-m', '--numFilesPerDir', action='store', default=1)
    parser.add_argument('--copyCepac', action='store_true', default=False)
    parser.add_argument('-d', '--debug', action='store_true', default=False)
    args = parser.parse_args()

    if args.debug:
        print(args)

    if args.output:
        if not os.path.isdir(args.output):
            os.makedirs(args.output)

    numBatches = int(args.numBatches)
    numFilesPerDir = int(args.numFilesPerDir)

    make_bm(args.templateXml, args.output, numBatches, numFilesPerDir, args.copyCepac)
