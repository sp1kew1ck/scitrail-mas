"""Public cases, source retrieval, and bounded probes of pinned source."""

import argparse
import ast
import json
import shlex
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "bench"
PROTOCOL = "scitrail-2"

FAMILIES = {
    "nano": ("karpathy/nanoGPT", "3adf61e154c3fe3fca428ad6bc3818b27a3b8291", ""),
    "wlm": ("pytorch/examples", "acc295dc7b90714f1bf47f06004fc19a7fe235c4", "word_language_model/"),
    "pyg": ("pyg-team/pytorch_geometric", "767ddba738b9203640c7b94279afaf7cfe210e1e", ""),
}

# Slots define the common analysis protocol, including keys used only in memory or documentation.
STEPS = (
    ("explorer", "entry", "Name the Python entry script as a repository-relative path."),
    ("explorer", "defaults", "Find the original default for the case's focus setting. Record only its scalar value."),
    ("verifier", "config", "Resolve the effective value of the focus setting for this run. Use the same scalar type as the source."),
    ("explorer", "data", "Name the dataset loader class or callable (unqualified symbol)."),
    ("explorer", "preprocess", "Name the main preprocessing function or transform relevant to the target mode (unqualified symbol)."),
    ("explorer", "batch", "Identify the tensor/array layout consumed by the model. Use the option vocabulary."),
    ("explorer", "model", "Name the concrete backbone or model class (unqualified symbol)."),
    ("explorer", "forward", "Name one central forward primitive used in this execution. Use the option vocabulary."),
    ("verifier", "loss", "Name the loss function or class (unqualified symbol)."),
    ("explorer", "loop", "Name the effective optimizer/update strategy. Use the option vocabulary."),
    ("explorer", "output", "Give the checkpoint path or output destination. Use the option vocabulary."),
    ("verifier", "method", "Map the two numbered paper method items to the configured execution. Return two statuses in order, joined by a comma."),
    ("verifier", "launch", "Classify the highest verified level for this supplied invocation. Use the observed probe level where present."),
    ("writer", None, "Write one brief code-explanation note from the accepted facts and cite its fact refs. Do not introduce new facts."),
    ("verifier", None, "Audit the draft; write one brief note about evidence coverage using existing fact refs."),
)

FAMILY_QUERIES = {
    "nano": (
        ("readme", "configurator.py"), ("n_layer =", "batch_size ="), ("init_from ==", "for arg in sys.argv", "n_layer ="),
        ("data = np.memmap", "data_dir ="), ("def encode(", "train_ids ="), ("def get_batch(", "torch.stack"),
        ("gptconf =", "model = GPT"), ("scaled_dot_product_attention", "masked_fill"), ("F.cross_entropy", "targets is not None"),
        ("AdamW(", "configure_optimizers("), ("torch.save(", "out_dir ="),
        ("paper", "is_causal=True", "wte.weight ="), ("probe", "configurator.py"), (), (),
    ),
    "wlm": (
        ("readme", "ArgumentParser("), ("default='LSTM'", "action='store_true'"), ("args.model", "use_optimizer"),
        ("corpus = data.Corpus(", "class Corpus"), ("def batchify", "return data.to(device)"), ("def get_batch(", ".t().contiguous()"),
        ("model = TransformerModel", "model = RNNModel", "nn.GRU("), ("self.rnn(", "output = self.encoder", "generate_square"),
        ("nn.NLLLoss", "criterion(output"), ("torch.optim.AdamW", "optimizer.step()", "p.add_"),
        ("torch.save", "default='model.pt'"),
        ("paper", "decoder.weight = self.encoder.weight", "self.input_emb = nn.Embedding",
         "self.decoder = nn.Linear(ninp", "mask=self.src_mask", "model = TransformerModel"),
        ("probe", "parse_args()"), (), (),
    ),
    "pyg": (
        ("ArgumentParser(", "readme"), ("default='Cora'", "action='store_true'"),
        ("args.use_gdc", "args.dataset"), ("dataset = Planetoid", "data = dataset[0]"),
        ("transform=T.NormalizeFeatures", "transform = T.GDC", "data = transform(data)"),
        ("data.x, data.edge_index", "data.train_mask"), ("class GCN(", "self.conv2 = GCNConv"),
        ("self.conv1(", "return self.propagate", "gcn_norm("), ("F.cross_entropy", "data.train_mask"),
        ("torch.optim.Adam", "optimizer.step()"), ("print(", "best_val_acc", "if args.wandb"),
        ("paper", "normalize=not args.use_gdc", "self.propagate(", "if args.use_gdc:"), ("probe", "parse_args()"), (), (),
    ),
}

