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


### Requirements ###

1. An R enabled swift-t
2. The EQ-R swift-t extension
3. The develop version of the IMABC package


#### Installing R Enabled Swift-T ####

To compile swift-t with an embedded R interpreter, R must be installed on the HPC system where
swift-t is to be installed. 

1. Install R Inside.

Assuming an R module is loaded or in the path, we need to install the RInside package, and get
the location of R.home().

```R
$ R
...
Type 'demo()' for some demos, 'help()' for on-line help, or
'help.start()' for an HTML browser interface to help.
Type 'q()' to quit R.
> install.packages("RInside", repos="https://cloud.r-project.org/")
...
# make a note of what R.home() returns
> R.home()
```

2. Install Swift-t with R support

Assuming swift-t has been installed from source already, update the swift-t-settings.sh to
include R. In `dev/build/swift-t-settings.sh` in the "Enable R integration" section:

```
# Enable R integration
ENABLE_R=1
# R_INSTALL is the directory returned in R by R.home()
R_INSTALL=<what R.home() returned>
```

Install swift-t as before.

#### Installing the EQ-R extension ####

The source code for the extension is in this repository at `emews/ext/EQ-R/src`. With
the same set of modules (gcc, swig, tcl) used to compile swift-t loaded or in PATH, 

```bash
$ cd emews/ext/EQ-R/src
$ ./bootstrap
$ ./configure --prefix=$PWD/..
$ make install
```

That should create the extension library files in `emews/ext/EQ-R`.

#### Installing the IMABC R Package ####

With the same R installed into swift-t loaded or in the PATH,

```R
> install.packages("remotes", repos="https://cloud.r-project.org/")
> remotes::install_github("c-rutter/imabc@develop")
...
```
