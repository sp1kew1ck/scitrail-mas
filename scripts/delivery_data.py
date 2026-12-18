"""Archive grouped trajectories and build the data used by the report and slides."""

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scitrail.bench import load_cases  # noqa: E402
from scitrail.engine import MODES, json_write  # noqa: E402
from scitrail.score import aggregate  # noqa: E402

RUNS = ROOT / "runs/formal"
OUT = ROOT / "submission"
MODENAME = {"small": "全小", "large": "全大", "mixed": "混合", "ablation": "记忆消融"}


def main():
    prices = json.loads((OUT / "prices.json").read_text(encoding="utf-8"))["models"]
    summary = aggregate(RUNS, "formal", prices)
    assert all(summary["modes"].get(m, {}).get("finished") == 12 for m in MODES), "48 completed runs required."
    metrics = []
    for mode in MODES:
        data = summary["modes"][mode]
        cases = []
        for c in load_cases("formal"):
            file = RUNS / mode / c.id / "trace.json"
            trace = json.loads(file.read_text(encoding="utf-8"))
            cases.append({
                "case": trace["case"], "file": f"{c.id}/trace.json",
                "sha256_lf": hashlib.sha256(file.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                "switches": trace["switches"],
                "steps": [
                    {key: value for key, value in step.items() if key not in ("memory", "calls")}
                    | {"calls": [{k: v for k, v in call.items() if k != "content"} for call in step["calls"]]}
                    for step in trace["steps"]
                ],
            })
        json_write(RUNS / mode / "trace.json", {"mode": mode, "cases": cases})
        tokens = data["tokens"]
        metrics.append({
            "mode": mode, "name": MODENAME[mode], "pass": data["passed"],
            "success_rate": data["success_rate"], "memory_f1": data["memory_f1"],
            "all_fact_recall": data["all_fact_recall"], "graph_f1": data["graph_f1"],
            "local_tokens": sum(v["total"] for k, v in tokens.items() if k.startswith("qwen")),
            "cloud_tokens": sum(v["total"] for k, v in tokens.items() if k.startswith("deepseek")),
            "total_tokens": sum(v["total"] for v in tokens.values()),
            "local_seconds": sum(v["seconds"] for k, v in tokens.items() if k.startswith("qwen")),
            "strong_call_ratio": data["strong_call_ratio"], "calls": data["calls"],
            "equivalent_cny": data["equivalent_cny"], "stale_refs": data["stale_refs"],
            "api_payable_cny_estimate": 0,
            "api_bill_verified": False,
            **{k: data["family_passes"][k] for k in ("nano", "wlm", "pyg")},
        })
    json_write(OUT / "metrics.json", metrics)
    paired = {
        r["case"]: {} for r in summary["cases"]
    }
    for row in summary["cases"]:
        paired[row["case"]][row["mode"]] = {
            "success": row["success"], "memory_f1": row["memory_f1"],
            "stale_ref_count": sum(len(v) for v in row["stale"].values()),
        }
    json_write(OUT / "paired-cases.json", paired)
    with (OUT / "metrics.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, metrics[0].keys())
        writer.writeheader()
        writer.writerows(metrics)
    return metrics


if __name__ == "__main__":
    main()
