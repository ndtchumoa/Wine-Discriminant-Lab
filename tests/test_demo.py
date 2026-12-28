"""Compare offline JavaScript output with the Python models and saved tables."""
import json
import shutil
import subprocess

import numpy as np
import pytest

from demo.build import dataset, rows
from wine_lab.audit import ROOT
from wine_lab.publication import OUT, predict


def test_demo_payload():
    payload = dataset()
    assert len(payload["data"]) == len(payload["predictions"]) == 178
    assert len(payload["subsets"]) == 2379
    assert len(payload["probs"]["3"]) == len(payload["probs"]["13"]) == 178
    assert [int(r["actual"]) for r in payload["predictions"]] == [r[0] for r in payload["data"]]


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js required for JS parity test")
def test_demo_decisions():
    payload = dataset()
    code = (ROOT/"demo/main.js").read_text(encoding="utf8")
    script = """
const document = {addEventListener(){}};
const WINE=JSON.parse(require('fs').readFileSync(0,'utf8'));
""" + code.split('$("version").textContent=')[0] + """
const cases = {};
for (const k of [3,13]){
  const probs = data.map(r=>predict(k,models[k].idx.map(i=>r[i+1])));
  const scores = [equal,[[0,1,1],[5,0,1],[1,1,0]],[[0,5,1],[1,0,1],[1,1,0]]]
    .map(cost=>simulate(k,cost));
  cases[k]={probs,scores};
}
console.log(JSON.stringify(cases));
"""
    result = subprocess.run(["node", "-e", script], input=json.dumps(payload),
                            capture_output=True, encoding="utf8", check=True)
    cases = json.loads(result.stdout)
    params = json.loads((OUT/"parameters.json").read_text())
    for k, case in cases.items():
        model = params["models"][k]
        idx = payload["models"][k]["idx"]
        expected = [predict(model, [r[i+1] for i in idx]) for r in payload["data"]]
        np.testing.assert_allclose(case["probs"], expected, atol=1e-10)
        for name, score in zip(["equal", "2_to_1", "1_to_2"], case["scores"]):
            for ref in rows("05_bayes_decision/summary.csv"):
                if ref["scenario"] == name and ref["k"] == k:
                    actual = score["base" if ref["rule"] == "map" else "choice"]
                    assert actual["errors"] == int(ref["errors"])
                    assert actual["ecm"] == pytest.approx(float(ref["ecm"]))
