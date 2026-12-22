"""Loads and validates config/ingestion.toml."""
import tomllib
from dataclasses import dataclass, field, fields
from pathlib import Path


@dataclass
class Settings:
    """Collection behaviour. Set in [defaults]; any job can override a value."""
    min_interval_seconds: float = 1.0   # pause between requests to one host
    timeout_seconds: float = 20.0
    max_retries: int = 3
    backoff_seconds: float = 2.0        # doubles after each failed attempt
    max_wait_seconds: float = 120.0     # give up if a server asks for longer
    max_pages: int = 5                  # per target and run; 0 = no limit
    respect_robots: bool = True
    user_agent: str = "review-ingestion/0.1"


@dataclass
class Job:
    source: str
    targets: list[str]                  # which businesses; all of them if not given
    enabled: bool = False
    options: dict = field(default_factory=dict)
    businesses: dict = field(default_factory=dict)
    settings: Settings = field(default_factory=Settings)


def _reject_unknown(given, allowed, where):
    unknown = set(given) - set(allowed)
    if unknown:
        raise ValueError(f"unknown setting(s) in {where}: {sorted(unknown)}")


def load_config(path) -> list[Job]:
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    setting_names = {f.name for f in fields(Settings)}
    _reject_unknown(data, {"defaults", "jobs", "businesses"}, "config")
    defaults = data.get("defaults", {})
    _reject_unknown(defaults, setting_names, "[defaults]")

    jobs = []
    for number, entry in enumerate(data.get("jobs", []), 1):
        where = f"job {number}"
        _reject_unknown(entry, {"source", "targets", "enabled", "options"} | setting_names, where)
        source = entry.get("source")
        businesses = data.get("businesses", {}).get(source, {})
        targets = entry.get("targets", list(businesses))
        if not source or not targets:
            raise ValueError(f"{where} needs a source with at least one business")
        _reject_unknown(targets, businesses, f"{where} targets (not in [businesses.{source}])")
        overrides = {k: v for k, v in entry.items() if k in setting_names}
        jobs.append(Job(source, targets, entry.get("enabled", False), entry.get("options", {}), businesses,
                        Settings(**{**defaults, **overrides})))
    return jobs
