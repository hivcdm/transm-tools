# bayesian_melding.py

This pre-processing script generates batches of TRANSM input files using random sampling from most of known distributions, selecting values for uncertain input parameters (BM parameters). The input `.bm` file defines the parameter ranges and distributions. The script populates the corresponding parameters in the template `.XML` file, marked with '@' symbols. Additionally, it creates `BM_list.csv`, summarizing the generated input files with a unique ID and their BM parameter values. These parameter combinations can then be used in Monte Carlo simulations or Bayesian analyses to evaluate the model's performance and identify optimal parameter ranges that meet specific criteria (a.k.a behavioral check).

![alt text for screen readers](bm_workflow.png)
## Command line arguments:
This takes the filename of both the `.bm` and `.xml` template files:

`-r|--runName` `<name_of_template_file>`<br>

This entry is to define the path to the batch directories:

`-o|--output` `<path_to_put_batches>` <br>

Number of batches to create:

`-n|--numBatches` `<number_of_batches_to_create>` <br>

Number of input files to generate in each batch directory:

`-m|--numFilesPerDir` `<number_of_files_in_each_batch_directory>` <br>

Other flags:

`--copyCepac` <br>
`-d|--debug` <br>

## Example:
In the following example, the template XML file is named `example.xml` and the parameter file is named `example.bm`. The script will pull values from the ranges in the parameter file to create 200 batches and 5 input files each (total of 1000 files) in one folder named `MIA_1K`.

    python3 bayesian_melding.py -r example -o MIA_1K -n 200 -m 5

NOTE: Code is tested with python `3.9.2` on both OSX and Linux. Depends on the machine `python3` should be used instead of `python` in the example above.
