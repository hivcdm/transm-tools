import json
import os
from lxml import etree
import csv

import grab_calib_stats


def resolve_template(params_str: str, template_file, instance_dir):
    params = json.loads(params_str)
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
        status = 'PASS' if grab_calib_stats.check_pass_fail(row) else 'FAIL'

    return list(params.values()) + row[:-1] + [status]
