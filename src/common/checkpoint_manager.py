"""Project checkpoint manager: incremental snapshots with rollback support.

Pure Python implementation (zero external dependencies) that provides
git-independent local backups with change tracking and instant rollback.
"""

import hashlib
import json
import os
import shutil
import getpass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_EXCLUDE_PATTERNS = [
    ".git",
    ".checkpoints",
    "__pycache__",
    ".pytest_cache",
    ".coverage",
    "htmlcov",
    ".tox",
    ".venv",
    "venv",
    "env",
    ".env",
    ".env.local",
    ".env.*.local",
    "node_modules",
    "dist",
    "build",
    ".eggs",
    "*.egg-info",
    ".vscode",
    ".idea",
    ".cursor",
    ".docker",
    ".DS_Store",
    "Thumbs.db",
    "logs",
    ".ipynb_checkpoints",
]

DEFAULT_EXCLUDE_EXTENSIONS = [
    ".pyc", ".pyo", ".pyd",
    ".bin", ".pt", ".pth", ".onnx", ".safetensors", ".gguf",
    ".pem", ".key",
    ".log",
    ".swp", ".swo",
]


def _load_yaml_simple(path: Path) -> dict:
    """Minimal YAML loader for checkpoint config (avoids PyYAML dependency).
    Handles flat key-value pairs and simple lists."""
    config: dict[str, Any] = {}
    current_key = None
    current_list: list[str] | None = None

    if not path.exists():
        return config

    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if current_list is not None and stripped.startswith("- "):
            current_list.append(stripped[2:].strip().strip('"').strip("'"))
            continue
        elif current_list is not None:
            config[current_key] = current_list
            current_list = None
            current_key = None

        if ":" in stripped:
            key, _, value = stripped.partition(":")
            key = key.strip()
            value = value.strip()
            if not value:
                current_key = key
                current_list = []
            elif value.lower() in ("true", "false"):
                config[key] = value.lower() == "true"
            elif value.isdigit():
                config[key] = int(value)
            else:
                config[key] = value.strip('"').strip("'")

    if current_list is not None and current_key is not None:
        config[current_key] = current_list

    return config


