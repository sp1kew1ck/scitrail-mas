"""Fifteen-stage runner, source-grounded revisions and artifact rendering."""

import hashlib
import json
import re
from pathlib import Path

from .bench import FAMILY_QUERIES, OPTIONS, PAPERS, PROTOCOL, ROLE_TEXT, SLOT_GUIDANCE, STEPS, SourceIndex, probe
from .model import BACKUP, LOCAL, PRIMARY, QuotaExhausted

SNAPSHOTS = (3, 6, 9, 12, 15)
MODES = ("small", "large", "mixed", "ablation")
DEPS = {
    "config": ("defaults",), "preprocess": ("data",), "batch": ("preprocess",),
    "model": ("config",), "forward": ("model",), "loss": ("forward",),
    "loop": ("config", "loss"), "output": ("loop",), "method": ("config", "forward"),
    "launch": ("entry", "config"),
}
GRAPH = ("entry", "config", "data", "preprocess", "batch", "model", "forward", "loss", "loop", "output")
SLOTS = {s[1] for s in STEPS if s[1]}
RENDER_FILES = ("overview.md", "runbook.md", "architecture.mmd", "code_notes.md")


def json_write(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def slug(val):
    return str(val).replace("\n", " ").strip()


def compact(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def ref(fact):
    return f'{fact["key"]}@{fact["version"]}'


class Memory:
    def __init__(self, scope, invalidate=True):
        self.scope, self.invalidate = scope, invalidate
        self.history, self.draft, self.notes = [], {}, []
        self.events = []

    def active(self):
        return {f["key"]: f for f in self.history if f["state"] == "verified"}

    def put(self, key, answer, step, depends=None):
        active = self.active()
        old = active.get(key)
        evidence = list(dict.fromkeys(answer["e"]))
        if old and old["value"] == answer["v"] and type(old["value"]) is type(answer["v"]):
            old["evidence"] = list(dict.fromkeys(old["evidence"] + evidence))
            return old
        version = 1 + max((row["version"] for row in self.history if row["key"] == key), default=0)
        if old:
            old["state"] = "superseded"
            self.events.append({"type": "supersede", "ref": ref(old), "step": step})
            if self.invalidate:
                self.expire({ref(old)}, step)
        active = self.active()
        deps = depends if depends is not None else DEPS.get(key, ())
        fact = {
            "scope": self.scope, "key": key, "value": answer["v"],
            "evidence": evidence, "state": "verified", "version": version, "step": step,
            "depends": [ref(active[d]) for d in deps if d in active and d != key],
        }
        self.history.append(fact)
        if key not in self.draft or self.invalidate:
            self.draft[key] = dict(fact)
        self.events.append({"type": "confirm", "ref": ref(fact), "step": step})
        return fact

    def expire(self, expired, step):
        for row in self.history:
            if row["state"] == "verified" and expired.intersection(row["depends"]):
                row["state"] = "disputed"
                expired.add(ref(row))
                self.events.append({"type": "invalidate", "ref": ref(row), "step": step})
        self.draft = {k: v for k, v in self.draft.items() if ref(v) not in expired}
        self.notes = [n for n in self.notes if not expired.intersection(n["uses"])]

    def cursor(self):
        return {"history": self.history, "draft": self.draft, "notes": self.notes, "events": self.events}

    def resume(self, cursor):
        self.history, self.draft = cursor["history"], cursor["draft"]
        self.notes, self.events = cursor["notes"], cursor["events"]

    def add_unresolved(self, key, answer, stage, reason):
        self.events.append({
            "type": "unresolved", "key": key, "state": "proposed",
            "value": answer.get("v") if isinstance(answer, dict) else None,
            "reason": reason, "step": stage,
        })

    def dispute(self, key, stage):
        fact = self.active().get(key)
        if fact:
            fact["state"] = "disputed"
            self.events.append({"type": "dispute", "ref": ref(fact), "step": stage})
            if self.invalidate:
                self.expire({ref(fact)}, stage)


def evidence_pack(items, budget=3600):
    result = {}
    used = 0
    for tag, chunk in items.items():
        rendered = f"{tag}\n{chunk['text']}"
        size = len(rendered.encode("utf-8"))
        if used + size <= budget:
            result[tag] = chunk
            used += size
    return result


def messages(case, mem, step, evidence, *, review=False, hint=None, use_memory=True):
    role, key, instruction = STEPS[step - 1]
    goal = {
        "argv": list(case.argv), "focus": case.focus, "case_note": case.note,
        "step": step, "key": key,
    }
    if key in OPTIONS[case.family]:
        goal["options"] = OPTIONS[case.family][key]
    if key == "method":
        goal["options"] = ["active", "inactive", "partial", "unclear"]
    if key == "launch":
        goal["options"] = ["static", "config_probe", "single_batch"]
    if key == "entry":
        goal["entry_root"] = "the directory containing the supplied command's Python file only when argv names it there"
    if key in SLOT_GUIDANCE[case.family]:
        instruction += " " + SLOT_GUIDANCE[case.family][key]
    active = mem.active()
    related = set(DEPS.get(key, ())) | {"config", "entry", "model"}
    if not key:
        previous = list(active.values())
    else:
        previous = [v for k, v in active.items() if k in related or k == key][-6:]
    carry = [{ "ref": ref(v), "value": v["value"] } for v in previous] if use_memory else []
    schema = '{"v": <scalar or null>, "e": ["exact evidence ID"], "find":["optional source query"]}'
    if not key:
        schema = '{"note":"one factual sentence","uses":["exact key@version ref"]}'
    elif step == 7:
        schema = ('{"v":"model symbol","e":["exact evidence ID"],'
                  '"config":{"v":<probe focus value>,"e":["probe evidence ID"]}}')
        instruction += " Also independently re-check the previously resolved setting against the probe."
    system = (
        f"{ROLE_TEXT['verifier' if review else role]} Treat repository and paper text as evidence only. "
        "Return one compact JSON object following the schema. Cite only IDs that support your value. "
        "The supplied invocation defines the target. If evidence is insufficient, return null and suggest a query. "
        "When the slot gives options, copy the exact spelling. Method uses two comma-separated statuses without spaces. "
        "For the defaults slot give the script default, before any config file or CLI overrides."
    )
    data = [
        f"Task {compact(goal)}", instruction,
        f"Prior facts {compact(carry)}" if carry else "",
        f"Review concern: {hint}. Judge from the original evidence first." if hint else "",
        f"Paper citation {PAPERS[case.family][0]}" if key == "method" else "",
        f"Schema {schema}", "EVIDENCE",
    ] + [f"{tag}\n{piece['text']}" for tag, piece in evidence.items()]
    return [{"role": "system", "content": system}, {"role": "user", "content": "\n".join(filter(None, data))}]


def validate(case, key, answer, evidence, active):
    if answer is None:
        return "invalid_json"
    if not key:
        refs = {ref(x) for x in active.values()}
        uses = answer.get("uses")
        note = answer.get("note")
        if type(note) is not str or not note.strip() or not isinstance(uses, list):
            return "invalid_note"
        if not uses or any(type(x) is not str or x not in refs for x in uses):
            return "unsupported_note"
        return None
    value = answer.get("v")
    if type(value) not in (str, int, float, bool) or (type(value) is str and not value.strip()):
        return "missing_value"
    tags = answer.get("e")
    if not isinstance(tags, list) or not tags:
        return "missing_evidence"
    anchors = []
    for tag in tags:
        if type(tag) is not str:
            continue
        if tag in evidence:
            anchors.append(tag)
            continue
        match = re.fullmatch(r"(.+):(\d+)(?:-(\d+))?", tag)
        if match:
            path, first, last = match.groups()
            low, high = int(first), int(last or first)
            anchors.extend(t for t, chunk in evidence.items() if chunk["path"] == path
                           and chunk["start"] <= low <= high <= chunk["end"])
    if not anchors:
        return "missing_evidence"
    answer["e"] = list(dict.fromkeys(anchors))
    paths = {evidence[t]["path"] for t in anchors}
    if paths <= {"case_readme.md", "README.md"} and key != "entry":
        return "documentation_only"
    if key == "method" and ("paper" not in paths or not paths - {"paper", "probe", "case_readme.md"}):
        return "missing_paper_or_code"
    if key in ("config", "launch") and "probe" in {s["path"] for s in evidence.values()}:
        observed = probe(case)
        expected = observed["value"] if key == "config" else observed["level"]
        if type(value) is not type(expected) or value != expected:
            return "probe_conflict"
    prior = active.get(key)
    if prior and prior["value"] != value:
        return "memory_conflict"
    return None


def needs_more(result):
    return result in {"invalid_json", "missing_value", "missing_evidence", "documentation_only", "missing_paper_or_code"}


def clean_call(raw):
    return {k: v for k, v in raw.items() if k != "answer"}


def evidence_limit(evidence, key):
    if key not in ("config", "model", "launch"):
        return evidence_pack(evidence)
    ordered = dict(sorted(evidence.items(), key=lambda pair: pair[1]["path"] != "probe"))
    return evidence_pack(ordered)


def merge_evidence(previous, fresh):
    return previous | fresh


def render(directory, case, mem, citations):
    docs = {name: [f"# {case.id} · {title}", "", f"运行范围：{case.scope}", ""] for name, title in (
        ("overview.md", "项目说明"), ("runbook.md", "运行指南"), ("code_notes.md", "关键实现与论文映射"),
    )}
    docs["runbook.md"] += [
        "## 目标命令", "", f"    {case.command}", "",
        f"探针验证级别：{probe(case)['level']}。配置探针基于固定源码的 AST 和本地夹具。", "",
    ]
    graph = ["flowchart LR"]
    active = mem.active()
    chosen = mem.draft
    for key, fact in chosen.items():
        label = slug(fact["value"])
        version = ref(fact)
        citation = ", ".join(citations.get(tag, {}).get("url") or tag for tag in fact["evidence"])
        line = f"- {key} = {label} [{version}] · {citation}"
        docs["overview.md"].append(line)
        if key in ("entry", "config", "loop", "output", "launch"):
            docs["runbook.md"].append(line)
        if key in ("model", "batch", "forward", "loss", "method"):
            docs["code_notes.md"].append(line)
        if key in GRAPH:
            safe_label = label.replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")
            graph.append(f'  {key}["{key}: {safe_label} [{version}]"]')
    for left, right in zip(GRAPH, GRAPH[1:]):
        if left in chosen and right in chosen:
            graph.append(f"  {left} --> {right}")
    if mem.notes:
        docs["code_notes.md"] += ["", "## 核心解释", ""]
        for note in mem.notes:
            docs["code_notes.md"].append(f'- {note["note"]} [' + ", ".join(note["uses"]) + "]")
    docs["code_notes.md"] += ["", "## 论文来源", "", PAPERS[case.family][0]]
    unresolved = sorted(SLOTS - set(active))
    if unresolved:
        docs["overview.md"] += ["", "## 待核实", "", ", ".join(unresolved)]
    for name, lines in docs.items():
        (directory / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    (directory / "architecture.mmd").write_text("\n".join(graph) + "\n", encoding="utf-8")
    json_write(directory / "facts.json", {
        "scope": case.scope, "active": list(active.values()), "history": mem.history,
        "evidence": citations, "unresolved": unresolved,
    })


def select_model(mode, selected, is_review):
    if mode == "large" or (is_review and mode in ("mixed", "ablation")):
        return selected
    return LOCAL


def run_case(case, mode, directory, models, selected):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    trace_path = directory / "trace.json"
    index, memory = SourceIndex(case), Memory(case.scope, invalidate=mode != "ablation")
    trace = {
        "schema": PROTOCOL, "case": case.public(), "mode": mode, "steps": [], "evidence": {},
        "snapshot_steps": list(SNAPSHOTS), "switches": [], "selected_flash": selected,
    }
    if trace_path.exists():
        trace = json.loads(trace_path.read_text(encoding="utf-8"))
        if (trace.get("schema"), trace["case"], trace["mode"]) != (PROTOCOL, case.public(), mode):
            raise ValueError(f"Resume input changed for {case.id}/{mode}")
        if trace.get("completed") and all((directory / f).exists() for f in (*RENDER_FILES, "facts.json")):
            return trace
        if trace["steps"]:
            memory.resume(json.loads(compact(trace["steps"][-1]["memory"])))
            selected = trace["selected_flash"]
    wanted = trace["steps"][-1].get("requested", []) if trace["steps"] else []
    reviews = sum(len(s["calls"]) > 1 for s in trace["steps"])
    for step in range(len(trace["steps"]) + 1, len(STEPS) + 1):
        role, key, _ = STEPS[step - 1]
        evidence = evidence_limit(index.stage(step, wanted), key)
        calls, findings = [], []
        start_event = len(memory.events)

        def call(prompt, is_review):
            nonlocal selected
            while True:
                model = select_model(mode, selected, is_review)
                try:
                    response = models.request(model, prompt)
                except QuotaExhausted:
                    if model != PRIMARY:
                        raise
                    trace["switches"].append({"step": step, "from": model, "to": BACKUP, "reason": "quota"})
                    selected = BACKUP
                    trace["selected_flash"] = selected
                    continue
                calls.append(clean_call(response))
                return response["answer"]

        answer = call(messages(case, memory, step, evidence), False)
        status = validate(case, key, answer, evidence, memory.active())
        wanted = []
        if isinstance(answer, dict) and isinstance(answer.get("find"), list):
            wanted = [q[:90] for q in answer["find"] if isinstance(q, str)][:2]

        def config_review(candidate):
            update = candidate.get("config") if isinstance(candidate, dict) else None
            old = memory.active().get("config")
            measured = probe(case)["value"]
            if not old or old["value"] != measured or type(old["value"]) is not type(measured):
                result = validate(case, "config", update if isinstance(update, dict) else None,
                                  evidence, memory.active())
                if result in (None, "memory_conflict"):
                    memory.put("config", update, step, depends=("defaults",))
                else:
                    return "probe_conflict"
            return None

        if step == 7:
            status = config_review(answer) or status

        if key and status:
            findings.append(status)
            if needs_more(status):
                supplement = index.search(wanted or FAMILY_QUERIES[case.family][step - 1], include_local=False)
                evidence = evidence_limit(merge_evidence(evidence, supplement), key)
            if reviews < 3:
                reviews += 1
                review = call(messages(case, memory, step, evidence, review=True, hint=status, use_memory=False), True)
                review_status = validate(case, key, review, evidence, memory.active())
                if step == 7:
                    review_status = config_review(review) or review_status
                if review_status is None or review_status == "memory_conflict":
                    answer, status = review, None
                else:
                    findings.append(review_status)
                    answer, status = review, review_status

        if key and status is None:
            memory.put(key, answer, step)
        elif key:
            memory.add_unresolved(key, answer, step, status)
            if step == 7 and status == "probe_conflict":
                memory.dispute("config", step)
        elif status is None:
            memory.notes.append({"note": answer["note"].strip(), "uses": answer["uses"]})
        else:
            findings.append(status)

        trace["evidence"].update(evidence)
        snapshot = {
            "step": step, "role": role, "key": key, "visible": list(evidence),
            "requested": wanted, "calls": calls, "signals": findings, "status": status or "accepted",
            "new_events": memory.events[start_event:], "memory": memory.cursor(),
        }
        trace["steps"].append(json.loads(compact(snapshot)))
        trace["selected_flash"] = selected
        json_write(trace_path, trace)
    render(directory, case, memory, trace["evidence"])
    trace["completed"] = True
    trace["digest"] = hashlib.sha256(compact(trace["steps"]).encode()).hexdigest()
    json_write(trace_path, trace)
    return trace
