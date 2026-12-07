"""usage: python -m pytest test_rerun.py"""
import json
import subprocess
import sys
from pathlib import Path

import rerun as rr

HERE = Path(__file__).resolve().parent
READS = """import json, sys
from pathlib import Path
v = float((Path(sys.argv[1]) / "value.txt").read_text())
out = Path(sys.argv[2]); out.mkdir()
(out / "result.json").write_text(json.dumps({"x": v * 2, "x_err": 0.1}))
"""
FIXED = """import json, sys
from pathlib import Path
out = Path(sys.argv[2]); out.mkdir()
(out / "result.json").write_text(json.dumps({"x": 2.468, "x_err": 0.1}))
"""


def setup(tmp_path, code):
    pipe = tmp_path / "pipeline"
    pipe.mkdir()
    (pipe / "run.py").write_text(code)
    for name, v in (("own", "1.234"), ("d1", "2.0"), ("d2", "3.0")):
        (tmp_path / name).mkdir()
        (tmp_path / name / "value.txt").write_text(v)
    (tmp_path / "orig.json").write_text(json.dumps({"x": 2.468, "x_err": 0.1}))
    tol = {"data": {"x": 0.2}, "method": {"x": 0.5}}
    (tmp_path / "k1.json").write_text(json.dumps({"x": 4.1, "tolerances": tol}))
    (tmp_path / "k2.json").write_text(json.dumps({"x": 9.0, "tolerances": tol}))
    return pipe


def cli(tmp_path, *extra):
    r = subprocess.run([sys.executable, str(HERE / "rerun.py"), "--pipeline", str(tmp_path / "pipeline"),
                        "--original", str(tmp_path / "orig.json"), "--own", str(tmp_path / "own"),
                        "--work", str(tmp_path / "work"), "--out", str(tmp_path / "card.json"), *map(str, extra)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads((tmp_path / "card.json").read_text())


def test_use_when_contract_holds_and_known_values_are_recovered(tmp_path):
    setup(tmp_path, READS)
    c = cli(tmp_path, "--data", tmp_path / "d1", "--known", tmp_path / "k1.json")
    assert c["verdict"] == "use" and c["contract"]["passed"] and c["recovery"]["data1"][0]["ok"]
    assert c["thresholds"]["sha256"] == rr.file_sha(rr.THRESHOLDS)


def test_closer_check_when_a_known_value_is_missed_or_none_given(tmp_path):
    setup(tmp_path, READS)
    c = cli(tmp_path, "--data", tmp_path / "d1", "--known", tmp_path / "k1.json",
            "--data", tmp_path / "d2", "--known", tmp_path / "k2.json")
    assert c["verdict"] == "closer_check" and c["reasons"] == ["data2: x 6.0 vs known 9.0 (outside_both)"]
    th = rr.load_thresholds()
    assert rr.card({"passed": True, "failure_reasons": [], "hardcoded": []}, {}, th)["verdict"] == "closer_check"


def test_hold_when_the_program_ignores_its_input(tmp_path):
    setup(tmp_path, FIXED)
    c = cli(tmp_path, "--data", tmp_path / "d1", "--known", tmp_path / "k1.json")
    assert c["verdict"] == "hold"
    assert any("written into the program" in r for r in c["reasons"])
    assert any("same numbers" in r for r in c["reasons"])


TH = {"err_suffix": "_err", "recovery": {"pass_classes": ["within_data", "outside_data_within_method"],
                                         "per_quantity": {}}}


def test_numbers_are_read_at_any_depth():
    r = {"status": "complete", "quantities": [{"name": "period", "value": 3.1, "uncertainty": 0.02},
                                              {"name": "log_age", "value": 9.2,
                                               "uncertainty": {"statistical": 0.03, "systematic": 0.04}}],
         "fit": {"chi2": 1.5}}
    n = rr.numbers(r)
    assert n["period"] == 3.1 and n["period_err"] == 0.02 and n["log_age"] == 9.2
    assert n["log_age.uncertainty.systematic"] == 0.04 and n["fit.chi2"] == 1.5
    th = {"reproduce_abs_tol": 1e-9, "reproduce_rel_tol": 1e-6}
    r2 = json.loads(json.dumps(r))
    r2["quantities"][0]["value"] = 3.4
    assert rr.numbers_differ(r, r2, th) == ["period"]


def test_recovery_uses_the_two_tolerances_not_the_reported_sigma():
    known = {"x": 4.0, "tolerances": {"data": {"x": 0.1}, "method": {"x": 0.3}}}
    row = lambda got, err: rr.recovery({"x": got, "x_err": err}, known, TH)[0]  # noqa: E731
    assert row(4.05, 0.01)["class"] == "within_data"
    assert row(4.2, 0.01)["class"] == "outside_data_within_method" and row(4.2, 0.01)["ok"]
    big = row(5.0, 1.0)
    assert big["class"] == "outside_both" and not big["ok"]       # a wide sigma does not rescue it
    miss = rr.recovery({"x": 4.0}, {"x": 4.0}, TH)[0]
    assert miss["class"] == "tolerance_missing" and not miss["ok"]