class CheckpointManager:
    """Manage incremental project checkpoints with rollback capability."""

    def __init__(self, project_root: str | Path) -> None:
        self.project_root = Path(project_root).resolve()
        self.checkpoints_dir = self.project_root / ".checkpoints"
        self.log_file = self.checkpoints_dir / "checkpoint.log.json"
        self._config: dict | None = None

    @property
    def config(self) -> dict:
        if self._config is None:
            config_path = self.project_root / "config" / "checkpoint.yaml"
            self._config = _load_yaml_simple(config_path)
        return self._config

    @property
    def full_snapshot_interval(self) -> int:
        return int(self.config.get("full_snapshot_interval", 5))

    @property
    def max_checkpoints(self) -> int:
        return int(self.config.get("max_checkpoints", 50))

    @property
    def compression(self) -> bool:
        return bool(self.config.get("compression", False))

    def _get_exclude_patterns(self) -> list[str]:
        extra = self.config.get("exclude_patterns", [])
        if isinstance(extra, str):
            extra = [extra]
        return DEFAULT_EXCLUDE_PATTERNS + extra

    def _should_exclude(self, rel_path: str) -> bool:
        parts = Path(rel_path).parts
        patterns = self._get_exclude_patterns()

        for part in parts:
            for pattern in patterns:
                pattern_clean = pattern.rstrip("/")
                if part == pattern_clean:
                    return True

        _, ext = os.path.splitext(rel_path)
        if ext in DEFAULT_EXCLUDE_EXTENSIONS:
            return True

        return False

    def _scan_project(self) -> dict[str, dict]:
        """Scan all project files and return {rel_path: {hash, size, mtime}}."""
        manifest: dict[str, dict] = {}

        for file_path in self.project_root.rglob("*"):
            if not file_path.is_file():
                continue

            try:
                rel = file_path.relative_to(self.project_root).as_posix()
            except ValueError:
                continue

            if self._should_exclude(rel):
                continue

            try:
                stat = file_path.stat()
                file_hash = self._hash_file(file_path)
                manifest[rel] = {
                    "hash": file_hash,
                    "size": stat.st_size,
                    "mtime": stat.st_mtime,
                }
            except (OSError, PermissionError):
                continue

        return manifest

    @staticmethod
    def _hash_file(path: Path, algorithm: str = "sha256") -> str:
        h = hashlib.new(algorithm)
        with open(path, "rb") as f:
            while chunk := f.read(8192):
                h.update(chunk)
        return h.hexdigest()

    def _load_log(self) -> list[dict]:
        if self.log_file.exists():
            return json.loads(self.log_file.read_text(encoding="utf-8"))
        return []

    def _save_log(self, log: list[dict]) -> None:
        self.checkpoints_dir.mkdir(parents=True, exist_ok=True)
        self.log_file.write_text(
            json.dumps(log, indent=2, default=str), encoding="utf-8"
        )

    def _next_id(self, log: list[dict]) -> str:
        if not log:
            return "CP-001"
        last_num = max(int(entry["id"].split("-")[1]) for entry in log)
        return f"CP-{last_num + 1:03d}"

    def _is_full_snapshot(self, checkpoint_num: int) -> bool:
        return checkpoint_num == 1 or checkpoint_num % self.full_snapshot_interval == 0

    def _get_previous_manifest(self, log: list[dict]) -> dict[str, dict] | None:
        if not log:
            return None
        last = log[-1]
        manifest_path = self.checkpoints_dir / last["id"] / "manifest.json"
        if manifest_path.exists():
            return json.loads(manifest_path.read_text(encoding="utf-8"))
        return None

    def _compute_changeset(
        self, current: dict[str, dict], previous: dict[str, dict] | None
    ) -> dict[str, list[str]]:
        if previous is None:
            return {"added": sorted(current.keys()), "modified": [], "deleted": []}

        added = sorted(set(current) - set(previous))
        deleted = sorted(set(previous) - set(current))
        modified = sorted(
            p for p in set(current) & set(previous)
            if current[p]["hash"] != previous[p]["hash"]
        )
        return {"added": added, "modified": modified, "deleted": deleted}

    def create(self, message: str = "") -> dict:
        """Create a new checkpoint. Returns the checkpoint log entry."""
        self.checkpoints_dir.mkdir(parents=True, exist_ok=True)

        log = self._load_log()
        cp_id = self._next_id(log)
        cp_num = int(cp_id.split("-")[1])
        is_full = self._is_full_snapshot(cp_num)

        current_manifest = self._scan_project()
        prev_manifest = self._get_previous_manifest(log)
        changeset = self._compute_changeset(current_manifest, prev_manifest)

        has_changes = changeset["added"] or changeset["modified"] or changeset["deleted"]
        if not has_changes and prev_manifest is not None:
            return {"id": None, "message": "No changes detected. Checkpoint skipped."}

        cp_dir = self.checkpoints_dir / cp_id
        files_dir = cp_dir / "files"
        files_dir.mkdir(parents=True, exist_ok=True)

        if is_full:
            files_to_copy = sorted(current_manifest.keys())
        else:
            files_to_copy = changeset["added"] + changeset["modified"]

        total_size = 0
        for rel_path in files_to_copy:
            src = self.project_root / rel_path
            dst = files_dir / rel_path
            dst.parent.mkdir(parents=True, exist_ok=True)
            try:
                shutil.copy2(str(src), str(dst))
                total_size += src.stat().st_size
            except (OSError, PermissionError):
                continue

        (cp_dir / "manifest.json").write_text(
            json.dumps(current_manifest, indent=2), encoding="utf-8"
        )

        (cp_dir / "changeset.json").write_text(
            json.dumps(changeset, indent=2), encoding="utf-8"
        )

        if not message:
            parts = []
            if changeset["added"]:
                parts.append(f"{len(changeset['added'])} added")
            if changeset["modified"]:
                parts.append(f"{len(changeset['modified'])} modified")
            if changeset["deleted"]:
                parts.append(f"{len(changeset['deleted'])} deleted")
            message = f"Checkpoint: {', '.join(parts)}" if parts else "Checkpoint"

        try:
            author = getpass.getuser()
        except Exception:
            author = "unknown"

        entry = {
            "id": cp_id,
            "type": "full" if is_full else "incremental",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "message": message,
            "files_total": len(current_manifest),
            "files_added": len(changeset["added"]),
            "files_modified": len(changeset["modified"]),
            "files_deleted": len(changeset["deleted"]),
            "size_bytes": total_size,
            "parent": log[-1]["id"] if log else None,
            "author": author,
        }

        log.append(entry)
        self._save_log(log)

        if len(log) > self.max_checkpoints:
            self._auto_prune(log)

        return entry

    def list_checkpoints(self, verbose: bool = False) -> list[dict]:
        """List all checkpoints. If verbose, include changeset details."""
        log = self._load_log()
        if not verbose:
            return log

        for entry in log:
            changeset_path = self.checkpoints_dir / entry["id"] / "changeset.json"
            if changeset_path.exists():
                entry["changeset"] = json.loads(
                    changeset_path.read_text(encoding="utf-8")
                )
        return log

    def diff(self, checkpoint_id: str) -> dict:
        """Show what changed in a specific checkpoint."""
        changeset_path = self.checkpoints_dir / checkpoint_id / "changeset.json"
        if not changeset_path.exists():
            raise FileNotFoundError(f"Checkpoint {checkpoint_id} not found")
        changeset = json.loads(changeset_path.read_text(encoding="utf-8"))

        log = self._load_log()
        entry = next((e for e in log if e["id"] == checkpoint_id), None)
        return {"checkpoint": entry, "changeset": changeset}

    def _find_restore_chain(self, target_id: str) -> list[str]:
        """Find the chain of checkpoints needed to reconstruct a target state.
        Walks backwards from target to the nearest FULL checkpoint."""
        log = self._load_log()
        entries = {e["id"]: e for e in log}

        if target_id not in entries:
            raise ValueError(f"Checkpoint {target_id} not found")

        chain = []
        current = target_id
        while current:
            entry = entries.get(current)
            if not entry:
                break
            chain.append(current)
            if entry["type"] == "full":
                break
            current = entry.get("parent")

        chain.reverse()
        return chain

    def rollback(self, target_id: str, skip_safety: bool = False) -> dict:
        """Rollback the project to a checkpoint state.

        Creates a safety checkpoint of the current state before restoring,
        unless skip_safety is True.
        """
        log = self._load_log()
        if not any(e["id"] == target_id for e in log):
            raise ValueError(f"Checkpoint {target_id} not found")

        if not skip_safety:
            safety = self.create(f"Safety checkpoint before rollback to {target_id}")
            if safety.get("id"):
                print(f"  Safety checkpoint created: {safety['id']}")

        target_manifest_path = self.checkpoints_dir / target_id / "manifest.json"
        if not target_manifest_path.exists():
            raise FileNotFoundError(f"Manifest for {target_id} not found")

        target_manifest = json.loads(
            target_manifest_path.read_text(encoding="utf-8")
        )

        chain = self._find_restore_chain(target_id)

        file_sources: dict[str, Path] = {}
        for cp_id in chain:
            files_dir = self.checkpoints_dir / cp_id / "files"
            if files_dir.exists():
                for file_path in files_dir.rglob("*"):
                    if file_path.is_file():
                        try:
                            rel = file_path.relative_to(files_dir).as_posix()
                            if rel in target_manifest:
                                file_sources[rel] = file_path
                        except ValueError:
                            continue

        restored = 0
        for rel_path, source in file_sources.items():
            dst = self.project_root / rel_path
            dst.parent.mkdir(parents=True, exist_ok=True)
            try:
                shutil.copy2(str(source), str(dst))
                restored += 1
            except (OSError, PermissionError):
                continue

        current_files = self._scan_project()
        removed = 0
        for rel_path in current_files:
            if rel_path not in target_manifest:
                try:
                    (self.project_root / rel_path).unlink()
                    removed += 1
                except (OSError, PermissionError):
                    continue

        self._cleanup_empty_dirs()

        return {
            "target": target_id,
            "files_restored": restored,
            "files_removed": removed,
            "chain": chain,
        }

    def _cleanup_empty_dirs(self) -> None:
        """Remove empty directories left after rollback (excluding protected dirs)."""
        protected = {".git", ".checkpoints", "data", "notebooks"}
        for dirpath, dirnames, filenames in os.walk(str(self.project_root), topdown=False):
            rel = Path(dirpath).relative_to(self.project_root)
            if any(part in protected for part in rel.parts):
                continue
            if rel == Path("."):
                continue
            try:
                if not filenames and not dirnames:
                    Path(dirpath).rmdir()
            except OSError:
                pass

    def prune(self, keep: int = 10) -> dict:
        """Remove old checkpoints, keeping the most recent N."""
        log = self._load_log()
        if len(log) <= keep:
            return {"pruned": 0, "remaining": len(log)}

        to_remove = log[:-keep]
        to_keep = log[-keep:]

        pruned = 0
        for entry in to_remove:
            cp_dir = self.checkpoints_dir / entry["id"]
            if cp_dir.exists():
                shutil.rmtree(str(cp_dir), ignore_errors=True)
                pruned += 1

        if to_keep and to_keep[0]["type"] != "full":
            self._consolidate_to_full(to_keep[0]["id"])
            to_keep[0]["type"] = "full"

        self._save_log(to_keep)
        return {"pruned": pruned, "remaining": len(to_keep)}

    def _consolidate_to_full(self, checkpoint_id: str) -> None:
        """Convert an incremental checkpoint into a full snapshot."""
        manifest_path = self.checkpoints_dir / checkpoint_id / "manifest.json"
        if not manifest_path.exists():
            return

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        files_dir = self.checkpoints_dir / checkpoint_id / "files"
        files_dir.mkdir(parents=True, exist_ok=True)

        for rel_path in manifest:
            dst = files_dir / rel_path
            if dst.exists():
                continue
            src = self.project_root / rel_path
            if src.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                try:
                    shutil.copy2(str(src), str(dst))
                except (OSError, PermissionError):
                    continue

    def _auto_prune(self, log: list[dict]) -> None:
        """Auto-prune when max_checkpoints is exceeded."""
        self.prune(keep=self.max_checkpoints)

    def get_status(self) -> dict:
        """Get current checkpoint status: latest checkpoint and pending changes."""
        log = self._load_log()
        if not log:
            return {"latest": None, "total_checkpoints": 0, "pending_changes": None}

        current_manifest = self._scan_project()
        prev_manifest = self._get_previous_manifest(log)
        changeset = self._compute_changeset(current_manifest, prev_manifest)

        pending = (
            len(changeset["added"]) + len(changeset["modified"]) + len(changeset["deleted"])
        )

        return {
            "latest": log[-1],
            "total_checkpoints": len(log),
            "pending_changes": pending,
            "changes": changeset if pending > 0 else None,
        }
