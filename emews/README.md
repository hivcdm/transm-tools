
General flow

prereq's --

swift-t
generate a BM_list
generate json from BM_list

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

EMEWS project template
-----------------------

This project is compatible with swift-t v. 1.3+. Earlier
versions will NOT work.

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