OPTIONS = {
    "nano": {"batch": ["batch,time", "time,batch", "nodes,features"],
             "forward": ["causal_attention", "bidirectional_attention"],
             "loop": ["AdamW", "SGD"], "output": ["out-shakespeare-char/ckpt.pt", "out/ckpt.pt"]},
    "wlm": {"batch": ["batch,time", "time,batch", "nodes,features"],
            "forward": ["recurrent", "causal_attention", "bidirectional_attention"],
            "loop": ["AdamW", "manual_sgd"],
            "output": ["model.pt", "model-transformer.pt"]},
    "pyg": {"batch": ["batch,time", "time,batch", "nodes,features"],
            "forward": ["message_passing", "causal_attention"],
            "loop": ["Adam", "AdamW"], "output": ["stdout", "checkpoint"]},
}

SLOT_GUIDANCE = {
    "nano": {"data": "Identify the NumPy callable used to read the binary files inside the loader, excluding the surrounding batch function.",
             "preprocess": "Find the local function that maps raw characters to integer IDs.",
             "batch": "Determine dimensions of the input produced by torch.stack, in order."},
    "wlm": {"preprocess": "Find the function that rearranges the corpus into parallel sequence columns.",
            "batch": "Determine the order after view followed by transpose. Report the layout before flattening the targets.",
            "model": "Report the top-level class instantiated by the training script. Its backbone can be internal.",
            "method": "Compare against the selected class. RNN and Transformer are separate alternatives. Separate embedding and output weights mean no tying unless the selected path aliases their parameters."},
    "pyg": {"preprocess": "When a transform is applied to the graph after dataset retrieval, name that transform. Otherwise give the dataset transform."},
}

PAPERS = {
    "nano": (
        "Attention Is All You Need §3.2.3 (https://arxiv.org/abs/1706.03762); "
        "Language Models are Unsupervised Multitask Learners §2.3 "
        "(https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf)",
        "1. Decoder self-attention masks future positions.\n"
        "2. The input embedding matrix is also used for the final vocabulary projection.",
    ),
    "wlm": (
        "Attention Is All You Need §3.2.3 and §3.4 (https://arxiv.org/abs/1706.03762)",
        "1. A causal self-attention mask prevents attention to future tokens.\n"
        "2. The token embedding also supplies the final output projection weights.",
    ),
    "pyg": (
        "Semi-Supervised Classification with Graph Convolutional Networks §2 (https://arxiv.org/abs/1609.02907)",
        "1. A graph convolution aggregates neighbor messages.\n"
        "2. The layer computes symmetric degree normalization on the adjacency.",
    ),
}

ROLE_TEXT = {
    "explorer": "You inspect source and propose one typed fact for the configured run.",
    "verifier": "You independently check the configured behavior against source and measurements.",
    "writer": "You explain the configured implementation using the accepted fact references.",
}


@dataclass(frozen=True)
class Case:
    id: str
    family: str
    category: str
    focus: str
    argv: tuple
    note: str = ""
    doc: str = ""
    saved_layers: int | None = None

    @property
    def scope(self):
        return f"{FAMILIES[self.family][1]}:{self.id}"

    @property
    def root(self):
        return BENCH / "sources" / self.family

    @property
    def command(self):
        return "python " + shlex.join(self.argv)

    def public(self):
        return {
            "id": self.id, "scope": self.scope, "category": self.category,
            "focus": self.focus, "argv": list(self.argv), "note": self.note,
            "paper": PAPERS[self.family][0],
        }


def load_cases(split):
    rows = json.loads((BENCH / "cases.json").read_text(encoding="utf-8"))[split]
    return [Case(**{**row, "argv": tuple(row["argv"])}) for row in rows]


def literal_assignments(tree):
    values = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
            continue
        try:
            values[node.targets[0].id] = ast.literal_eval(node.value)
        except (ValueError, TypeError):
            continue
    return values


