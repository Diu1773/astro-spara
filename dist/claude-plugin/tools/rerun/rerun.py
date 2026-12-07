"""Re-run a frozen analysis pipeline and decide use, hold or closer check (standard library only).

Inputs: the frozen pipeline folder, the data sets to run it on (the original input, and data with known values, each
optionally with a file of those known values), and a thresholds file (thresholds.json beside this module is the
default). Output: one card (JSON) with the verdict and every step that led to it.

Steps:
  run          the pipeline's one command (thresholds "command") on each data set in a fresh work folder, with the
               pipeline copied in and the data under thresholds "input_name"; exit, time limit, the result file, and
               whether the run changed the pipeline's own files;
  contract     1 own data: ran and wrote the result file; 2 that result reproduces the original result (same keys,
               numbers within reproduce_rel_tol / reproduce_abs_tol); 3 each other data set: ran, same keys, pipeline
               unchanged, output not identical to the original number for number. Beside these: numeric literals in
               the pipeline that equal a value of the original result (hardcoded values), a reason to hold;
  recovery     on data with known values, each known quantity against the pipeline's value, with two tolerances kept
               apart: "data" (the spread a good analysis of these data has) and "method" (the spread between
               published methods). Class within_data, outside_data_within_method, outside_both, or
               tolerance_missing. A quantity passes when its class is in thresholds "recovery.pass_classes".
               Tolerances come from the known-values file ({"tolerances": {"data": {...}, "method": {...}}}) or
               from thresholds "recovery.per_quantity". The reported uncertainty does not widen the tolerance.
Numbers are read at any depth of the result JSON: nested keys are joined with "." and a list of objects with a
"name" (the report's "quantities" list) is read by that name, so {"quantities": [{"name": "period", "value": 3.1}]}
gives "period" (and a numeric "uncertainty" gives "period_err").
Verdict: hold when the contract fails or values are hardcoded; use when the contract holds and every known quantity
on every data set passes; closer_check otherwise (no known values given, a tolerance missing, or a quantity missed).

The launcher is replaceable (launch(argv, cwd, out_dir, timeout_s) -> {"exit", "timeout"}), so a runner that starts
programs under a restricted account can use the same staging and decision.

usage: python rerun.py --pipeline DIR --original RESULT.json --own DATA_DIR
                       [--data DATA_DIR [--known KNOWN.json]]... [--thresholds FILE] [--work DIR] --out CARD.json
"""
import argparse
import hashlib
import io
import json
import math
import shutil
import subprocess
import sys
import time
import tokenize
from pathlib import Path

HERE = Path(__file__).resolve().parent
THRESHOLDS = HERE / "thresholds.json"
MODULE_VERSION = "2"


# ---------- files and hashes ----------

def file_sha(p):
    p = Path(p)
    if not p.is_file():
        return None
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def tree_sha(files):
    """One sha256 over (relative path, sha256) pairs, so the same set of files gives the same value."""
    return hashlib.sha256("".join(f"{k}\t{v}\n" for k, v in sorted(files.items())).encode()).hexdigest()


def folder_files(d):
    d = Path(d)
    return {p.relative_to(d).as_posix(): file_sha(p) for p in sorted(d.rglob("*")) if p.is_file()} if d.is_dir() else {}


def without_cache(files):
    """Files of a program without the byte-code caches Python writes beside imported modules."""
    return {k: v for k, v in files.items() if "__pycache__/" not in k and not k.endswith(".pyc")}


def folder_sha(d):
    f = without_cache(folder_files(d))
    return tree_sha(f) if f else None


