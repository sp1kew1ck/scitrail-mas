"""Hash all versioned inputs that can affect the experiment."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
patterns = ("scitrail/*.py", "bench/*.json", "bench/sources/**/*", "pyproject.toml", "uv.lock")
paths = {f for pattern in patterns for f in root.glob(pattern) if f.is_file()}
paths.discard(root / "bench/frozen.json")
frozen = {f.relative_to(root).as_posix(): hashlib.sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
          for f in sorted(paths)}
(root / "bench/frozen.json").write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
print(f"{len(frozen)} input files frozen.")
