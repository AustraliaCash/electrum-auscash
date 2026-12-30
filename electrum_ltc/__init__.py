"""Compatibility import bridge for older Electrum-LTC module paths.

The implementation now lives in :mod:`auscash`. This bridge maps legacy
`electrum_ltc.*` imports to the exact same module objects under `auscash.*`
so older plugins and inherited modules do not create duplicate wallet state.
"""
import importlib
import importlib.abc
import importlib.util
import sys


class _LegacyNamespaceLoader(importlib.abc.Loader):
    def __init__(self, target_name):
        self.target_name = target_name

    def create_module(self, spec):
        return importlib.import_module(self.target_name)

    def exec_module(self, module):
        # create_module returns the already-imported AUS module object.
        return None


class _LegacyNamespaceFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        prefix = "electrum_ltc."
        if not fullname.startswith(prefix):
            return None
        target_name = "auscash." + fullname[len(prefix):]
        try:
            importlib.import_module(target_name)
        except ModuleNotFoundError as e:
            # Only treat a missing target module as an absent legacy alias.
            # Re-raise missing dependencies inside an existing target module;
            # otherwise the bridge hides the real packaging failure.
            if e.name != target_name:
                raise
            return None
        return importlib.util.spec_from_loader(
            fullname, _LegacyNamespaceLoader(target_name)
        )


import auscash as _auscash
sys.meta_path.insert(0, _LegacyNamespaceFinder())
sys.modules[__name__] = _auscash
