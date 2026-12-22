"""Finds sources by name, so the pipeline never imports a specific one."""
import importlib
import pkgutil

from ingestion.source import BaseSource

_SOURCES: dict[str, type[BaseSource]] = {}


def register(cls):
    """Class decorator that makes a source available to the config file."""
    if not cls.name:
        raise ValueError(f"{cls.__name__} needs a name")
    if cls.name in _SOURCES:
        raise ValueError(f"source name already registered: {cls.name}")
    _SOURCES[cls.name] = cls
    return cls


def discover():
    """Import every module in ingestion/sources/ (names starting with _ are skipped)."""
    from ingestion import sources
    for module in pkgutil.iter_modules(sources.__path__):
        if not module.name.startswith("_"):
            importlib.import_module(f"ingestion.sources.{module.name}")


def available():
    return sorted(_SOURCES)


def create(name, options=None, businesses=None):
    if name not in _SOURCES:
        raise KeyError(f"unknown source {name!r}; available: {available() or 'none'}")
    return _SOURCES[name](options, businesses)
