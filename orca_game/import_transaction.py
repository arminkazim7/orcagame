"""Best-effort transactional commit across the separate progress/resume stores.

The stores are individually atomic, but desktop files and browser localStorage do
not share a cross-key transaction. Keep a rollback snapshot and never report a
failed import as successful after only one side has been committed.


Requirements: OG-PERSIST-004.
"""
from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Any


def _backup_store(store: Any, browser_key: str) -> None:
    """Keep the previous raw store document as a one-step recovery backup."""
    if getattr(store, "_browser", False):
        storage = store._local_storage()
        raw = storage.getItem(browser_key)
        if raw is not None:
            storage.setItem(browser_key + ":backup", raw)
        return
    store_path = getattr(store, "path", None)
    if store_path is None:
        return
    path = Path(store_path)
    if path.exists():
        backup = path.with_name(path.name + ".bak")
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb", dir=path.parent, prefix=f".{backup.name}.",
                suffix=".tmp", delete=False,
            ) as stream:
                temporary_path = Path(stream.name)
                stream.write(path.read_bytes())
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary_path, backup)
            temporary_path = None
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)


def backup_import_stores(save_store: Any, resume_store: Any, *, include_resume: bool = True) -> None:
    """Back up the profile and, when being changed, the resume document."""
    if type(include_resume) is not bool:
        raise ValueError("include_resume must be a boolean.")
    from .save_data import BROWSER_PROGRESS_KEY
    from .resume_data import BROWSER_RESUME_KEY

    _backup_store(save_store, BROWSER_PROGRESS_KEY)
    if include_resume:
        _backup_store(resume_store, BROWSER_RESUME_KEY)


def commit_import_stores(
    save_store: Any,
    resume_store: Any,
    progress: dict[str, Any],
    resume: dict[str, Any] | None,
    *,
    clear_resume: bool = False,
) -> None:
    """Commit an import, restoring both prior values if either write fails."""
    if (
        type(clear_resume) is not bool
        or not isinstance(progress, dict)
        or (resume is not None and not isinstance(resume, dict))
        or (clear_resume and resume is not None)
    ):
        raise ValueError("Import transaction requires validated profile/resume dictionaries and an unambiguous resume action.")
    previous_progress = save_store.load()
    if save_store.last_error:
        raise OSError("Cannot safely import because the existing profile could not be read: " + save_store.last_error)
    previous_resume = None
    if clear_resume or resume is not None:
        previous_resume = resume_store.load()
        if resume_store.last_error:
            raise OSError("Cannot safely import because the existing resume could not be read: " + resume_store.last_error)

    # Preserve the last known on-disk/browser documents before either store changes.
    backup_import_stores(save_store, resume_store, include_resume=clear_resume or resume is not None)

    try:
        # Write the sidecar first. SaveDataStore writes its profile atomically,
        # so a profile failure can be rolled back to the prior resume snapshot.
        if clear_resume:
            resume_store.clear()
            if resume_store.last_error:
                raise OSError(resume_store.last_error)
        elif resume is not None:
            resume_store.save_if_changed(resume)
            if resume_store.last_error:
                raise OSError(resume_store.last_error)
        save_store.save(progress)
    except Exception as error:
        rollback_errors: list[str] = []
        try:
            if clear_resume or resume is not None:
                if previous_resume is None:
                    resume_store.clear()
                    if resume_store.last_error:
                        raise OSError(resume_store.last_error)
                else:
                    resume_store.save_if_changed(previous_resume)
                    if resume_store.last_error:
                        # An atomic sidecar write may have failed before changing
                        # storage. Verify the prior value before calling rollback failed.
                        restored = resume_store.load()
                        if restored != previous_resume:
                            raise OSError(resume_store.last_error)
        except Exception as rollback_error:
            rollback_errors.append("resume rollback failed: " + str(rollback_error))
        try:
            save_store.save(previous_progress)
        except Exception as rollback_error:
            rollback_errors.append("profile rollback failed: " + str(rollback_error))
        if rollback_errors:
            raise OSError(
                "Import failed (" + str(error) + "); " + "; ".join(rollback_errors)
            ) from error
        raise
