import files;
import string;
import sys;
import io;
import python;
import location;
import unix;
import emews;


// deletes the specified directory
app (void o) rm_dir(string dirname) {
  "rm" "-rf" dirname;
}

// deletes the specified directories
app (void o) rm_dirs(file dirnames[]) {
  "rm" "-rf" dirnames;
}

string emews_root = getenv("EMEWS_PROJECT_ROOT");
string turbine_output = getenv("TURBINE_OUTPUT");

string resident_work_ranks = getenv("RESIDENT_WORK_RANKS");
string r_ranks[] = split(resident_work_ranks,",");

string algo_file = argv("algo_file");
string algo_params_file = argv("algo_params_file");

file model_sh = input(emews_root+"/scripts/run_transm_infile_calibration.sh");

string xml_file = argv("xml_file");
string transm_x = argv("transm_x");
string instances_dir = turbine_output + "/instances";
string infile_templates = emews_root + "/data/templates/INFILES_template";
string ltfu_ranges = argv("ltfu_ranges");
string rtc_ranges = argv("rtc_ranges");
string n_samples = argv("n_samples");


string upf_code_t = """
import utils

ltfu_file = "%s"
rtc_file = "%s"
n = %s
upf_file = "%s"

utils.create_infiles_upf(ltfu_file, rtc_file, n, upf_file)
""";


string stage_code_t = """
import utils
import json
import os
import shutil

param_str = '%s'
instances_dir = '%s'
infile_templates = '%s'

infiles = os.path.join(instances_dir, "infiles")
os.makedirs(infiles, exist_ok=True)

utils.stage_infiles(infile_templates, param_str, infiles)
shutil.copyfile("%s", os.path.join(instance_dir, "input.xml"))
""";

string result_code_t = """
import utils
import csv
import io

param_str = '%s'
instance_results_dir = '%s'

result = utils.get_calibration_result(param_str, instance_results_dir)
result_str = result
""";

string header_code_t = """
import json
import grab_calib_stats

param_str = '%s'
params = json.loads(param_str)
header_list = list(params.keys()) + grab_calib_stats.fields[1:] + ['Status']
header = ','.join(header_list)
""";


// call this to create any required directories
app (void o) make_dir(string dirname) {
    "mkdir" "-p" dirname;
}

app (void o) rm(string filename) {
    "rm" filename;
}

(string res) get_result(string param_str, string instance, string instance_id) {
    // TODO: infer the calibration file name from arguments
    // Use dummy for now
    string instance_results_dir = instance + "/results_template_%s" % instance_id;
    // string calib_file = instance_results_dir + "/template_%s-CalibStats.xls" % instance_id;
    string code = result_code_t % (param_str, instance_results_dir);
    res = python_persist(code, "result_str");
}


// app function used to run the model
app (file out, file err) run_model(file shfile, string instance) {
    "bash" shfile transm_x instance @stdout=out @stderr=err;
}



// (string result) obj(string params, int me_iter, int param_iter) {
//     // printf(params);
//     string instance_code = instance_code_t % params;
//     string instance_id = python_persist(instance_code, "str(instance_id)");
//     string instance = turbine_output + "/instances/instance_%s" % instance_id;
//     make_dir(instance) => {
//         string out_f = instance + "/out.txt";
//         string err_f = instance + "/err.txt";
//         file out <out_f>;
//         file err <err_f>;
//         string code = stage_code_t % (params, instance, infile_templates);
//         python_persist(code, "str(0)") =>
//         (out, err) = run_model(model_sh, instance) =>
//         result = get_result(params, instance, instance_id) =>
//         rm(out_f) =>
//         rm(err_f);
//     }
// }

(string upf_file) run_prerequisites() {
    string uf = turbine_output + "/upf.txt";
    string upf_code = upf_code_t % (ltfu_ranges, rtc_ranges, n_samples, uf);
    python_persist(upf_code, "str(0)") =>
    upf_file = uf;
}

main() {
    string upf = run_prerequisites() => {
    string results[];
    string upf_lines[] = file_lines(input(upf));
    foreach s, i in upf_lines {
        string instance = turbine_output + ("/instances/instance_%d" % i);
        make_dir(instance) => {
            file out <instance +"/out.txt">;
            file err <instance+"/err.txt">;
            string code = stage_code_t % (s, instance, infile_templates, xml_file);
            python_persist(code, "str(0)") =>
            (out,err) = run_model(model_sh, instance) =>
            results[i] = s; // get_result(s);
        }
    }
    
    printf("%d", size(results));
    // string header_code = header_code_t % upf_lines[0];
    // string header = python_persist(header_code, "header");

    // string fname = "%s/calib_results.csv" % (turbine_output);
    // file results_file <fname> = write(header + "\n" + join(results, "\n") + "\n");
    }

}
