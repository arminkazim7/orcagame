#!/usr/bin/env python3
"""Route campaign navigation to the graphical atlas instead of the text 'worlds' menu.

Usage:  python patch_atlas.py [path/to/ports/pygame]     (default: current dir)

Changes in orca_game/presentation.py:
  * Victory screen (keyboard ENTER/ESC and mouse/touch click): campaign levels
    return to the atlas. Echo/bonus runs still go to the text 'worlds' menu,
    because the atlas has no entry for the Echo realms.
  * Stage selector ESC: campaign -> atlas, Echo -> 'worlds'.
A backup is written to presentation.py.bak. Safe to run twice.
"""
import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
target = root / "orca_game" / "presentation.py"
if not target.exists():
    sys.exit(f"Not found: {target}  (run from ports/pygame or pass its path)")

src = target.read_text(encoding="utf-8")
nl = "\r\n" if "\r\n" in src else "\n"
src = src.replace("\r\n", "\n")

# (description, old, new, expected_count)
EDITS = [
    (
        "stage selector ESC",
        '''                elif key == pygame.K_ESCAPE:
                    self.mode = "worlds"
            elif self.mode == "tides":''',
        '''                elif key == pygame.K_ESCAPE:
                    self.mode = "worlds" if self.echo_mode else "atlas"
            elif self.mode == "tides":''',
        1,
    ),
    (
        "victory ENTER fallthrough (keyboard)",
        '''                        self.mode = "stages"
                    else:
                        self.mode = "worlds"
                elif key == pygame.K_m:
                    self.mode = "title"
                elif key == pygame.K_ESCAPE:
                    self.mode = "worlds"''',
        '''                        self.mode = "stages"
                    else:
                        self.mode = "worlds" if game is not None and game.is_bonus else "atlas"
                elif key == pygame.K_m:
                    self.mode = "title"
                elif key == pygame.K_ESCAPE:
                    self.mode = "worlds" if game is not None and game.is_bonus else "atlas"''',
        1,
    ),
    (
        "victory click/touch",
        '''                    self.mode = "stages"
                else:
                    self.mode = "worlds"
        elif self.mode == "pause":''',
        '''                    self.mode = "stages"
                else:
                    self.mode = "worlds" if game is not None and game.is_bonus else "atlas"
        elif self.mode == "pause":''',
        1,
    ),
]

changed = 0
for name, old, new, count in EDITS:
    if new in src:
        print(f"[skip] {name}: already patched")
        continue
    if src.count(old) != count:
        sys.exit(f"[fail] {name}: expected {count} match(es), found {src.count(old)}. "
                 "The file differs from the version this patch targets; nothing was written.")
    src = src.replace(old, new)
    changed += 1
    print(f"[ok]   {name}")

if changed:
    backup = target.with_suffix(".py.bak")
    backup.write_bytes(target.read_bytes())
    target.write_text(src.replace("\n", nl), encoding="utf-8", newline="")
    print(f"Patched {target} (backup: {backup.name})")
else:
    print("Nothing to do.")