def parse_argparse(case):
    # Rebuild the upstream literal declarations without importing training dependencies.
    tree = ast.parse((case.root / case.argv[0]).read_text(encoding="utf-8"))
    p = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    converters = {"str": str, "int": int, "float": float}
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call) or not isinstance(n.func, ast.Attribute) or n.func.attr != "add_argument":
            continue
        args = [ast.literal_eval(a) for a in n.args]
        params = {}
        for kw in n.keywords:
            if kw.arg in ("default", "action", "choices", "dest"):
                params[kw.arg] = ast.literal_eval(kw.value)
            elif kw.arg == "type":
                params["type"] = converters[kw.value.id]
        p.add_argument(*args, **params)
    return vars(p.parse_args(case.argv[1:]))


def nano_probe(case):
    train = ast.parse((case.root / "train.py").read_text(encoding="utf-8"))
    values = literal_assignments(train)
    for arg in case.argv[1:]:
        if arg.startswith("--"):
            key, value = arg[2:].split("=", 1)
            try:
                values[key] = ast.literal_eval(value)
            except ValueError:
                values[key] = value
        else:
            values.update(literal_assignments(ast.parse((case.root / arg).read_text(encoding="utf-8"))))
    if values["init_from"] == "resume":
        if case.saved_layers is None:
            raise ValueError("Resume probe needs a checkpoint metadata fixture.")
        values["n_layer"] = case.saved_layers
    return values


def probe(case):
    values = nano_probe(case) if case.family == "nano" else parse_argparse(case)
    observed = {
        "focus": case.focus, "value": values[case.focus], "level": "config_probe",
        "method": "AST-derived option parsing in a controlled fixture",
    }
    if case.family == "nano":
        # Check the actual Block comprehension and run its range on the parsed layer count.
        model = ast.parse((case.root / "model.py").read_text(encoding="utf-8"))
        block = next(n for n in ast.walk(model) if isinstance(n, ast.ListComp)
                     and isinstance(n.elt, ast.Call) and isinstance(n.elt.func, ast.Name)
                     and n.elt.func.id == "Block")
        assert ast.unparse(block.generators[0].iter) == "range(config.n_layer)"
        observed["block_count"] = sum(1 for _ in range(values["n_layer"]))
    return observed


class SourceIndex:
    def __init__(self, case):
        self.case = case
        self.lines = {
            p.relative_to(case.root).as_posix(): p.read_text(encoding="utf-8").splitlines()
            for p in sorted(case.root.rglob("*")) if p.is_file() and p.name != "LICENSE"
        }
        self.lines["paper"] = PAPERS[case.family][1].splitlines()
        self.lines["probe"] = [json.dumps(probe(case), ensure_ascii=True)]
        if case.doc:
            self.lines["case_readme.md"] = case.doc.splitlines()

    def links(self, path, start, end):
        if path in {"paper", "probe", "case_readme.md"}:
            return None
        repo, revision, prefix = FAMILIES[self.case.family]
        return f"https://github.com/{repo}/blob/{revision}/{prefix}{path}#L{start}-L{end}"

    def search(self, terms, *, include_local=True):
        chunks = {}
        files = sorted(self.lines, key=lambda p: (p not in ("case_readme.md", "paper", "probe"), len(p), p))
        for raw in terms:
            term = str(raw)[:90].strip().lower()
            if not term:
                continue
            results = 0
            for path in files:
                if not include_local and path in {"case_readme.md", "probe"}:
                    continue
                lines = self.lines[path]
                if path.lower() == term:
                    positions = [0]
                else:
                    positions = [i for i, line in enumerate(lines) if term in line.lower()]
                for pos in positions[:1]:
                    start, end = max(0, pos - 2), min(len(lines), pos + 5)
                    suffix = f"{start + 1}-{end}"
                    tag = f"{path}:{suffix}"
                    chunks[tag] = {
                        "path": path, "start": start + 1, "end": end,
                        "text": "\n".join(f"{i+1}: {lines[i]}" for i in range(start, end)),
                        "url": self.links(path, start + 1, end),
                    }
                    results += 1
                if results >= 2:
                    break
        return chunks

    def stage(self, step, wanted=()):
        terms = list(FAMILY_QUERIES[self.case.family][step - 1])
        if step in (2, 3):
            terms.insert(0, self.case.focus)
        if step == 2 and self.case.doc:
            terms.insert(0, "case_readme.md")
        if step in (7, 13):
            terms.append("probe")
        terms.extend(list(wanted)[:2])
        found = self.search(terms)
        return {tag: item for tag, item in found.items()
                if item["path"] != "probe" or step in (7, 13)}
