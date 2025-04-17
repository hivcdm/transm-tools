# EMEWS Workflows README #

Requirements:

1. Python enabled Swift-t installation
2. Python lxml package

## Directory Structure ##

The project consists of the following directories:

```
emews/
  data/
  ext/
  etc/
  python/
    test/
  R/
    test/
  scripts/
  swift/
  README.md
```
The directories are intended to contain the following:

 * `data` - model input etc. data
 * `etc` - additional code used by EMEWS
 * `ext` - swift-t extensions such as eqpy, eqr
 * `python` - python code (e.g. model exploration algorithms written in python)
 * `python/test` - tests of the python code
 * `R` - R code (e.g. model exploration algorithms written R)
 * `R/test` - tests of the R code
 * `scripts` - any necessary scripts (e.g. scripts to launch a model), excluding
    scripts used to run the workflow.
 * `swift` - swift code

## Vanderbilt ##

Before running these workflows, the environment needs to be sourced
to load the various required modules, put swift-t in the PATH and
set R's library path to the shared location.

```bash
$ source /data/escudero_lab/env/swift-t-env.sh
```

NOTE: Pre-loading modules in `.bashrc` will cause conflict and workflows will fail. 

This will load GCC/11.3.0, OpenMPI/4.1.4, Python-bundle/3.10.4, and R/4.2.1, and
add the swift-t binary location (`/data/escudero_lab/sfw/gcc-11.3.0/openmpi-4.1.4/swift-t-04012024/bin`) to the PATH. Lastly, it sets `R_LIBS_USER` to `/data/escudero_lab/R/4.2.1` allowing R to find packages in the shared location. 

## Sweep Workflow ##

The sweep workflow reads in an "unrolled parameter file" (UPF) where
each line in the file contains a set of parameters to run. The parameter
sets are run concurrently to the extent the resource allows (e.g., if 
running on 2 nodes with 72 processes available, 70 concurrent runs 
are possible, assuming enough memory). Using `grab_calib_stats.check_pass_file`,
the output of each run is assigned `PASS` or `FAIL`. This status, the
input parameters, and the `CalibStats` output for each run is written
to a `calib_results.csv` files.

The intention is that the `BM_list.csv` file produced by 
the `baysian_melding` code can be used to create the UPF file.
Each row in the csv file becomes a JSON map in the UPF file 
using the following code:

```python
import csv
import json

f = '../data/upf/BM_list.csv'
fo = '../data/upf/BM_list.txt'

def cast(pname, val):
    if pname == 'ID':
        return int(val)
    else:
        return float(val)

with open(f) as fin:
    reader = csv.reader(fin)
    header = next(reader)
    with open (fo, 'w') as fout:
        for row in reader:

            line = {header[i]: cast(header[i], val) for i, val in enumerate(row)}
            fout.write(f'{json.dumps(line)}\n')
```

### Sweep Workflow Files ###

* `swift/run_sweep_workflow.sh` - a bash script used to configure the sweep, and submit it to the resource.
This replaces sbatch script submission.
* `swift/sweep_workflow.swift` - a swift-t script that takes the upf file as input, and concurrently
performs transm runs using each line of the upf as input. More specifically, the script does the following,
for each line of parameter input.

  1. Creates an instance directory associated with the `ID` of the input line.
  2. Creates an input XML file in the instance directory by resolving the template XML file using the input parameters.
  3. Performs a transm run in the instance directory using the bash script in `scripts/run_transm.sh`.
  4. Evaluates the run output
  5. Then, when all the runs have finished, it writes the calibration results to a `calib_results.csv` file.

* `swift/cfgs/sweep_workflow.cfg` - a bash script that defines configuration variables (e.g., the UPF file location).
This is sourced by `swift/run_sweep_workflow.sh` to configure a workflow run.
* `scripts/run_transm.sh` - a bash script called by `swift/sweep_workflow.swift` to execute a single transm run. 
* `python/utils.py` - Python code for staging a run (i.e., resolving the xml template, etc.), and checking the
`PASS`/`FAIL` calibration status of a run. These functions are used by `swift/sweep_workflow.swift`.
* `data/templates/MIAMI.xml` - an example MIAMI template.
* `data/upf/BM_list.csv` - an example BM_list file used to create the JSON formatted lines in `BM_list.txt`.
* `data/upf/BM_list.txt` - an example UPF input file to the workflow.


### Running the Workflow ###

The workflow is submitted to an HPC resource (or tested locally) using the 
`./run_sweep_workflow.sh` script. This script takes two arguments:

1. An experiment id string - an experiment id (e.g. MIAMI_02042023). Using the experiment id, the script
will create an `emews/experiments/<experiment_id>` directory in which the workflow will be run. Note
that individual model runs are peformed in instance directories within this experiment id directory.
2. The path to the configuration file, e.g., `swift/cfgs/sweep_workflow.cfg`.

To run the workflow, edit `swift/cfgs/sweep_workflow.cfg` appropriately, and

```bash
$ cd swift
$ ./run_sweep_workflow.sh MIAMI_test_1 cfgs/sweep_worflow.cfg
```

An `emews/experiments/MIAMI_test_1` directory will be created, the appropriate files
will be copied into that directory (see `run_sweep_workflow.sh` for the details) and the job
will be submitted for execution.

### NOTES ###

* The current workflow does not actually run transm. The staging of the XML files,
etc. occurs, but while `scripts/run_transm.sh` sets up to run transm, it only echoes a message.
* Given that transm isn't actually run, I've hard coded a CalibStats file for testing purposes
in line 75 of the swift script.
* I've tried to infer the transm command line arguments from the slurm scripts, and stage the files
appropriately, but those were just educated guesses.
* The submission script will use an existing `emews/experiments` directory if one exists. 
I often symlink the experiments directory to a directory on a "project" file system if
the resource has such a thing.


## IMABC Workflow ##

The IMABC uses the IMABC R package to iteratively produce sets of parameters for evaluation. 
The results of the evaluation (model runs) are returned back to IMABC and new sets of parameters
are produced. The IMABC R package is described here: https://cran.r-project.org/web/packages/imabc/imabc.pdf.

### IMABC Workflow Files ###

* `swift/run_imabc_workflow.sh` - a bash script used to configure the workflow, and submit it to the resource.
This replaces sbatch script submission.
* `swift/imabc_workflow.swift` - a swift-t script that takes the parameters sets produced by IMABC as input, and concurrently performs transm runs using each line of the upf as input. The script works similarly to the
sweep script, but rather than iterate over file. The parameters are passed to from IMABC.
* `R/imabc.R` - an R file that runs IMABC to produce parameters for the swift script. 
