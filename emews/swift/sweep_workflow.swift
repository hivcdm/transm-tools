import io;
import sys;
import files;
import string;
import emews;
import python;

string emews_root = getenv("EMEWS_PROJECT_ROOT");
string turbine_output = getenv("TURBINE_OUTPUT");

file model_sh = input(emews_root+"/scripts/run_transm.sh");
file upf = input(argv("f"));
string xml_template = argv("xml_template");
string transm_x = argv("transm_x");
string instances_dir = turbine_output + "/instances";

string instance_code_t = """
import json

params = json.loads('%s')
instance_id = params['ID']
""";

string stage_code_t = """
import utils
import json

param_str = '%s'
template_file = '%s'
instances_dir = '%s'
xml_file = utils.resolve_template(json.loads(param_str), template_file, instances_dir)
""";

string result_code_t = """
import utils
import csv
import io

param_str = '%s'
calib_file = '%s'

result = utils.get_calibration_result(param_str, calib_file)
result_io = io.StringIO()
writer = csv.writer(result_io, quoting=csv.QUOTE_NONNUMERIC)
writer.writerow(result)
result_str = result_io.getvalue().strip()
""";

string header_code_t = """
import json
import grab_calib_stats

param_str = '%s'
params = json.loads(param_str)
header_list = list(params.keys()) + grab_calib_stats.fields[1:] + ['Status']
header = ','.join(header_list)
""";


// app function used to run the model
app (file out, file err) run_model(file shfile, string xml_file)
{
    "bash" shfile transm_x xml_file  @stdout=out @stderr=err;
}


// call this to create any required directories
app (void o) make_dir(string dirname) {
    "mkdir" "-p" dirname;
}

(string res) get_result(string param_str) {
    // TODO: infer the calibration file name from arguments
    // Use dummy for now
    string calib_file = "/n/holyscratch01/descudero_lab/Lab/emews_test/results/results_MIAMI_BM_10_20_2022_EXP_XXIII_194248/MIAMI_BM_10_20_2022_EXP_XXIII_194248-CalibStats.xls";
    string code = result_code_t % (param_str, calib_file);
    res = python_persist(code, "result_str");
}

// Anything that needs to be done prior to a model
// run (e.g. file creation) should be done within this
// function.
// app (void o) run_prerequisites() {
//
// }

// Iterate over each line in the upf file, passing each line 
// to the model script to run
main() {
    // run_prerequisites() => {
    string results[];
    string upf_lines[] = file_lines(upf);
    foreach s, i in upf_lines {
        string instance_code = instance_code_t % s;
        string instance_id = python_persist(instance_code, "str(instance_id)");
        string instance = turbine_output + "/instances/instance_%s" % instance_id;
        make_dir(instance) => {
            file out <instance +"/out.txt">;
            file err <instance+"/err.txt">;
            string code = stage_code_t % (s, xml_template, instance);
            printf(code);
            string xml_file = python_persist(code, "xml_file");
            (out,err) = run_model(model_sh, xml_file) =>
            results[i] = get_result(s);
        }
    }

    string header_code = header_code_t % upf_lines[0];
    string header = python_persist(header_code, "header");

    string fname = "%s/calib_results.csv" % (turbine_output);
    file results_file <fname> = write(header + "\n" + join(results, "\n") + "\n");

    // }
}
