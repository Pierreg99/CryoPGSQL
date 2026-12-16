"""Offline reviewed plugin index; no remote fetching or code execution."""
from dataclasses import asdict
from pathlib import Path
import json
import re
from .catalog import verify_manifest

class Marketplace:
    def __init__(self):
        self._entries={}
    def add(self, manifest, artifact, *, reviewed=False):
        if reviewed is not True:
            raise PermissionError("Explicit local review required")
        entry=verify_manifest(manifest,artifact)
        key=(entry.name,entry.version)
        if key in self._entries or len(self._entries)>=128:
            raise ValueError("Duplicate or catalog limit")
        self._entries[key]=entry
        return entry
    def search(self, text=""):
        if not isinstance(text,str) or len(text)>64:
            raise ValueError("Invalid search")
        return [asdict(v) for k,v in sorted(self._entries.items()) if text.casefold() in k[0].casefold()]
    def remove(self,name,version):
        del self._entries[(name,version)]
