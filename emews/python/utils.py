import json
import os
from lxml import etree
import csv
from typing import Dict

def check_pass_fail(calib_output_row: list) -> bool:
    if (calib_output_row[11] == calib_output_row[12] == calib_output_row[13] == calib_output_row[14] ==
        calib_output_row[15] == calib_output_row[16] == calib_output_row[17] == calib_output_row[18] == 
        calib_output_row[19] == calib_output_row[20] == calib_output_row[21] == "1"):
        return True
    else:
        return False

def add_derived_params(params_str: str) -> Dict[str, float]:
    params = json.loads(params_str)
    # print(params, flush=True)
    params['steady_part_acq_rate_hi'] = params['steady_part_acq_rate_low'] * params['high_risk_mult']
    params['reg_part_acq_rate_hi'] =  params['reg_part_acq_rate_low'] * params['high_risk_mult']
    params['casual_part_acq_rate_hi'] = params['casual_part_acq_rate_low'] * params['high_risk_mult']
    params['csw_part_acq_rate_hi'] = params['csw_part_acq_rate_low'] * params['high_risk_mult_CSW']
    params['risk_assort_white'] = 0.8 + params['risk_assortivity'] * 0.1
    params['risk_assort_black'] = 0.74 + params['risk_assortivity'] * 0.04
    params['risk_assort_hispanic'] = 0.5 + params['risk_assortivity'] * 0.14
    params['risk_assort_other'] = params['risk_assort_white']
    return params


def resolve_template(params: Dict, template_file, instance_dir):
    tree = etree.parse(template_file)
    nodes_to_replace = tree.xpath("//*[starts-with(.,'@')]")
    for node in nodes_to_replace:
        node.text = str(params[node.text[1:]])

    basename = os.path.basename(template_file)
    fname = os.path.join(instance_dir, f'{basename[:-4]}_{params["ID"]}.xml')
    with open(fname, 'wb') as fout:
        fout.write(etree.tostring(tree, pretty_print=True))

    return fname

def get_calibration_result(params_str, calib_file):
    params = json.loads(params_str)
    with open(calib_file) as fout:
        reader = csv.reader(fout, delimiter='\t')
        row = list(reader)[2]
        status = 'PASS' if check_pass_fail(row) else 'FAIL'

    return list(params.values()) + row[:-1] + [status]

