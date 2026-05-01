from __future__ import annotations

from collections import Counter
from .models import (
    AGITATED_FEELINGS,
    EXPANSIVE_FEELINGS,
    TENDER_FEELINGS,
    AnalysisReport,
    BeatCard,
    Phrase,
    Recovery,
    RepairPrompt,
)


def analyze_phrase(phrase: Phrase) -> AnalysisReport:
    if not phrase.beats:
        return AnalysisReport(phrase, {}, {}, {}, {}, 0.0, 0, [
            RepairPrompt("empty_phrase", "high", [], "Add 4–16 beat cards before revising.", "Motif needs a short phrase lane to observe effort, level, reach, and recovery patterns."),
        ])

    efforts = Counter(b.effort_action for b in phrase.beats)
    levels = Counter(b.level for b in phrase.beats)
    reaches = Counter(b.reach for b in phrase.beats)
    initiations = Counter(b.initiation for b in phrase.beats)
    recovery_count = sum(1 for b in phrase.beats if b.recovery != Recovery.NONE.value)
    prompts: list[RepairPrompt] = []

    prompts.extend(_effort_monotony(phrase.beats))
    prompts.extend(_factor_monotony(phrase.beats))
    prompts.extend(_level_flatness(phrase.beats))
    prompts.extend(_kinesphere_compression(phrase))
    prompts.extend(_initiation_overuse(phrase.beats))
    prompts.extend(_recovery_debt(phrase.beats))
    prompts.extend(_emotional_mismatch(phrase))
    prompts.extend(_missing_stillness(phrase.beats))

    variety_score = _variety_score(phrase.beats, prompts)
    return AnalysisReport(
        phrase=phrase,
        effort_spread=dict(sorted(efforts.items())),
        level_spread=dict(sorted(levels.items())),
        reach_spread=dict(sorted(reaches.items())),
        initiation_spread=dict(sorted(initiations.items())),
        recovery_density=round(recovery_count / len(phrase.beats), 3),
        variety_score=variety_score,
        prompts=prompts,
    )


def _effort_monotony(beats: list[BeatCard]) -> list[RepairPrompt]:
    counts = Counter(b.effort_action for b in beats)
    action, n = counts.most_common(1)[0]
    if len(beats) >= 4 and n / len(beats) > 0.60:
        affected = [b.count for b in beats if b.effort_action == action]
        return [RepairPrompt(
            "effort_monotony",
            "high" if n / len(beats) > 0.75 else "medium",
            affected,
            f"Break the {action} run: change one middle count to its opposite quality, such as glide/float for breath or punch/slash for accent.",
            "More than 60% of the phrase shares the same effort action, so the viewer reads one texture instead of a shaped phrase.",
        )]
    return []


def _factor_monotony(beats: list[BeatCard]) -> list[RepairPrompt]:
    prompts: list[RepairPrompt] = []
    for attr, opposite in [
        ("time", {"sudden": "sustained", "sustained": "sudden"}),
        ("space", {"direct": "indirect", "indirect": "direct"}),
        ("flow", {"bound": "free", "free": "bound"}),
        ("weight", {"strong": "light", "light": "strong"}),
    ]:
        counts = Counter(getattr(b, attr) for b in beats)
        value, n = counts.most_common(1)[0]
        if len(beats) >= 6 and n / len(beats) > 0.75:
            prompts.append(RepairPrompt(
                f"{attr}_monotony",
                "medium",
                [b.count for b in beats if getattr(b, attr) == value],
                f"Let one or two counts become {opposite[value]} instead of {value} so the phrase has a readable contrast.",
                f"The {attr} factor is {value} on most counts; Laban effort becomes clearer when at least one factor changes intentionally.",
            ))
    return prompts


def _level_flatness(beats: list[BeatCard]) -> list[RepairPrompt]:
    levels = {b.level for b in beats}
    if len(beats) > 8 and len(levels) == 1:
        level = next(iter(levels))
        return [RepairPrompt(
            "level_flatness",
            "medium",
            [b.count for b in beats],
            f"Keep the first count {level}, then move one count low and one count high to make the phrase breathe vertically.",
            "A phrase longer than eight counts that stays on one level reads visually flat even when the steps change.",
        )]
    return []


def _kinesphere_compression(phrase: Phrase) -> list[RepairPrompt]:
    feeling_words = set(phrase.intended_feeling.replace(",", " ").split())
    wants_expansion = bool(feeling_words & EXPANSIVE_FEELINGS)
    if wants_expansion and all(b.reach != "far" for b in phrase.beats):
        return [RepairPrompt(
            "kinesphere_compression",
            "high",
            [b.count for b in phrase.beats],
            "Move one key gesture into far reach: send the hand, sternum, or gaze beyond the body bubble before returning.",
            "The intended feeling is expansive/open, but every beat stays near or mid reach, so the body never fulfills the stated scale.",
        )]
    return []


