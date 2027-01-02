"""Autosave, recovery and document lifecycle helpers for the standalone editor.

Requirements: OG-EDITOR-REQ-012, OG-EDITOR-REQ-013, OG-EDITOR-REQ-014.
"""
from __future__ import annotations

from .shared import *  # noqa: F401,F403


class EditorRecoveryMixin:
    def _recovery_directory(self) -> Path:
        return Path(__file__).resolve().parents[2] / "custom_levels"

    def _recovery_path_for(self, document_path: Path | None) -> Path:
        if document_path is None:
            label = "untitled"
            token = self.recovery_session_id
        else:
            label = "".join(char.lower() if char.isalnum() else "-" for char in document_path.stem)
            label = "-".join(part for part in label.split("-") if part)[:32] or "level"
            identity = str(document_path.resolve()).encode("utf-8")
            token = hashlib.sha256(identity).hexdigest()[:12]
        return self._recovery_directory() / f".{label}-{token}.autosave.json"

    def _find_recovery_files(self) -> list[Path]:
        directory = self._recovery_directory()
        try:
            return sorted(
                directory.glob("*.autosave.json"),
                key=lambda item: (-item.stat().st_mtime, item.name),
            )
        except OSError:
            return []

    def _write_recovery_copy(self) -> None:
        recovery = copy.deepcopy(self.doc)
        recovery["__editor_recovery__"] = {
            "source": str(self.path.resolve()) if self.path is not None else "",
            "saved_at": int(time.time()),
            "present_optional_keys": sorted(
                key for key in ("puzzle_devices", "movable_objects", "movable_fields",
                                "ecosystem_fields", "current_zones", "echo_surfaces",
                                "gravity_fields", "moving_platforms", "kelp_fields",
                                "predator_prey", "hazards", "decorations", "enemies", "collectibles")
                if key in recovery
            ),
            "optional_mechanics_snapshot": {
                key: copy.deepcopy(recovery[key])
                for key in ("gravity_fields", "moving_platforms", "kelp_fields")
                if key in recovery
            },
        }
        save_level(self.recovery_path, recovery)

    def cleanup_recovery_files(self, max_age_days: int = 30) -> list[Path]:
        cutoff = time.time() - max_age_days*86400
        removed: list[Path] = []
        for candidate in self._find_recovery_files():
            try:
                if candidate.stat().st_mtime < cutoff:
                    candidate.unlink(missing_ok=True)
                    removed.append(candidate)
            except OSError:
                continue
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = max(0,min(self.recovery_index,len(self.recovery_candidates)-1))
        self.message = f"Cleaned {len(removed)} recovery copy/copies older than {max_age_days} days"
        return removed

    def recover_selected(self) -> bool:
        candidates = self._find_recovery_files()
        if not candidates:
            self.message = "No autosave recovery files were found."
            return False
        self.recovery_index = max(0, min(self.recovery_index, len(candidates) - 1))
        candidate = candidates[self.recovery_index]
        try:
            # Recovery must restore the exact saved document. load_level()
            # normalizes optional keys and can silently alter an otherwise
            # untouched source document; parse the validated JSON without
            # applying editor defaults here.
            recovered = loads_level(candidate.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, LevelFileError) as exc:
            self.message = f"Could not recover {candidate.name}: {exc}"
            return False
        metadata = recovered.pop("__editor_recovery__", {})
        if isinstance(metadata, dict):
            snapshot = metadata.get("optional_mechanics_snapshot")
            if isinstance(snapshot, dict):
                for key, value in snapshot.items():
                    if key in {"gravity_fields", "moving_platforms", "kelp_fields"}:
                        recovered[key] = value
            present = metadata.get("present_optional_keys")
            if isinstance(present, list):
                for key in ("puzzle_devices", "movable_objects", "movable_fields",
                            "ecosystem_fields", "current_zones", "echo_surfaces",
                            "gravity_fields", "moving_platforms", "kelp_fields",
                            "predator_prey", "hazards", "decorations", "enemies",
                            "collectibles"):
                    if key not in present:
                        recovered.pop(key, None)
        source = metadata.get("source", "") if isinstance(metadata, dict) else ""
        source_path: Path | None = None
        if isinstance(source, str) and source:
            try:
                candidate_source = Path(source)
                # The recovery filename is derived from the resolved source path.
                # Bind metadata back to that identity before enabling Save to
                # overwrite the source; recovery JSON is user-editable data.
                if (
                    candidate_source.name.endswith(".orcalevel.json")
                    and candidate_source.exists()
                    and self._recovery_path_for(candidate_source).resolve() == candidate.resolve()
                ):
                    source_path = candidate_source
            except (OSError, RuntimeError, ValueError):
                # Malformed paths or symlink loops must not make recovery crash.
                source_path = None
        self.path = source_path
        self.doc = recovered
        self.recovery_path = candidate
        self.recovery_candidates = candidates
        self.dirty = True
        self.message = f"Recovered {candidate.name}; save to replace its source file or use Save As"
        return True

    def _reset_recovery_for_document(self, document_path: Path | None) -> None:
        self.recovery_session_id = uuid.uuid4().hex[:12]
        self.recovery_path = self._recovery_path_for(document_path)
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = 0
