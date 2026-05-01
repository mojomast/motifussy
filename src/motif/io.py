from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from .models import BeatCard, Phrase


def load_phrase(path: str | Path) -> Phrase:
    path = Path(path)
    if path.suffix.lower() == ".json":
        return Phrase.from_dict(json.loads(path.read_text()))
    if path.suffix.lower() == ".csv":
        return _load_csv(path)
    raise ValueError(f"unsupported phrase file {path}; use .json or .csv")


def save_phrase(phrase: Phrase, path: str | Path) -> None:
    path = Path(path)
    if path.suffix.lower() == ".json":
        path.write_text(json.dumps(phrase.to_dict(), indent=2))
    elif path.suffix.lower() == ".csv":
        _save_csv(phrase, path)
    else:
        raise ValueError(f"unsupported output file {path}; use .json or .csv")


def sample_phrase(kind: str = "flat") -> Phrase:
    kind = kind.lower()
    if kind == "tender":
        return Phrase("Tender reach study", "tender intimate", beats=[
            BeatCard("1", "step back", "strong", "sudden", "direct", "bound", "middle", "near", "straight", "hand", recovery="none"),
            BeatCard("2", "punch across", "strong", "sudden", "direct", "bound", "middle", "near", "straight", "hand", recovery="none"),
            BeatCard("3", "turn sharply", "strong", "sudden", "direct", "bound", "middle", "mid", "straight", "hand", recovery="none"),
            BeatCard("4", "drop and point", "strong", "sudden", "direct", "bound", "middle", "near", "straight", "hand", recovery="none"),
            BeatCard("5", "hit shape", "strong", "sudden", "direct", "bound", "middle", "near", "straight", "hand", recovery="none"),
            BeatCard("6", "cut sideways", "strong", "sudden", "direct", "bound", "middle", "mid", "straight", "hand", recovery="none"),
            BeatCard("7", "freeze", "strong", "sudden", "direct", "bound", "middle", "near", "straight", "hand", recovery="none"),
            BeatCard("8", "step forward", "strong", "sudden", "direct", "bound", "middle", "near", "straight", "hand", recovery="none"),
        ])
    if kind == "balanced":
        return Phrase("Balanced eight", "open joyful", beats=[
            BeatCard("1", "reach outward", "light", "sustained", "indirect", "free", "middle", "far", "curved", "sternum", recovery="breath"),
            BeatCard("2", "glide left", "light", "sustained", "direct", "free", "middle", "mid", "straight", "foot", recovery="none"),
            BeatCard("3", "drop low", "strong", "sudden", "direct", "bound", "low", "near", "down", "pelvis", recovery="settle"),
            BeatCard("4", "float hands", "light", "sustained", "indirect", "free", "high", "far", "spiral", "hand", recovery="breath"),
            BeatCard("5", "slash turn", "strong", "sudden", "indirect", "free", "middle", "mid", "arc", "head", recovery="rebound"),
            BeatCard("6", "pause and look", "light", "sustained", "direct", "bound", "middle", "far", "still", "gaze", recovery="suspension"),
            BeatCard("7", "press down", "strong", "sustained", "direct", "bound", "low", "near", "vertical", "elbow", recovery="settle"),
            BeatCard("8", "open chest", "light", "sustained", "indirect", "free", "high", "far", "opening", "sternum", recovery="breath"),
        ])
    return Phrase("Flat living-room phrase", "open triumphant", beats=[
        BeatCard(str(i), move, "strong", "sudden", "direct", "bound", "middle", "near", "straight", "hand", recovery="none")
        for i, move in enumerate(["step", "point", "turn", "drop", "reach", "hit", "step", "kick", "turn", "pose"], start=1)
    ])


def _load_csv(path: Path) -> Phrase:
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("CSV phrase file has no beat rows")
    meta = rows[0]
    beats = [BeatCard(
        count=row.get("count", "?"),
        movement=row.get("movement", "move"),
        weight=row.get("weight", "light"),
        time=row.get("time", "sustained"),
        space=row.get("space", "indirect"),
        flow=row.get("flow", "free"),
        level=row.get("level", "middle"),
        reach=row.get("reach", "mid"),
        pathway=row.get("pathway", "straight"),
        initiation=row.get("initiation", "hand"),
        shape=row.get("shape", "directional"),
        recovery=row.get("recovery", "none"),
    ) for row in rows]
    return Phrase(
        title=meta.get("title") or path.stem,
        intended_feeling=meta.get("intended_feeling") or "open",
        context=meta.get("context") or "dance",
        tempo_band=meta.get("tempo_band") or "medium",
        space_constraints=meta.get("space_constraints") or "living room",
        beats=beats,
    )


def _save_csv(phrase: Phrase, path: Path) -> None:
    fields = ["title", "intended_feeling", "context", "tempo_band", "space_constraints", "count", "movement", "weight", "time", "space", "flow", "level", "reach", "pathway", "initiation", "shape", "recovery", "effort_action"]
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for beat in phrase.beats:
            row: dict[str, Any] = {
                "title": phrase.title,
                "intended_feeling": phrase.intended_feeling,
                "context": phrase.context,
                "tempo_band": phrase.tempo_band,
                "space_constraints": phrase.space_constraints,
            }
            row.update(beat.to_dict())
            writer.writerow(row)
