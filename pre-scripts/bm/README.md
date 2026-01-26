# bayesian_melding.py

Generate batches of TRANSM/CDM input XMLs from a template + `.bm` specification.  
The script replaces `@param` placeholders in the XML, emits one XML per draw, and writes a summary table **`BM_list.csv`** for all generated samples.

![BM workflow](bm_workflow.png)

---

## Features
- **Samplers:** `random` (NumPy), `lhc` (Latin Hypercube), `sobol` (Sobol; falls back to Halton if Sobol unavailable).
- **Reproducibility:** `--seed` fixes RNG sequences.
- **Expressions:** `Const` and `Equation` are evaluated *after* numeric draws; equations may reference earlier parameters (e.g., `sqrt(a*b)`).
- **CSV output:** `BM_list.csv` columns are `ID` + parameters in **the order they appear in the `.bm` file**.

---

## Installation
```bash
# minimal (random sampler only)
pip install numpy lxml

# with LHS/Sobol (optional; recommended)
pip install scipy
# or via conda-forge (often avoids BLAS issues)
conda install -c conda-forge numpy lxml scipy
```

---

## `.bm` File Format
Each non-comment line:
```
<name>  <dtype>  <arg1>  <arg2-or-expression>
```

Supported types:
- `Uniform a b` — continuous uniform on `[a, b]`
- `Normal mu sigma`
- `LogNormal mu sigma` — parameters are for the underlying normal
- `Beta alpha beta`
- `Integer lo hi` — **inclusive** bounds
- `Const value`
- `Equation <python_expr>` — may use earlier variables (e.g., `0.5*(x+y)`, `sqrt(x*y)`)

Comments start with `#` or `//`. Numbers may be separated by spaces or commas.

**Example**
```
chance_CSW_F        Uniform     0.01   0.07
prop_high_risk_M    Uniform     0.10   0.31
prop_high_risk_F    Beta        2.0    5.0
phi                 Equation    sqrt(prop_high_risk_M * prop_high_risk_F)
k_fixed             Const       0.12
```

---

## XML Template
Use `@varname` where a sampled value should be inserted:
```xml
<Inputs>
  <chanceCSWF>@chance_CSW_F</chanceCSWF>
  <phi>@phi</phi>
  <k>@k_fixed</k>
</Inputs>
```

---

## Usage
```bash
python bayesian_melding.py   -r <PREFIX> \        # expects <PREFIX>.xml and <PREFIX>.bm
  -o <OUT_DIR>   -n <NUM_BATCHES>   -m <FILES_PER_BATCH>   [--sampler {random,lhc,sobol}]   [--seed SEED]   [--copyCepac]   [-d|--debug]
```

**Arguments**

| Flag | Description | Required | Default |
| --- | --- | :---: | --- |
| `-r, --templateXml` | Path **prefix** for template (without extension) | ✓ | — |
| `-o, --output` | Output directory | ✓ | — |
| `-n, --numBatches` | Number of batch subfolders |  | `1` |
| `-m, --numFilesPerDir` | Files per batch |  | `1` |
| `--sampler` | `random`, `lhc`, or `sobol` |  | `random` |
| `--seed` | RNG seed |  | `None` |
| `--copyCepac` | Copy files listed under `//cepacTreatmentFiles` into each batch |  | `False` |
| `-d, --debug` | Verbose parsing/output |  | `False` |

---

## Examples
```bash
# 1000 files via LHS (100 batches × 10 files)
python bayesian_melding.py -r MIAMI_10_14_2025 -o MIA_1K -n 100 -m 10 --sampler lhc --seed 42

# Quick random test (no SciPy)
python bayesian_melding.py -r example -o OUT -n 2 -m 3 --sampler random --seed 123

# Sobol with automatic Halton fallback if Sobol engine unavailable
python bayesian_melding.py -r example -o OUT_sobol -n 10 -m 10 --sampler sobol --seed 7
```

---

## Outputs
```
<OUT_DIR>/
  ├─ <prefix>_batch_0/
  │   ├─ <prefix>0.xml
  │   ├─ <prefix>1.xml
  │   └─ ...
  ├─ <prefix>_batch_1/
  │   └─ ...
  └─ BM_list.csv
```
- **`BM_list.csv`** has one row per sample (`ID = 0..N-1`) and columns in the `.bm` order.

---

## Tips & Gotchas
- Want a **range**? Use a distribution (e.g., `Uniform 0.74 0.78`), **not** `Const 0.74 0.78`.
- If XML references `@foo` but `.bm` lacks `foo`, the script raises an error.
- Integer draws are **inclusive** of both bounds.

---

## Troubleshooting
- **BLAS/BLIS errors** when using LHS/Sobol (SciPy): prefer `conda-forge` OpenBLAS (`libblas=*=*openblas`), or use `--sampler random`.
- **Older SciPy**: the script automatically falls back to version-agnostic implementations for LHS/Sobol.

---

## Tested
- Python 3.9–3.12 • macOS & Linux  
- NumPy ≥ 1.22, lxml ≥ 4.9  
- SciPy (optional) ≥ 1.8 recommended

---

## License
Include appropriate citations for TRANSM/CDM in publications and note that sampling was performed via `bayesian_melding.py` with `{random|LHS|Sobol}`.
