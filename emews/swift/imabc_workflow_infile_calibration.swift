import files;
import string;
import sys;
import io;
import python;
import location;
import unix;
import emews;

import EQR;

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


string xml_template = argv("xml_template");
string transm_x = argv("transm_x");
string instances_dir = turbine_output + "/instances";
string infile_templates = emews_root + "/data/templates/INFILES_template";


// string parse_params_template = """
// import json

// param_list = json.loads('%s')
// all_params = ''
// for p_map in param_list:
//     instance = p_map.pop('ID')
//     params = '{}!{}'.format(instance, json.dumps(p_map))
//     if len(all_params) > 0:
//       all_params = '{};{}'.format(all_params, params)
//     else:
//       all_params = params
// """;

string instance_code_t = """
import json

params = json.loads('%s')
instance_id = params['ID']
""";

string stage_code_t = """
import utils
import json
import os

param_str = '%s'
template_file = '%s'
instances_dir = '%s'
infile_templates = '%s'

infiles = os.path.join(instances_dir, "infiles")
os.makedirs(infiles, exist_ok=True)

utils.stage_infiles(infile_templates, param_str, infiles)

params = utils.add_derived_params(param_str)
xml_file = utils.resolve_template(params, template_file, instances_dir)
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
app (file out, file err) run_model(file shfile, string xml_file) {
    "bash" shfile transm_x xml_file @stdout=out @stderr=err;
}



(string result) obj(string params, int me_iter, int param_iter) {
    // printf(params);
    string instance_code = instance_code_t % params;
    string instance_id = python_persist(instance_code, "str(instance_id)");
    string instance = turbine_output + "/instances/instance_%s" % instance_id;
    make_dir(instance) => {
        string out_f = instance + "/out.txt";
        string err_f = instance + "/err.txt";
        file out <out_f>;
        file err <err_f>;
        string code = stage_code_t % (params, xml_template, instance, infile_templates);
        string xml_file = python_persist(code, "xml_file");
        (out, err) = run_model(model_sh, xml_file) =>
        result = get_result(params, instance, instance_id) =>
        rm(out_f) =>
        rm(err_f);
    }
}

(void v) loop (location ME) {
    for (boolean b = true, int i = 1;
       b;
       b=c, i = i + 1)
  {
    // Gets the model parameters from the python ME algorithm
    string params = EQR_get(ME);
    // printf(params);
    boolean c;
    if (params == "DONE")
    {
        string finals =  EQR_get(ME);
        // TODO if appropriate
        // split finals string and join with "\\n"
        // e.g. finals is a ";" separated string and we want each
        // element on its own line:
        // multi_line_finals = join(split(finals, ";"), "\\n");
        string fname = "%s/final_result" % (turbine_output);
        file results_file <fname> = write(finals) =>
        printf("Writing final result to %s", fname) =>
        // printf("Results: %s", finals) =>
        v = make_void() =>
        c = false;
    } else if (params == "EQR_ABORT") {
        printf("EQR Aborted");
        string why = EQR_get(ME);
        // TODO handle the abort if necessary, e.g., write intermediate results.
        printf("%s", why) =>
        v = propagate() =>
        c = false;
    } else {
        string param_array[] = parse_json_list(params);
        string obj_results[];
    
        foreach p, j in param_array {
            obj_results[j] = obj(p, i, j);
        }

        string res = join(obj_results, ";");
        EQR_put(ME, res) => c = true;
    }
  }
}


(void o) start (int ME_rank) {
    location me_loc = locationFromRank(ME_rank);
    EQR_init_script(me_loc, algo_file) =>
    EQR_get(me_loc) =>
    EQR_put(me_loc, algo_params_file) =>
      loop(me_loc) => {
        EQR_stop(me_loc) =>
        EQR_delete_R(me_loc);
        o = propagate();
    }
}

main() {
    int ME_ranks[];
    foreach r_rank, i in r_ranks{
        ME_ranks[i] = toint(r_rank);
    }

    foreach ME_rank, i in ME_ranks {
        start(ME_rank) =>
        printf("End rank: %d", ME_rank);
    }
}
