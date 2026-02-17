#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate a batch of CDM input XML files from a template + .bm parameter spec.

Samplers:
  - random : i.i.d. Monte Carlo (no SciPy needed)
  - lhc    : Latin Hypercube (SciPy preferred; falls back to manual centered LHS)
  - sobol  : Sobol (SciPy preferred; falls back to Halton if Sobol unavailable)

Now with multiprocessing for faster file creation (--workers).
"""

import argparse
import csv
import os
import re
import shutil
from concurrent.futures import ProcessPoolExecutor, as_completed
from math import sqrt
from os import path
from typing import Dict, List, Tuple, Optional

import numpy as np
from lxml import etree

# ---------- Optional SciPy (lazy import) ----------

def _lazy_scipy():
    from scipy.stats import qmc, norm, beta as beta_dist, lognorm
    return qmc, norm, beta_dist, lognorm

# ---------- Safe expression eval ----------

def _safe_eval_expr(expr: str, env: dict, debug: bool = False):
    expr = str(expr).strip()
    if expr == "":
        return 0.0
    SAFE_GLOBALS = {
        "__builtins__": {},
        "sqrt": sqrt,
        "abs": abs,
        "min": min,
        "max": max,
        "pow": pow,
    }
    try:
        return eval(expr, SAFE_GLOBALS, env)
    except Exception:
        toks = expr.replace(",", " ").split()
        try:
            val = float(toks[0])
            if debug:
                print(f"[bm warning] Non-Python Const/Equation '{expr}' -> using first number {val}")
            return val
        except Exception:
            raise

# ---------- .bm parsing ----------

BmEntry = Tuple[str, str, str]  # (dtype, c1, c2)
NUMERIC_DTYPES = {"Uniform", "Normal", "Beta", "LogNormal", "Integer"}
EXPR_DTYPES    = {"Equation", "Const"}

def parse_bm_file(bm_path: str, debug: bool = False) -> Tuple[Dict[str, BmEntry], List[str]]:
    bm_data: Dict[str, BmEntry] = {}
    var_order: List[str] = []

    def _parse_line(raw: str):
        line = raw.strip()
        if not line:
            return None
        for marker in ["#", "//"]:
            if marker in line:
                line = line.split(marker, 1)[0].strip()
        if not line:
            return None

        parts = line.split(None, 2)  # name, dtype, rest
        if len(parts) < 3:
            return None

        name, dtype, rest = parts[0], parts[1], parts[2].strip()

        if dtype in NUMERIC_DTYPES:
            nums = re.split(r"[,\s]+", rest)
            nums = [x for x in nums if x]
            if len(nums) != 2:
                raise ValueError(f"BM line for {name} expects 2 numbers, got: {rest!r}")
            c1, c2 = nums[0], nums[1]
        elif dtype in EXPR_DTYPES:
            c1, c2 = rest, "0"
        else:
            raise ValueError(f"Unknown distribution type {dtype} for {name}")

        return name, (dtype, c1, c2)

    with open(bm_path, "r") as f:
        for raw in f:
            parsed = _parse_line(raw)
            if not parsed:
                continue
            name, triple = parsed
            var_order.append(name)
            bm_data[name] = triple
            if debug:
                print(f"BM: {name} -> {triple}")

    return bm_data, var_order

# ---------- U(0,1) -> target distributions ----------

def inverse_map(u, dtype: str, c1: str, c2: str):
    u = np.asarray(u)

    if dtype == "Uniform":
        a, b = float(c1), float(c2)
        return a + u * (b - a)

    if dtype == "Integer":
        lo, hi = int(float(c1)), int(float(c2))
        vals = np.floor(lo + u * (hi - lo + 1)).astype(int)
        return np.clip(vals, lo, hi)

    qmc, norm, beta_dist, lognorm = _lazy_scipy()
    if dtype == "Normal":
        mu, sigma = float(c1), float(c2)
        return mu + sigma * norm.ppf(u)
    elif dtype == "LogNormal":
        mu, sigma = float(c1), float(c2)
        return lognorm(s=sigma, scale=np.exp(mu)).ppf(u)
    elif dtype == "Beta":
        a, b = float(c1), float(c2)
        return beta_dist(a, b).ppf(u)
    else:
        raise ValueError(f"inverse_map not defined for {dtype}")

# ---------- Samplers ----------

class Sampler:
    def __init__(self, bm_data: Dict[str, BmEntry], var_order: List[str], seed=None):
        self.bm_data = bm_data
        self.var_order = var_order
        self.seed = seed
        self.numeric_vars = [v for v in var_order if bm_data[v][0] in NUMERIC_DTYPES]
        self.expr_vars    = [v for v in var_order if bm_data[v][0] in EXPR_DTYPES]

    def sample(self, n: int) -> List[Dict[str, float]]:
        raise NotImplementedError

class RandomSampler(Sampler):
    def sample(self, n: int) -> List[Dict[str, float]]:
        rng = np.random.default_rng(self.seed)
        rows: List[Dict[str, float]] = []
        for i in range(n):
            row: Dict[str, float] = {"ID": i}
            for var in self.numeric_vars:
                dtype, c1, c2 = self.bm_data[var]
                if dtype == "Uniform":
                    a, b = float(c1), float(c2)
                    row[var] = float(rng.uniform(a, b))
                elif dtype == "Normal":
                    mu, sigma = float(c1), float(c2)
                    row[var] = float(rng.normal(mu, sigma))
                elif dtype == "LogNormal":
                    mu, sigma = float(c1), float(c2)
                    row[var] = float(rng.lognormal(mean=mu, sigma=sigma))
                elif dtype == "Beta":
                    a, b = float(c1), float(c2)
                    row[var] = float(rng.beta(a, b))
                elif dtype == "Integer":
                    lo, hi = int(float(c1)), int(float(c2))
                    row[var] = int(rng.integers(lo, hi + 1))
            for var in self.expr_vars:
                _, expr, _ = self.bm_data[var]
                env = dict(row)
                row[var] = _safe_eval_expr(expr, env)
            rows.append(row)
        return rows

class LHCSampler(Sampler):
    def sample(self, n: int) -> List[Dict[str, float]]:
        d = len(self.numeric_vars)
        U = None
        try:
            qmc, *_ = _lazy_scipy()
            engine = qmc.LatinHypercube(d=d, seed=self.seed)
            U = engine.random(n)
        except Exception:
            U = None

        if U is None:
            rng = np.random.default_rng(self.seed)
            centers = (np.arange(n) + 0.5) / n
            U = np.tile(centers, (d, 1)).T
            for j in range(d):
                rng.shuffle(U[:, j])

        rows: List[Dict[str, float]] = []
        for i in range(n):
            row: Dict[str, float] = {"ID": i}
            for j, var in enumerate(self.numeric_vars):
                dtype, c1, c2 = self.bm_data[var]
                row[var] = float(inverse_map(np.array([U[i, j]]), dtype, c1, c2)[0])
            for var in self.expr_vars:
                _, expr, _ = self.bm_data[var]
                env = dict(row)
                row[var] = _safe_eval_expr(expr, env)
            rows.append(row)
        return rows

class SobolSampler(Sampler):
    def sample(self, n: int) -> List[Dict[str, float]]:
        d = len(self.numeric_vars)
        U = None
        try:
            qmc, *_ = _lazy_scipy()
            try:
                engine = qmc.Sobol(d=d, scramble=True, seed=self.seed)
                U = engine.random_base2(int(np.ceil(np.log2(max(1, n)))))[:n, :]
            except Exception:
                engine = qmc.Halton(d=d, scramble=True, seed=self.seed)
                U = engine.random(n)
        except Exception:
            U = _halton_fallback(n, d, seed=self.seed)

        rows: List[Dict[str, float]] = []
        for i in range(n):
            row: Dict[str, float] = {"ID": i}
            for j, var in enumerate(self.numeric_vars):
                dtype, c1, c2 = self.bm_data[var]
                row[var] = float(inverse_map(np.array([U[i, j]]), dtype, c1, c2)[0])
            for var in self.expr_vars:
                _, expr, _ = self.bm_data[var]
                env = dict(row)
                row[var] = _safe_eval_expr(expr, env)
            rows.append(row)
        return rows

# ---------- Minimal Halton fallback ----------

def _primes():
    yield 2
    D = {}
    q = 3
    while True:
        if q not in D:
            yield q
            D[q*q] = [q]
        else:
            for p in D[q]:
                D.setdefault(p+q, []).append(p)
            del D[q]
        q += 2

def _van_der_corput(n, base):
    vdc, denom = 0.0, 1.0
    while n:
        n, remainder = divmod(n, base)
        denom *= base
        vdc += remainder / denom
    return vdc

def _halton_fallback(n, d, seed=None):
    it = _primes()
    bases = [next(it) for _ in range(d)]
    skip = 0 if seed is None else int(seed) % 1000
    U = np.zeros((n, d), dtype=float)
    for j in range(d):
        base = bases[j]
        for i in range(n):
            U[i, j] = _van_der_corput(i + 1 + skip, base)
    return U

# ---------- Parallel rendering helpers ----------

# Set per-process globals to avoid pickling large objects repeatedly
_TEMPLATE_XML_BYTES = None

def _worker_init(xml_bytes: bytes):
    global _TEMPLATE_XML_BYTES
    _TEMPLATE_XML_BYTES = xml_bytes

def _render_and_write(task):
    """
    task = (i, run_name, num_files_per_dir, out_dir, sample_dict)
    Writes one XML file; returns (i, out_path) or raises.
    """
    i, run_name, num_files_per_dir, out_dir, sample = task
    batch_dir = path.join(out_dir, f"{run_name}_batch_{i // num_files_per_dir}")
    # parse template from bytes (avoid disk reads per task)
    parser = etree.XMLParser(remove_blank_text=False)
    tree = etree.fromstring(_TEMPLATE_XML_BYTES, parser=parser)
    doc = etree.ElementTree(tree)

    # Replace @vars
    for node in doc.xpath("//*[starts-with(.,'@')]"):
        key = node.text[1:]
        if key not in sample:
            raise KeyError(f"Template references @{key} not found in BM vars.")
        node.text = str(sample[key])

    out_name = f"{run_name}_{i}.xml"
    out_path = path.join(batch_dir, out_name)
    with open(out_path, "wb") as f:
        f.write(etree.tostring(doc, pretty_print=True))
    return (i, out_path)

# ---------- Core generation (parallel) ----------

def generate_batches(run_path: str,
                     output: str,
                     num_batches: int,
                     num_files_per_dir: int,
                     copy_cepac: bool,
                     sampler: 'Sampler',
                     workers: Optional[int]):
    xml_file_name = run_path + ".xml"
    if not path.isfile(xml_file_name):
        raise FileNotFoundError(f"Template XML not found: {xml_file_name}")

    run_name = os.path.basename(run_path)
    total = num_batches * num_files_per_dir

    # Draw all samples up front (preserves LHS/Sobol properties)
    samples = sampler.sample(total)

    # Read template once
    with open(xml_file_name, "rb") as f:
        xml_bytes = f.read()

    # Pre-create batch directories
    for b in range(num_batches):
        os.makedirs(path.join(output, f"{run_name}_batch_{b}"), exist_ok=True)

    # Pre-copy CEPAC treatment files (once per batch) if requested
    if copy_cepac:
        tmp_tree = etree.parse(xml_file_name)
        cepac_files = tmp_tree.xpath("//cepacTreatmentFiles/treatmentFile/fileName/text()")
        for b in range(num_batches):
            batch_dir = path.join(output, f"{run_name}_batch_{b}")
            for fname in cepac_files:
                src = fname
                dst = path.join(batch_dir, os.path.basename(fname))
                if not path.exists(dst):
                    shutil.copy(src, batch_dir)

    # Build tasks
    tasks = [(i, run_name, num_files_per_dir, output, samples[i]) for i in range(total)]

    # Decide workers
    if workers is None or workers <= 0:
        workers = os.cpu_count() or 1

    # Parallel render/write
    with ProcessPoolExecutor(max_workers=workers, initializer=_worker_init, initargs=(xml_bytes,)) as ex:
        futures = [ex.submit(_render_and_write, t) for t in tasks]
        for fut in as_completed(futures):
            # propagate exceptions early
            _ = fut.result()

    # Write CSV of all draws
    header = ["ID"] + sampler.var_order
    csv_path = path.join(output, "BM_list.csv")
    with open(csv_path, "w", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=header)
        writer.writeheader()
        for row in samples:
            writer.writerow({k: row.get(k, "") for k in header})

# ---------- CLI ----------

def make_sampler(kind: str, bm_data: Dict[str, BmEntry], var_order: List[str], seed=None) -> 'Sampler':
    kind = kind.lower()
    if kind == "random":
        return RandomSampler(bm_data, var_order, seed)
    if kind in {"lhc", "lhs", "latin", "latin_hypercube"}:
        return LHCSampler(bm_data, var_order, seed)
    if kind in {"sobol", "qd", "lowdisc"}:
        return SobolSampler(bm_data, var_order, seed)
    raise ValueError(f"Unknown sampler '{kind}'")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("-r", "--templateXml", required=True,
                   help="Path prefix (without extension) for template .xml and .bm (e.g., 'MIAMI_10_14_2025')")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("-n", "--numBatches", type=int, default=1)
    p.add_argument("-m", "--numFilesPerDir", type=int, default=1)
    p.add_argument("--copyCepac", action="store_true", default=False)
    p.add_argument("-d", "--debug", action="store_true", default=False)
    p.add_argument("--sampler", choices=["random", "lhc", "sobol"], default="random",
                   help="Sampling strategy for numeric parameters")
    p.add_argument("--seed", type=int, default=None, help="Optional RNG seed for reproducibility")
    p.add_argument("--workers", type=int, default=None, help="Number of worker processes (default: CPU count)")
    args = p.parse_args()

    os.makedirs(args.output, exist_ok=True)

    bm_path = args.templateXml + ".bm"
    bm_data, var_order = parse_bm_file(bm_path, debug=args.debug)
    sampler = make_sampler(args.sampler, bm_data, var_order, seed=args.seed)

    generate_batches(
        run_path=args.templateXml,
        output=args.output,
        num_batches=int(args.numBatches),
        num_files_per_dir=int(args.numFilesPerDir),
        copy_cepac=args.copyCepac,
        sampler=sampler,
        workers=args.workers,
    )

if __name__ == "__main__":
    main()
