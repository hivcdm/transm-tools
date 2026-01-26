#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate a batch of CDM input XML files from a template + .bm parameter spec.

Supports three samplers for numeric params:
  - random : i.i.d. Monte Carlo (no SciPy needed)
  - lhc    : Latin Hypercube (SciPy preferred; falls back to manual centered LHS)
  - sobol  : Sobol (SciPy preferred; falls back to Halton if Sobol unavailable)

Examples:
  python3 bayesian_melding.py -r example -o OUT -n 20 -m 5 --sampler lhc --seed 42
"""

import argparse
import csv
import os
import re
import shutil
from copy import deepcopy
from math import sqrt
from os import path
from typing import Dict, List, Tuple

import numpy as np
from lxml import etree

# ---------- Optional SciPy (lazy import) ----------

def _lazy_scipy():
    """
    Import SciPy components **only** when LHC/Sobol or inverse-CDF mapping is needed.
    Returns (qmc, norm, beta_dist, lognorm), or raises ImportError if SciPy is absent.
    """
    from scipy.stats import qmc, norm, beta as beta_dist, lognorm
    return qmc, norm, beta_dist, lognorm

# ---------- .bm parsing ----------

def _safe_eval_expr(expr: str, env: dict, debug: bool = False):
    """
    Evaluate Const/Equation safely. If it's not valid Python but starts with a number,
    return the first numeric token. Otherwise re-raise.
    """
    expr = str(expr).strip()
    if expr == "":
        return 0.0

    # safe builtins & math
    SAFE_GLOBALS = {
        "__builtins__": {},
        "sqrt": sqrt,
        "abs": abs,
        "min": min,
        "max": max,
        "pow": pow,
        # add more math as needed:
        # "exp": math.exp, "log": math.log, "tanh": math.tanh, ...
    }
    try:
        return eval(expr, SAFE_GLOBALS, env)
    except Exception as e:
        # tolerate "two numbers" in Const/Equation by using the first
        toks = expr.replace(",", " ").split()
        try:
            val = float(toks[0])
            if debug:
                print(f"[bm warning] Non-Python Const/Equation '{expr}' -> using first number {val}")
            return val
        except Exception:
            raise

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

# ---------- Mapping U(0,1) -> target distributions (for LHS/Sobol) ----------

def inverse_map(u, dtype: str, c1: str, c2: str):
    """
    Map U(0,1) samples to requested distribution using SciPy PPFs where needed.
    (Uniform & Integer can be done without SciPy, but we keep the interface uniform.)
    """
    # Ensure ndarray
    u = np.asarray(u)

    if dtype == "Uniform":
        a, b = float(c1), float(c2)
        return a + u * (b - a)

    if dtype == "Integer":
        lo, hi = int(float(c1)), int(float(c2))
        vals = np.floor(lo + u * (hi - lo + 1)).astype(int)
        return np.clip(vals, lo, hi)

    # The rest need PPFs (SciPy)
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

# ---------- Sampler strategies ----------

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
    """
    Pure NumPy RNGs; no SciPy required.
    """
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
            # Expressions last (can depend on numerics)
            for var in self.expr_vars:
                _, expr, _ = self.bm_data[var]
                env = dict(row); env.update({"sqrt": sqrt})
                row[var] = _safe_eval_expr(expr, env)
            rows.append(row)
        return rows

class LHCSampler(Sampler):
    """
    Latin Hypercube:
      * Uses SciPy qmc.LatinHypercube when available.
      * Falls back to manual centered LHS (version-agnostic).
    """
    def sample(self, n: int) -> List[Dict[str, float]]:
        d = len(self.numeric_vars)
        U = None
        try:
            qmc, *_ = _lazy_scipy()
            # Older SciPy has no centered= kwarg; just call without it
            engine = qmc.LatinHypercube(d=d, seed=self.seed)
            U = engine.random(n)  # [0,1)
        except Exception:
            U = None

        if U is None:
            # Manual centered LHS that works without SciPy
            rng = np.random.default_rng(self.seed)
            centers = (np.arange(n) + 0.5) / n  # stratum centers
            U = np.tile(centers, (d, 1)).T      # (n,d)
            for j in range(d):
                rng.shuffle(U[:, j])

        # Map to target distributions
        rows: List[Dict[str, float]] = []
        for i in range(n):
            row: Dict[str, float] = {"ID": i}
            for j, var in enumerate(self.numeric_vars):
                dtype, c1, c2 = self.bm_data[var]
                row[var] = float(inverse_map(np.array([U[i, j]]), dtype, c1, c2)[0])
            for var in self.expr_vars:
                _, expr, _ = self.bm_data[var]
                env = dict(row); env.update({"sqrt": sqrt})
                row[var] = _safe_eval_expr(expr, env)
            rows.append(row)
        return rows

class SobolSampler(Sampler):
    """
    Sobol (SciPy) with Halton fallback if Sobol engine not available.
    Note: Halton is not Sobol but still a low-discrepancy sequence.
    """
    def sample(self, n: int) -> List[Dict[str, float]]:
        d = len(self.numeric_vars)

        U = None
        try:
            qmc, *_ = _lazy_scipy()
            try:
                engine = qmc.Sobol(d=d, scramble=True, seed=self.seed)
                # Use first n points from next power-of-two for best balance
                U = engine.random_base2(int(np.ceil(np.log2(max(1, n)))))[:n, :]
            except Exception:
                # Fall back to Halton if Sobol unavailable
                engine = qmc.Halton(d=d, scramble=True, seed=self.seed)
                U = engine.random(n)
        except Exception:
            # No SciPy at all: very simple Halton fallback (few dims)
            U = _halton_fallback(n, d, seed=self.seed)

        rows: List[Dict[str, float]] = []
        for i in range(n):
            row: Dict[str, float] = {"ID": i}
            for j, var in enumerate(self.numeric_vars):
                dtype, c1, c2 = self.bm_data[var]
                row[var] = float(inverse_map(np.array([U[i, j]]), dtype, c1, c2)[0])
            for var in self.expr_vars:
                _, expr, _ = self.bm_data[var]
                env = dict(row); env.update({"sqrt": sqrt})
                row[var] = _safe_eval_expr(expr, env)
            rows.append(row)
        return rows

# ---------- Minimal Halton fallback (when SciPy is absent) ----------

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
    # radical inverse
    vdc, denom = 0.0, 1.0
    while n:
        n, remainder = divmod(n, base)
        denom *= base
        vdc += remainder / denom
    return vdc

def _halton_fallback(n, d, seed=None):
    # Very simple, unscrambled Halton sequence (last resort)
    # Use first d primes as bases
    it = _primes()
    bases = [next(it) for _ in range(d)]
    # cheap "skip" via seed (if provided)
    skip = 0 if seed is None else int(seed) % 1000
    U = np.zeros((n, d), dtype=float)
    for j in range(d):
        base = bases[j]
        for i in range(n):
            U[i, j] = _van_der_corput(i + 1 + skip, base)
    return U

# ---------- Factory ----------

def make_sampler(kind: str, bm_data: Dict[str, BmEntry], var_order: List[str], seed=None) -> Sampler:
    kind = kind.lower()
    if kind == "random":
        return RandomSampler(bm_data, var_order, seed)
    if kind in {"lhc", "lhs", "latin", "latin_hypercube"}:
        return LHCSampler(bm_data, var_order, seed)
    if kind in {"sobol", "qd", "lowdisc"}:
        return SobolSampler(bm_data, var_order, seed)
    raise ValueError(f"Unknown sampler '{kind}'")

# ---------- Core generation ----------

def generate_batches(run_path: str,
                     output: str,
                     num_batches: int,
                     num_files_per_dir: int,
                     copy_cepac: bool,
                     sampler: Sampler):
    xml_file_name = run_path + ".xml"
    if not path.isfile(xml_file_name):
        raise FileNotFoundError(f"Template XML not found: {xml_file_name}")

    run_name = os.path.basename(run_path)
    total = num_batches * num_files_per_dir

    # Draw all samples up front (preserves LHS/Sobol properties)
    samples = sampler.sample(total)

    # Write XMLs grouped by batches
    for i, random_vars in enumerate(samples):
        batch_dir = path.join(output, f"{run_name}_batch_{i // num_files_per_dir}")
        os.makedirs(batch_dir, exist_ok=True)

        tree = etree.parse(xml_file_name)
        replace_nodes = tree.xpath("//*[starts-with(.,'@')]")
        for node in replace_nodes:
            key = node.text[1:]
            if key not in random_vars:
                raise KeyError(f"Template references @{key} not found in BM vars.")
            node.text = str(random_vars[key])

        out_name = f"{run_name}{i}.xml"
        with open(path.join(batch_dir, out_name), "wb") as f:
            f.write(etree.tostring(tree, pretty_print=True))

        if copy_cepac:
            for cepac_file_name in tree.xpath("//cepacTreatmentFiles/treatmentFile/fileName/text()"):
                shutil.copy(cepac_file_name, batch_dir)

    # Write CSV of all draws
    header = ["ID"] + sampler.var_order
    csv_path = path.join(output, "BM_list.csv")
    with open(csv_path, "w", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=header)
        writer.writeheader()
        for row in samples:
            writer.writerow({k: row.get(k, "") for k in header})

# ---------- CLI ----------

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
    )

if __name__ == "__main__":
    main()
