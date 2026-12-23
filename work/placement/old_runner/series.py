"""Series profiles: one JSON per series in profiles/. Rule: ../gates/profiles.md."""
from __future__ import annotations
import importlib, json, os
from pathlib import Path

PROFILES = Path(__file__).resolve().parent / "profiles"

def names():
    return sorted(p.stem for p in PROFILES.glob("*.json"))

def load(series: str) -> dict:
    p = PROFILES / f"{series}.json"
    if not p.exists(): raise SystemExit(f"no profile {series}; have: {', '.join(names())}")
    prof = json.loads(p.read_text())
    side = PROFILES / "pipeline" / f"{series}.json"          # inputs, stages, runner, route (kept apart: see UNIFY.md "Done")
    prof = {**prof, **json.loads(side.read_text())} if side.exists() else prof
    # start mode: "saved" = today's inputs (operator corners, hand lists, typed values); "bare" = the fresh-run start
    # (docs/research/fresh-run.md, consolidation-2026-12-17.md K6). The environment wins over the profile; stage scripts read VMA_START.
    prof["start"] = os.environ["VMA_START"] = os.environ.get("VMA_START") or prof.get("start") or "saved"
    cf = os.environ.get("VMA_CORNER_FINDER") or prof.get("corner_finder") or "v2"      # "unified" = the one corner network (default off)
    if cf != "v2": prof["corner_finder"] = os.environ["VMA_CORNER_FINDER"] = cf          # key added only when on: a default run's profile.json is unchanged
    return prof

def run(series: str, root: Path):
    prof = load(series)
    mod, fn = prof["runner"].split(":")
    Path(root).mkdir(parents=True, exist_ok=True)
    (Path(root) / "profile.json").write_text(json.dumps(prof, indent=1, ensure_ascii=False))
    return getattr(importlib.import_module(mod), fn)(Path(root), prof)
