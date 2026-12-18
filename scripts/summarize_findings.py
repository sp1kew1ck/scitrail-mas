"""Populate narrative totals after all four archived groups finish."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scitrail.engine import json_write
from scitrail.model import LOCAL
from scitrail.score import aggregate

out = ROOT / "submission"
runs = ROOT / "runs/formal"
price = json.loads((out / "prices.json").read_text(encoding="utf-8"))["models"]
summary = aggregate(runs, "formal", price)
groups = summary["modes"]
assert len(groups) == 4 and all(x["finished"] == 12 for x in groups.values())
index = {(r["mode"], r["case"]):r for r in summary["cases"]}
analysis = json.loads((out / "analysis.json").read_text(encoding="utf-8"))
small, large, mixed, ablation = (groups[x] for x in ("small","large","mixed","ablation"))
analysis["models"] = "、".join(sorted({m for x in groups.values() for m in x["tokens"] if m != LOCAL}))
paired = [k for (mode,k) in index if mode == "small"]
both = sum(index["mixed",k]["success"] and index["large",k]["success"] for k in paired)
analysis["result_notes"] = (
    f'混合组与全大组共同通过 {both} 例。事实通过比例分别为 {mixed["all_fact_recall"]:.1%} '
    f'和 {large["all_fact_recall"]:.1%}。消融组通过 {ablation["passed"]} 例，单次运行的总通过数同时受取证和语义判断影响。'
)
assert index["ablation","nano-resume"]["stale"].get("architecture.mmd") == ["config@1"]
assert index["ablation","nano-resume"]["facts"]["config"]
assert not index["mixed","wlm-override"]["facts"]["method"]
analysis["conclusion"] = (
    f'在这批用例上，混合组通过 {mixed["passed"]}/12，'
    f'全小和全大分别通过 {small["passed"]}/12 与 {large["passed"]}/12。'
    f'混合组的云端等价费用较全大低 {1-mixed["equivalent_cny"]/large["equivalent_cny"]:.1%}。'
    f'自动失效组记录 {mixed["stale_refs"]} 处过期引用，消融组记录 {ablation["stale_refs"]} 处。'
    '这个消融说明修订传播可以纠正恢复用例中的旧值。对整体成功率的影响需要重复运行验证。'
)
json_write(out / "analysis.json", analysis)
