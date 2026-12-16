"""Explicit trusted Python plugin lifecycle; not a sandbox or marketplace."""
from dataclasses import dataclass
from typing import Callable
import re

@dataclass(frozen=True)
class Plugin:
    name: str
    api_version: int
    run: Callable
    start: Callable = lambda: None
    stop: Callable = lambda: None

class Registry:
    def __init__(self):
        self._active={}
    def register(self, plugin):
        if not isinstance(plugin,Plugin) or plugin.api_version!=1 or not re.fullmatch(r"[a-z][a-z0-9-]{0,62}",plugin.name) or not all(callable(x) for x in (plugin.run,plugin.start,plugin.stop)):
            raise ValueError("Invalid plugin contract")
        if plugin.name in self._active or len(self._active)>=32:
            raise ValueError("Duplicate plugin or capacity exceeded")
        plugin.start()
        self._active[plugin.name]=plugin
    def invoke(self,name,request):
        if not isinstance(request,dict):
            raise TypeError("Plugin request must be a mapping")
        return self._active[name].run(dict(request))
    def unregister(self,name):
        plugin=self._active.pop(name)
        plugin.stop()
    def names(self):
        return tuple(sorted(self._active))