def _initiation_overuse(beats: list[BeatCard]) -> list[RepairPrompt]:
    counts = Counter(b.initiation for b in beats)
    part, n = counts.most_common(1)[0]
    if len(beats) >= 6 and n / len(beats) > 0.70:
        return [RepairPrompt(
            "initiation_overuse",
            "medium",
            [b.count for b in beats if b.initiation == part],
            f"Let a different body part initiate one count: try sternum, pelvis, head, elbow, knee, or foot instead of {part}.",
            "Repeating the same initiation point makes different movements feel like the same sentence with different words.",
        )]
    return []


def _recovery_debt(beats: list[BeatCard]) -> list[RepairPrompt]:
    debt: list[str] = []
    for idx, beat in enumerate(beats[:-1]):
        if not beat.has_accent:
            continue
        window = beats[idx + 1: idx + 3]
        if all(b.recovery == Recovery.NONE.value for b in window):
            debt.append(beat.count)
    if debt:
        return [RepairPrompt(
            "recovery_debt",
            "high",
            debt,
            "After each accent, add a settle, rebound, suspension, or breath within two counts so the audience can read the event.",
            "Accented actions without recovery create rush; recovery is the punctuation that makes force legible.",
        )]
    return []


def _emotional_mismatch(phrase: Phrase) -> list[RepairPrompt]:
    words = set(phrase.intended_feeling.replace(",", " ").split())
    sudden_direct_bound = sum(1 for b in phrase.beats if b.time == "sudden" and b.space == "direct" and b.flow == "bound")
    strong_direct = sum(1 for b in phrase.beats if b.weight == "strong" and b.space == "direct")
    light_sustained = sum(1 for b in phrase.beats if b.weight == "light" and b.time == "sustained")
    total = len(phrase.beats)
    if words & TENDER_FEELINGS and strong_direct / total > 0.50:
        return [RepairPrompt(
            "emotional_mismatch_tender",
            "high",
            [b.count for b in phrase.beats if b.weight == "strong" and b.space == "direct"],
            "For a tender phrase, soften one strong/direct count into light/sustained or indirect movement while preserving one deliberate accent.",
            "Tender or intimate intention usually needs some lightness, sustain, indirectness, or free flow; too much strong/direct action can contradict it.",
        )]
    if words & AGITATED_FEELINGS and light_sustained / total > 0.70:
        return [RepairPrompt(
            "emotional_mismatch_agitated",
            "medium",
            [b.count for b in phrase.beats if b.weight == "light" and b.time == "sustained"],
            "Add one sharper sudden count or bound interruption so the agitation has a visible trigger.",
            "A mostly light/sustained phrase may feel calm even when the stated intention is urgent or fierce.",
        )]
    if words & EXPANSIVE_FEELINGS and sudden_direct_bound / total > 0.60:
        return [RepairPrompt(
            "emotional_mismatch_expansive",
            "medium",
            [b.count for b in phrase.beats if b.time == "sudden" and b.space == "direct" and b.flow == "bound"],
            "Release one bound/direct strike into free or indirect reach so the phrase opens instead of clenching.",
            "Expansive intentions need at least one readable opening; repeated bound direct actions can feel clenched.",
        )]
    return []


def _missing_stillness(beats: list[BeatCard]) -> list[RepairPrompt]:
    text = " ".join(b.movement.lower() for b in beats)
    has_stillness = any(word in text for word in ("freeze", "pause", "still", "hold", "suspend"))
    if len(beats) >= 8 and not has_stillness:
        middle = beats[len(beats)//2].count
        return [RepairPrompt(
            "missing_stillness",
            "low",
            [middle],
            "Insert a one-count freeze, pause, or suspended breath near the center before the next action.",
            "Stillness lets viewers notice contrast; nonstop motion can blur the phrase even when the steps vary.",
        )]
    return []


def _variety_score(beats: list[BeatCard], prompts: list[RepairPrompt]) -> int:
    if not beats:
        return 0
    dimensions = [
        len({b.effort_action for b in beats}) / 8,
        len({b.level for b in beats}) / 3,
        len({b.reach for b in beats}) / 3,
        min(1.0, len({b.initiation for b in beats}) / 5),
        min(1.0, sum(1 for b in beats if b.recovery != "none") / max(1, len(beats) / 3)),
    ]
    base = sum(dimensions) / len(dimensions) * 100
    penalty = sum({"low": 3, "medium": 7, "high": 12}.get(p.severity, 5) for p in prompts)
    return max(0, min(100, round(base - penalty)))
