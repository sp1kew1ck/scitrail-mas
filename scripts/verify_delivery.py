"""Validate final counts and common document package invariants."""
import json
import hashlib
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "submission"
RUNS = ROOT / "runs/formal"
NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main():
    group = ("small", "large", "mixed", "ablation")
    reference = {x["id"] for x in load(ROOT / "bench/cases.json")["formal"]}
    for mode in group:
        summary = load(RUNS / mode / "trace.json")
        assert {x["case"]["id"] for x in summary["cases"]} == reference
        assert all(len(x["steps"]) == 15 for x in summary["cases"])
        for case in summary["cases"]:
            trace_path = RUNS / mode / case["file"]
            trace = load(trace_path)
            assert trace["completed"] and len(trace["steps"]) == 15
            assert trace["mode"] == mode
            assert [step["step"] for step in trace["steps"]] == list(range(1, 16))
            assert trace["snapshot_steps"] == [3, 6, 9, 12, 15]
            actual = hashlib.sha256(trace_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            assert actual == case["sha256_lf"]
    assert len(load(OUT / "analysis.json")["failures"]) >= 2
    with ZipFile(OUT / "Scitrail-MAS.pptx") as presentation:
        for i in range(1, 9):
            xml = ET.fromstring(presentation.read(f"ppt/slides/slide{i}.xml"))
            assert xml.findall(".//a:t", NS), f"Slide {i} has no editable copy."
        assert presentation.testzip() is None
    info = subprocess.run(["pdfinfo", str(OUT / "Scitrail-MAS.pdf")], capture_output=True,
                          encoding="utf-8", errors="replace", check=True).stdout
    assert any(row.startswith("Pages:") and row.split()[-1] == "6" for row in info.splitlines())
    rehearsal = load(OUT / "rehearsal-timing.json")
    assert 300 <= rehearsal["TotalSeconds"] <= 360
    print("48 complete traces, 6 PDF pages, 8 editable slides, and a 5–6 minute rehearsal.")


if __name__ == "__main__":
    main()
