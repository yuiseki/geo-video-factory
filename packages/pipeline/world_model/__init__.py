"""world_model is the old name of plateau_inf (PLATEAU Infinite), kept so that older scripts keep working.

`import world_model.x`, `from world_model import x` and `python -m world_model.x` all reach plateau_inf.x (the same
module object, not a copy). The Blender scripts and shell scripts that were run by their path have stubs here that
run the new files. Write new code against plateau_inf.
"""
import importlib
import importlib.abc
import importlib.util
import sys

_OLD = __name__
_TARGETS = ("plateau_inf", "localize", "scene", "video")


def _resolve(fullname: str) -> str | None:
    suffix = fullname[len(_OLD):]
    for pkg in _TARGETS:
        candidate = pkg + suffix
        if importlib.util.find_spec(candidate) is not None:
            return candidate
    return None


class _AliasLoader(importlib.abc.Loader):
    def __init__(self, new):
        self.new = new

    def create_module(self, spec):
        return importlib.import_module(self.new)

    def exec_module(self, module):
        pass

    def get_code(self, fullname):          # python -m world_model.x runs the target module's code
        return importlib.util.find_spec(self.new).loader.get_code(self.new)

    def is_package(self, fullname):
        return importlib.util.find_spec(self.new).submodule_search_locations is not None


class _AliasFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if not fullname.startswith(_OLD + "."):
            return None
        new = _resolve(fullname)
        if new is None:
            return None
        return importlib.util.spec_from_loader(fullname, _AliasLoader(new))


if not any(isinstance(f, _AliasFinder) for f in sys.meta_path):
    sys.meta_path.insert(0, _AliasFinder())