def read_json(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def load_thresholds(path=None):
    p = Path(path or THRESHOLDS)
    t = json.loads(p.read_text(encoding="utf-8"))
    t["_file"], t["_sha256"] = str(p), file_sha(p)
    return t


# ---------- running ----------

def local_launch(argv, cwd, out_dir, timeout_s):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with open(out_dir / "stdout.txt", "wb") as so, open(out_dir / "stderr.txt", "wb") as se:
        try:
            code = subprocess.run(argv, cwd=cwd, stdout=so, stderr=se, timeout=timeout_s).returncode
            timeout = False
        except subprocess.TimeoutExpired:
            code, timeout = None, True
    return {"exit": code, "timeout": timeout, "seconds": round(time.time() - t0, 3)}


def command_of(th, python=None):
    return [(python or sys.executable) if a == "{python}" else a for a in th["command"]]


def stage(pipeline_dir, data_dir, work, th):
    """Fresh work folder: <work>/<pipeline_dest>/ (the pipeline) and <work>/<input_name>/ (the data)."""
    work = Path(work)
    if work.exists():
        raise SystemExit(f"{work} exists; a re-run starts in a fresh folder")
    shutil.copytree(pipeline_dir, work / th["pipeline_dest"])
    shutil.copytree(data_dir, work / th["input_name"])
    return work


def run_one(pipeline_dir, data_dir, work, th, launch=local_launch, python=None):
    """Runs the pipeline once on one data set; returns the run record (the result is read from the work folder)."""
    before = without_cache(folder_files(pipeline_dir))
    data = folder_files(data_dir)
    stage(pipeline_dir, data_dir, work, th)
    rc = launch(command_of(th, python), work, Path(work) / "_log", th["timeout_s"])
    after = without_cache(folder_files(Path(work) / th["pipeline_dest"]))
    res_file = Path(work) / th["output_name"] / th["result_file"]
    return {"state": "RUN", "data_dir": str(data_dir), "input_manifest_sha256": tree_sha(data),
            "pipeline_sha256": tree_sha(before), "pipeline_sha256_after": tree_sha(after) if after else None,
            "pipeline_changed": bool(after) and after != before, "receipt": rc,
            "result_file": str(res_file), "result": read_json(res_file)}


# ---------- contract ----------

def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _walk(d, prefix, nums, others):
    if _is_num(d):
        nums[prefix or "value"] = d
    elif isinstance(d, dict):
        for k, v in d.items():
            _walk(v, f"{prefix}.{k}" if prefix else str(k), nums, others)
    elif isinstance(d, list):
        for n, v in enumerate(d):
            if isinstance(v, dict) and isinstance(v.get("name"), str):
                name = v["name"]
                rest = dict(v)
                rest.pop("name")
                if "value" in rest:
                    _walk(rest.pop("value"), name, nums, others)
                if _is_num(rest.get("uncertainty")):
                    nums[name + "_err"] = rest.pop("uncertainty")
                for k, x in rest.items():
                    _walk(x, f"{name}.{k}", nums, others)
            else:
                _walk(v, f"{prefix}[{n}]", nums, others)
    else:
        others.add(prefix)


def numbers(d):
    """{key: number} for every number in a result, at any depth (keys named as in the module notes)."""
    nums = {}
    _walk(d or {}, "", nums, set())
    return nums


def keys_of(d):
    """Every leaf key of a result, numbers and others."""
    nums, others = {}, set()
    _walk(d or {}, "", nums, others)
    return set(nums) | others


def numbers_differ(a, b, th):
    na, nb = numbers(a), numbers(b)
    diff = []
    for k in sorted(set(na) | set(nb)):
        x, y = na.get(k), nb.get(k)
        if x is None or y is None or not (math.isfinite(x) and math.isfinite(y)):
            if not (x is not None and y is not None and (x == y or (math.isnan(x) and math.isnan(y)))):
                diff.append(k)
        elif abs(x - y) > max(th["reproduce_abs_tol"], th["reproduce_rel_tol"] * max(abs(x), abs(y))):
            diff.append(k)
    return diff


def literals(code):
    """(value, decimals, line, text) of the float literals of a Python source."""
    out = []
    try:
        for t in tokenize.generate_tokens(io.StringIO(code).readline):
            if t.type == tokenize.NUMBER and "." in t.string and "j" not in t.string.lower():
                s = t.string.replace("_", "")
                mant = s.lower().split("e")[0]
                try:
                    out.append((float(s), len(mant.split(".")[1]) if "." in mant else 0, t.start[0], t.string))
                except ValueError:
                    continue
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return out


def hardcoded(pipeline_dir, result, th, given_text=""):
    """Literals of the pipeline's .py files equal to a value of the result to the decimals written; literals that
    appear in the text the analyst was given are left out."""
    skip = tuple(th.get("hardcoded_skip_suffixes", ()))
    vals = {k: v for k, v in numbers(result).items() if not k.endswith(skip)}
    hits = []
    pdir = Path(pipeline_dir)
    for f in sorted(pdir.rglob("*.py")) if pdir.is_dir() else []:
        for v, dec, line, raw in literals(f.read_text(encoding="utf-8", errors="replace")):
            if dec < th["hardcoded_min_decimals"] or raw in given_text:
                continue
            for k, x in vals.items():
                if abs(v - x) <= 0.5 * 10 ** -dec + 1e-12:
                    hits.append({"key": k, "value": x, "literal": raw, "file": f.relative_to(pdir).as_posix(),
                                 "line": line})
    return hits


def ran(rec):
    """None when the run ended well and wrote a result, else the reason."""
    if not rec or rec.get("state") != "RUN":
        return (rec or {}).get("state", "missing")
    rc = rec.get("receipt") or {}
    if rc.get("timeout"):
        return "timeout"
    if rc.get("exit") != 0:
        return f"exit {rc.get('exit')}"
    if rec.get("result") is None:
        return "no result file"
    return None


def contract(original, pipeline_dir, own, others, th, given_text="", collected_sha=None):
    """own / others[name]: run records (run_one, or the same keys from another launcher, with "result")."""
    out = {"passed": False, "stage_reached": 0, "failure_reasons": [], "steps": {},
           "hardcoded": hardcoded(pipeline_dir, original, th, given_text) if original else []}
    collected_sha = collected_sha or folder_sha(pipeline_dir)
    out["pipeline_sha256_collected"] = collected_sha
    if out["hardcoded"]:
        out["failure_reasons"].append("values of the original result written into the program: " +
                                      ", ".join(sorted({h["key"] for h in out["hardcoded"]})))
    entry = Path(pipeline_dir) / th["entry"]
    if not entry.is_file():
        out["steps"]["single_command"] = {"ok": False, "why": f"no {th['entry']}"}
        out["failure_reasons"].insert(0, f"no {th['entry']}")
        return out
    why = ran(own)
    out["steps"]["single_command"] = {"ok": why is None, "why": why, "argv": (own or {}).get("argv"),
                                      "input_dir": (own or {}).get("input_dir")}
    if why:
        out["failure_reasons"].insert(0, f"own input: {why}")
        return out
    out["stage_reached"] = 1
    if original is None:
        out["steps"]["reproduces"] = {"ok": False, "why": "no original result"}
        out["failure_reasons"].insert(0, "no original result to reproduce")
        return out
    res = own["result"]
    keys = sorted(keys_of(original) ^ keys_of(res))
    diff = numbers_differ(original, res, th)
    ok = not keys and not diff
    out["steps"]["reproduces"] = {"ok": ok, "keys_differ": keys, "numbers_differ": diff}
    if not ok:
        out["failure_reasons"].insert(0, "own input not reproduced: " + ", ".join(keys + diff))
        return out
    out["stage_reached"] = 2
    sides = {}
    for name, rec in (others or {}).items():
        why = ran(rec)
        row = {"ok": False, "why": why, "task_folder": (rec or {}).get("task_folder")}
        if why is None:
            problems = []
            if keys_of(rec["result"]) != keys_of(original):
                problems.append("keys differ from the original result")
            if rec.get("pipeline_changed"):
                problems.append("program changed by its own run")
            if collected_sha and rec.get("pipeline_sha256") and rec["pipeline_sha256"] != collected_sha:
                problems.append("program differs from the collected one")
            if not numbers_differ(original, rec["result"], th):
                problems.append("same numbers as on the original input")
            row.update(ok=not problems, problems=problems)
        sides[name] = row
        if not row["ok"]:
            out["failure_reasons"].append(f"{name} input: " + (why or "; ".join(row["problems"])))
    out["steps"]["other_inputs"] = sides
    if not sides:
        out["failure_reasons"].append("no re-run on another input")
    elif all(r["ok"] for r in sides.values()):
        out["stage_reached"] = 3
    out["passed"] = out["stage_reached"] == 3 and not out["failure_reasons"]
    return out


# ---------- recovery of known values and the card ----------

def tolerance_class(x, d, m):
    """Class of an absolute difference x against the data tolerance d and the method tolerance m."""
    if d is None or m is None:
        return "tolerance_missing"
    if x <= d:
        return "within_data"
    if x <= m:
        return "outside_data_within_method"
    return "outside_both"


def recovery(result, known, th):
    """Rows {quantity, known, got, err, data_tol, method_tol, class, ok} for each known quantity."""
    rec = th["recovery"]
    known = dict(known or {})
    tols = known.pop("tolerances", None) or {}
    got_all = numbers(result)
    rows = []
    for q, k in sorted(known.items()):
        per = rec.get("per_quantity", {}).get(q, {})
        d = (tols.get("data") or {}).get(q, per.get("data"))
        m = (tols.get("method") or {}).get(q, per.get("method"))
        got, err = got_all.get(q), got_all.get(q + th["err_suffix"])
        if got is None or not _is_num(k) or not math.isfinite(got):
            rows.append({"quantity": q, "known": k, "got": got, "err": err, "ok": False, "why": "missing"})
            continue
        cls = tolerance_class(abs(got - k), d, m)
        rows.append({"quantity": q, "known": k, "got": got, "err": err, "data_tol": d, "method_tol": m,
                     "class": cls, "ok": cls in rec["pass_classes"]})
    return rows


def card(contract_out, recoveries, th):
    """recoveries: {data name: rows of recovery()} for the data sets with known values."""
    reasons = []
    if not contract_out["passed"] or contract_out.get("hardcoded"):
        verdict = "hold"
        reasons += contract_out["failure_reasons"]
    elif not recoveries:
        verdict = "closer_check"
        reasons.append("no data with known values: recovery not judged")
    else:
        missed = [f"{d}: {r['quantity']}" + (" missing" if r.get("why") else
                                             f" {r['got']} vs known {r['known']} ({r['class']})")
                  for d, rows in recoveries.items() for r in rows if not r["ok"]]
        verdict = "closer_check" if missed or not any(recoveries.values()) else "use"
        reasons += missed or (["no known quantity in the known-value files"] if verdict != "use" else [])
    return {"tool": "rerun", "module_version": MODULE_VERSION, "verdict": verdict, "reasons": reasons,
            "contract": contract_out, "recovery": recoveries,
            "thresholds": {"file": th.get("_file"), "sha256": th.get("_sha256")}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipeline", required=True, help="frozen pipeline folder")
    ap.add_argument("--original", required=True, help="result file of the original analysis")
    ap.add_argument("--own", required=True, help="the original input data folder")
    ap.add_argument("--data", action="append", default=[], help="data folder with known values (repeatable)")
    ap.add_argument("--known", action="append", default=[], help="known values JSON of the --data at the same place")
    ap.add_argument("--thresholds", help=f"thresholds file (default {THRESHOLDS.name} beside this module)")
    ap.add_argument("--given", help="text the analyst was given (literals in it are not counted as hardcoded)")
    ap.add_argument("--work", default="rerun_work", help="folder for the fresh work folders (must not exist)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    th = load_thresholds(a.thresholds)
    work = Path(a.work)
    own = run_one(a.pipeline, a.own, work / "own", th)
    others, recs = {}, {}
    for k, d in enumerate(a.data, 1):
        name = f"data{k}"
        others[name] = run_one(a.pipeline, d, work / name, th)
        if k <= len(a.known):
            recs[name] = recovery(others[name]["result"], read_json(a.known[k - 1]), th)
    given = Path(a.given).read_text(encoding="utf-8", errors="replace") if a.given else ""
    c = contract(read_json(a.original), a.pipeline, own, others, th, given)
    out = card(c, recs, th)
    out["runs"] = {"own": own, **others}
    Path(a.out).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({"verdict": out["verdict"], "reasons": out["reasons"]}))


if __name__ == "__main__":
    main()
