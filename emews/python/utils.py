import json
import jinja2
# from lxml import etree
import os
import xml.etree.ElementTree as ET
from xml.dom import minidom

import csv
from typing import Dict, Any
import glob
import numpy as np


def sample(fnames, rng: np.random.Generator, n) -> list[Dict[str, float]]:
    samples: list[Dict[str, float]] = [{} for _ in range(n)]
    for fname in fnames:
        with open(fname) as fin:
            reader = csv.reader(fin)
            # skip header
            next(reader)

            for row in reader:
                pname = row[0].strip()
                min = float(row[1])
                max = float(row[2])
                vals = rng.uniform(min, max, n)
                for i in range(vals.shape[0]):
                    samples[i][pname] = float(vals[i])
    return samples


def samples2upf(samples: list[Dict[str, float]], upf: str):
    with open(upf, "w") as fout:
        for sample in samples:
            fout.write(f"{json.dumps(sample)}\n")


def create_infiles_upf(ltfu_file: str, rtc_file: str, n: int, upf_file: str):
    rng = np.random.default_rng(42)
    fnames = [ltfu_file, rtc_file]
    samples = sample(fnames, rng, n)
    samples2upf(samples, upf_file)


def stage_infiles(infile_templates: str, params: str, output_dir: str):
    context = json.loads(params)
    loader = jinja2.FileSystemLoader(infile_templates)
    env = jinja2.Environment(loader=loader)
    # template = env.get_template("63M_14_B44m_EXP4.in")
    for name in env.list_templates():
        template = env.get_template(name)
        out_f = os.path.join(output_dir, template.name)
        template.stream(context).dump(out_f)


def check_pass_fail(calib_output_row: list) -> bool:
    if (calib_output_row[11] == calib_output_row[12] == calib_output_row[13] == calib_output_row[14] ==
        calib_output_row[15] == calib_output_row[16] == calib_output_row[17] == calib_output_row[18] == 
        calib_output_row[19] == calib_output_row[20] == calib_output_row[21] == "1"):
        return True
    else:
        return False
    
def calc_targets(year: int, demographic: str, measurement_file_ARTRollOut: str, measurement_file_Population: str):
    """
    This function calculates the target value based on the year, demographic, and measurement file.
    For demonstration purposes, let's assume it reads a specific value from the measurement file.
    """
    month_of_year_2007 = 603
    
    demographic_map = {
        "male": (50, 12),
        "female": (51, 11),
        "white": (55, 18),
        "black": (58, 16),
        "hispanic": (57, 19)
    }
    ARTFile_coll_num, Population_coll_num = demographic_map.get(demographic, (None, None))
    
    # Open the ARTRollOut file and read the data
    with open(measurement_file_ARTRollOut, 'r') as art_file:
        art_reader = csv.reader(art_file, delimiter='\t')
        art_data = list(art_reader)
    
    # Find the base row for 2007 and sum the next 14 rows for the given year
    base_row = month_of_year_2007 + (year - 2007) * 12
    try:
        art_sum = sum(float(art_data[base_row + i][ARTFile_coll_num]) for i in range(14))
    except IndexError:
        # Return a fictitious high value if the row doesn't exist 
        # [Short Circuiting the IMABC with a high value due to FAILING behabvior checks]
        return 999_999
    
    # Open the Population file and read the data
    with open(measurement_file_Population, 'r') as pop_file:
        pop_reader = csv.reader(pop_file, delimiter='\t')
        pop_data = list(pop_reader)
    
    # Find the population value for the given year
    try:
        pop_value = float(pop_data[year - 2007][Population_coll_num])
    except IndexError:
        # Return a fictitious high value if the row doesn't exist 
        # [Short Circuiting the IMABC with a high value due to FAILING behabvior checks]
        return 999_999
    
    # Calculate the target value
    target_value = (art_sum / pop_value) * 100_100
    
    return target_value

def return_targets(instance_results_dir):
    years = [2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023] # need to drop 2020
    demographics = ["male", "female", "white", "black", "hispanic"]

    results = {}

    measurement_file_ARTRollOut = glob.glob(os.path.join(instance_results_dir, "*-ARTRollout.xls"))[0]
    measurement_file_Population = glob.glob(os.path.join(instance_results_dir, "*-Population.xls"))[0]

    for year in years:
        for demo in demographics:
            name = f"{demo}_{year}"
            target_value = calc_targets(year, demo, measurement_file_ARTRollOut, measurement_file_Population)
            results[name] = target_value

    # ensure valid JSON string
    return json.dumps(results)

def add_derived_params(params_str: str) -> Dict[str, float]:
    params = json.loads(params_str)
    # print(params, flush=True)
    params['steady_part_acq_rate_hi'] = params['steady_part_acq_rate_low'] * params['high_risk_mult']
    params['reg_part_acq_rate_hi'] =  params['reg_part_acq_rate_low'] * params['high_risk_mult']
    params['casual_part_acq_rate_hi'] = params['casual_part_acq_rate_low'] * params['high_risk_mult']
    params['csw_part_acq_rate_hi'] = params['csw_part_acq_rate_low'] * params['high_risk_mult_CSW']
    # params['risk_assort_white'] = 0.8 + params['risk_assortivity'] * 0.1
    # params['risk_assort_black'] = 0.74 + params['risk_assortivity'] * 0.04
    # params['risk_assort_hispanic'] = 0.5 + params['risk_assortivity'] * 0.14
    # params['risk_assort_other'] = params['risk_assort_white']
    return params

# def resolve_template(params: Dict, template_file, instance_dir):
#     tree = etree.parse(template_file)
#     nodes_to_replace = tree.xpath("//*[starts-with(.,'@')]")
#     for node in nodes_to_replace:
#         node.text = str(params[node.text[1:]])

#     basename = os.path.basename(template_file)
#     fname = os.path.join(instance_dir, f'{basename[:-4]}_{params["ID"]}.xml')
#     with open(fname, 'wb') as fout:
#         fout.write(etree.tostring(tree, pretty_print=True))

#     return fname




def resolve_template(params: Dict[str, Any], template_file: str, instance_dir: str) -> str:
    tree = ET.parse(template_file)
    root = tree.getroot()

    # lxml XPath equivalent of: "//*[starts-with(.,'@')]"
    # Your code effectively assumes node.text is exactly "@KEY".
    for elem in root.iter():
        if elem.text is None:
            continue
        txt = elem.text.strip()
        if not txt.startswith("@"):
            continue

        key = txt[1:]  # drop leading "@"
        if key not in params:
            raise KeyError(
                f"Template placeholder '{txt}' refers to missing param '{key}'. "
                f"Template file: {template_file}"
            )

        elem.text = str(params[key])

    basename = os.path.basename(template_file)
    fname = os.path.join(instance_dir, f'{basename[:-4]}_{params["ID"]}.xml')

    # Write pretty-printed XML (minidom adds an XML declaration by default)
    xml_bytes = ET.tostring(root, encoding="utf-8")
    pretty = minidom.parseString(xml_bytes).toprettyxml(indent="  ", encoding="utf-8")

    with open(fname, "wb") as fout:
        fout.write(pretty)

    return fname

def get_calibration_result(params_str, instance_results_dir):
    params = json.loads(params_str)
    result = return_targets(instance_results_dir)
    return result
    # with open(calib_file) as fout:
    #     reader = csv.reader(fout, delimiter='\t')
    #     row = list(reader)[2]
    #     status = 'PASS' if check_pass_fail(row) else 'FAIL'

    #return list(params.values()) + row[:-1] + [status]

