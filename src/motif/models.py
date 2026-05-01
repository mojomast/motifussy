from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Weight(str, Enum):
    STRONG = "strong"
    LIGHT = "light"


class Time(str, Enum):
    SUDDEN = "sudden"
    SUSTAINED = "sustained"


class Space(str, Enum):
    DIRECT = "direct"
    INDIRECT = "indirect"


class Flow(str, Enum):
    BOUND = "bound"
    FREE = "free"


class Level(str, Enum):
    LOW = "low"
    MIDDLE = "middle"
    HIGH = "high"


class Reach(str, Enum):
    NEAR = "near"
    MID = "mid"
    FAR = "far"


class Recovery(str, Enum):
    NONE = "none"
    SETTLE = "settle"
    REBOUND = "rebound"
    SUSPENSION = "suspension"
    BREATH = "breath"


EFFORT_ACTIONS: dict[tuple[str, str, str], str] = {
    ("strong", "sudden", "direct"): "punch",
    ("light", "sustained", "direct"): "glide",
    ("light", "sudden", "direct"): "dab",
    ("light", "sustained", "indirect"): "float",
    ("strong", "sudden", "indirect"): "slash",
    ("strong", "sustained", "direct"): "press",
    ("light", "sudden", "indirect"): "flick",
    ("strong", "sustained", "indirect"): "wring",
}

EXPANSIVE_FEELINGS = {"expansive", "triumphant", "wild", "open", "joyful", "celebratory", "bold"}
TENDER_FEELINGS = {"tender", "gentle", "soft", "intimate", "quiet", "grief", "mournful"}
AGITATED_FEELINGS = {"frantic", "angry", "panic", "urgent", "fierce", "sharp"}


@dataclass(slots=True)
class BeatCard:
    count: str
    movement: str
    weight: str = "light"
    time: str = "sustained"
    space: str = "indirect"
    flow: str = "free"
    level: str = "middle"
    reach: str = "mid"
    pathway: str = "straight"
    initiation: str = "hand"
    shape: str = "directional"
    recovery: str = "none"

    def __post_init__(self) -> None:
        self.weight = _norm_choice(self.weight, Weight, "weight")
        self.time = _norm_choice(self.time, Time, "time")
        self.space = _norm_choice(self.space, Space, "space")
        self.flow = _norm_choice(self.flow, Flow, "flow")
        self.level = _norm_choice(self.level, Level, "level")
        self.reach = _norm_choice(self.reach, Reach, "reach")
        self.recovery = _norm_choice(self.recovery, Recovery, "recovery")
        self.movement = self.movement.strip()
        if not self.movement:
            raise ValueError("movement text cannot be empty")
        self.count = str(self.count).strip() or "?"
        self.initiation = (self.initiation or "hand").strip().lower()
        self.pathway = (self.pathway or "straight").strip().lower()
        self.shape = (self.shape or "directional").strip().lower()

    @property
    def effort_action(self) -> str:
        return EFFORT_ACTIONS[(self.weight, self.time, self.space)]

    @property
    def effort_signature(self) -> tuple[str, str, str, str]:
        return (self.weight, self.time, self.space, self.flow)

    @property
    def has_accent(self) -> bool:
        words = f"{self.movement} {self.effort_action}".lower()
        return any(w in words for w in ("drop", "turn", "hit", "jump", "kick", "punch", "slash", "accent", "freeze")) or self.time == "sudden"

    def to_dict(self) -> dict[str, Any]:
        return {
            "count": self.count,
            "movement": self.movement,
            "weight": self.weight,
            "time": self.time,
            "space": self.space,
            "flow": self.flow,
            "level": self.level,
            "reach": self.reach,
            "pathway": self.pathway,
            "initiation": self.initiation,
            "shape": self.shape,
            "recovery": self.recovery,
            "effort_action": self.effort_action,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BeatCard":
        clean = dict(data)
        clean.pop("effort_action", None)
        return cls(**clean)


@dataclass(slots=True)
class Phrase:
    title: str
    intended_feeling: str
    context: str = "dance"
    tempo_band: str = "medium"
    space_constraints: str = "living room"
    beats: list[BeatCard] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.title = self.title.strip() or "Untitled phrase"
        self.intended_feeling = self.intended_feeling.strip().lower() or "open"
        self.context = self.context.strip().lower() or "dance"
        if len(self.beats) > 32:
            raise ValueError("Motif supports at most 32 beat cards")

    def add(self, beat: BeatCard) -> None:
        if len(self.beats) >= 32:
            raise ValueError("cannot add more than 32 beat cards")
        self.beats.append(beat)

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "intended_feeling": self.intended_feeling,
            "context": self.context,
            "tempo_band": self.tempo_band,
            "space_constraints": self.space_constraints,
            "beats": [b.to_dict() for b in self.beats],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Phrase":
        beats = [BeatCard.from_dict(b) for b in data.get("beats", [])]
        return cls(
            title=data.get("title", "Untitled phrase"),
            intended_feeling=data.get("intended_feeling", "open"),
            context=data.get("context", "dance"),
            tempo_band=data.get("tempo_band", "medium"),
            space_constraints=data.get("space_constraints", "living room"),
            beats=beats,
        )


@dataclass(frozen=True, slots=True)
class RepairPrompt:
    pattern_id: str
    severity: str
    affected_counts: list[str]
    suggestion: str
    rationale: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "pattern_id": self.pattern_id,
            "severity": self.severity,
            "affected_counts": self.affected_counts,
            "suggestion": self.suggestion,
            "rationale": self.rationale,
        }


@dataclass(slots=True)
class AnalysisReport:
    phrase: Phrase
    effort_spread: dict[str, int]
    level_spread: dict[str, int]
    reach_spread: dict[str, int]
    initiation_spread: dict[str, int]
    recovery_density: float
    variety_score: int
    prompts: list[RepairPrompt]

    def to_dict(self) -> dict[str, Any]:
        return {
            "phrase": self.phrase.to_dict(),
            "effort_spread": self.effort_spread,
            "level_spread": self.level_spread,
            "reach_spread": self.reach_spread,
            "initiation_spread": self.initiation_spread,
            "recovery_density": self.recovery_density,
            "variety_score": self.variety_score,
            "prompts": [p.to_dict() for p in self.prompts],
        }


def _norm_choice(value: str, enum_type: type[Enum], field_name: str) -> str:
    text = str(value or "").strip().lower().replace(" ", "_")
    allowed = {e.value for e in enum_type}
    if text not in allowed:
        raise ValueError(f"invalid {field_name} {value!r}; expected one of {sorted(allowed)}")
    return text
