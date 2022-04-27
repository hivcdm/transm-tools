# bayesian_melding.py

It's a pre-processing script generating a set of batches each contains numbers of hiv-CDM input files. The script draws random samples from a list of uncertain input parameters (a.k.a BM parametes). The ranges and the distribution (could also be an equation) of each parameter is defined in an input `.bm` file to fill in the parameters of the same name (starts with @) in the template `.XML` file of the same name. The script also creates `BM_list.csv` containging the summary of all files created and their drawn values for each BM parameters.
![alt text for screen readers](B-Melder.png)
## Parameters and flags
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

## Example
In the following example, the template XML file is named `example.xml` and the parameter file is named `example.bm`. The script will pull values from the ranges in the parameter file to create 200 batches and 5 input files each (total of 1000 files) in one folder named `MIA_1K`.

    python3 bayesian_melding.py -r example -o MIA_1K -n 200 -m 5

NOTE: Code is tested with python `3.9.2` on both OSX and Linux. Depends on the machine `python3` should be used instead of `python` in the example above.
