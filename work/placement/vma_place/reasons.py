"""One vocabulary for why a sheet goes to a person.

The stages come in this order; a stopped sheet is filed under the first stage that stopped it, and keeps every
old signal string, unchanged, under `signals`."""

from __future__ import annotations

STAGES = ["catalogue size", "corner check", "frame checks", "cell checks"]
# the first word of a signal -> its stage. Some (S13 to S17) were written by the old runner only: its saved runs still use them.
STAGE_OF = {
    "S3": "corner check",
    "S6": "frame checks",
    "S8": "frame checks",
    "S9": "cell checks",
    "S16": "frame checks",
    "S10": "frame checks",
    "S11b": "frame checks",
    "S14": "frame checks",
    "S7": "cell checks",
    "S12": "frame checks",
    "S13": "cell checks",
    "S15": "cell checks",
    "S17": "cell checks",
    "S18": "cell checks",
    "S19": "cell checks",
    "S20": "frame checks",
    "S21": "corner check",
}


def to_person(signals: list[str]) -> dict:
    stages = {STAGE_OF[s.split()[0]] for s in signals}
    return {"stage": min(stages, key=STAGES.index), "signals": list(signals)}
