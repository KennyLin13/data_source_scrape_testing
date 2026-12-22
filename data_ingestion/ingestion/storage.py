"""Where raw reviews and run progress are kept. Replaceable: the pipeline only
uses the public methods of a store."""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path


class JsonlStore:
    """Writes data/raw/<source>/<target>/<run>.jsonl and remembers collected IDs."""

    def __init__(self, root="data/raw"):
        self.root = Path(root)
        self.run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")

    def _folder(self, source, target):
        # The hash keeps targets apart when their cleaned-up names are identical.
        slug = re.sub(r"[^A-Za-z0-9-]+", "_", target)[:60]
        digest = hashlib.sha256(target.encode()).hexdigest()[:8]
        folder = self.root / source / f"{slug}-{digest}"
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def known_ids(self, source, target) -> set[str]:
        path = self._folder(source, target) / "seen_ids.txt"
        return set(path.read_text(encoding="utf-8").splitlines()) if path.exists() else set()

    def history_complete(self, source, target, view) -> bool:
        """True if the last run left no gap between new and older reviews."""
        path = self._folder(source, target) / f"state-{view}.json"
        return path.exists() and json.loads(path.read_text())["history_complete"]

    def set_history_complete(self, source, target, view, value: bool):
        path = self._folder(source, target) / f"state-{view}.json"
        path.write_text(json.dumps({"history_complete": value}))

    def save(self, source, target, records):
        """Reviews are written before their IDs, so a crash can cause a
        duplicate (removable later) but never a lost review."""
        folder = self._folder(source, target)
        fetched_at = datetime.now(timezone.utc).isoformat()
        with open(folder / f"{self.run_id}.jsonl", "a", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps({"source": source, "target": target, "record_id": r.record_id,
                                    "fetched_at": fetched_at, "payload": r.payload},
                                   ensure_ascii=False) + "\n")
        with open(folder / "seen_ids.txt", "a", encoding="utf-8") as f:
            f.writelines(f"{r.record_id}\n" for r in records)

    def save_results(self, results):
        """One line per business and job, so later steps know what each run did."""
        with open(self.root / "runs.jsonl", "a", encoding="utf-8") as f:
            for r in results:
                f.write(json.dumps({"run_id": self.run_id, **vars(r)}) + "\n")
