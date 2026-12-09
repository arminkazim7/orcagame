"""Compatibility facade for the canonical orca_bonus package."""
import sys as _sys

from . import orca_bonus as _orca_bonus
from .orca_bonus import *
from .orca_bonus import __all__

# Preserve legacy submodule imports without keeping duplicate implementations.
for _module_name in ("bosses", "data"):
    _canonical_name = f"{_orca_bonus.__name__}.{_module_name}"
    _sys.modules.setdefault(f"{__name__}.{_module_name}", _sys.modules[_canonical_name])

del _module_name, _canonical_name, _sys
