#!/usr/bin/env python3
"""Hot-fix for the Pygame level editor on main (defects D-01..D-04 in LEVEL_EDITOR_AGENT_BRIEF.md).

Usage:  python patch_editor_hotfix.py [path/to/ports/pygame]     (default: current dir)

D-01  editor/app.py  object_bounds(): generic list branch lost its body (SyntaxError, editor cannot import)
D-02  editor/app.py  __init__ never sets ui_scale / settings_path (crash on first draw)
D-03  editor/app.py  hit_test() indexes optional keys (KeyError on shipped examples)
D-04  custom_level.py validate_level() unpacks platform dicts as tuples (ValueError on nearly every level)

Backups are written as <file>.bak. Safe to run twice; refuses to write if a file does not match.
"""
import sys
from pathlib import Path

def _find_root() -> Path:
    """Locate ports/pygame from an argument, the cwd, the repo root, or this script's folder."""
    start = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    for candidate in (start, start / "ports" / "pygame", Path(__file__).resolve().parent,
                      Path(__file__).resolve().parent / "ports" / "pygame"):
        if (candidate / "orca_game").is_dir():
            return candidate
    sys.exit("Could not find an 'orca_game' folder. Run this from the repo's ports/pygame folder, "
             "or pass its path:  python patch_editor_hotfix.py C:\\path\\to\\orcagame\\ports\\pygame")


root = _find_root()
if not (root / "orca_game" / "editor" / "app.py").exists():
    sys.exit(f"Found {root / 'orca_game'} but it has no editor package (editor/app.py).\n"
             "Your checkout is older than the level editor. Run 'git pull' (and make sure you are on the main branch), then try again.")
print(f"Using {root.resolve()}")

EDITS = {
    "orca_game/editor/app.py": [
        ("D-01 object_bounds body",
         '        elif key in self.doc and isinstance(self.doc[key], list):\n        elif key in ("start", "exit")',
         '        elif key in self.doc and isinstance(self.doc[key], list): item = self.doc[key][index]\n        elif key in ("start", "exit")'),
        ("D-02 ui_scale / settings_path init",
         '        self.small = pygame.font.Font(None, 17)\n        self.doc = ',
         '        self.small = pygame.font.Font(None, 17)\n'
         '        self.settings_path = self._recovery_directory() / ".editor-settings.json"\n'
         '        self.ui_scale = self._load_ui_scale()\n'
         '        if self.ui_scale != 1.0:\n'
         '            self.font = pygame.font.Font(None, round(22 * self.ui_scale))\n'
         '            self.small = pygame.font.Font(None, round(17 * self.ui_scale))\n'
         '        self.doc = '),
        ("D-03 hit_test optional keys",
         '            for i in range(len(self.doc[key]) - 1, -1, -1):\n                obj = self.doc[key][i]',
         '            items = self.doc.get(key, [])\n            for i in range(len(items) - 1, -1, -1):\n                obj = items[i]'),
    ],
    "orca_game/custom_level.py": [
        ("D-04 collect all platform rects",
         '        solid_platforms = []\n',
         '        solid_platforms = []\n        all_platform_rects = []\n'),
        ("D-04 record every platform",
         '            if not p.get("one_way", False):\n                solid_platforms.append((px, py, pw, ph))',
         '            all_platform_rects.append((px, py, pw, ph))\n            if not p.get("one_way", False):\n                solid_platforms.append((px, py, pw, ph))'),
        ("D-04 exit proximity check",
         'for px, py, pw, ph in platforms):\n            issues.append(ValidationIssue("error", "no platform is within 300 px horizontally of the exit"',
         'for px, _py, pw, _ph in all_platform_rects):\n            issues.append(ValidationIssue("error", "no platform is within 300 px horizontally of the exit"'),
    ],
}

pending = {}
for rel, edits in EDITS.items():
    path = root / rel
    if not path.exists():
        sys.exit(f"Not found: {path}  (run from ports/pygame or pass its path)")
    raw = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    src = raw.replace("\r\n", "\n")
    changed = False
    for name, old, new in edits:
        if new in src:
            print(f"[skip] {name}: already applied")
        elif src.count(old) == 1:
            src = src.replace(old, new)
            changed = True
            print(f"[ok]   {name}")
        else:
            sys.exit(f"[fail] {name}: expected 1 match, found {src.count(old)}. "
                     "File differs from the version this patch targets; nothing was written.")
    if changed:
        pending[path] = (raw, src.replace("\n", nl))

for path, (original, patched) in pending.items():
    path.with_name(path.name + ".bak").write_bytes(original.encode("utf-8"))
    path.write_bytes(patched.encode("utf-8"))
    print(f"Patched {path} (backup: {path.name}.bak)")
if not pending:
    print("Nothing to do.")
