from __future__ import annotations

import json
from .models import AnalysisReport, BeatCard, Phrase

_ACTION_ICON = {
    "punch": "●", "glide": "→", "dab": "•", "float": "~",
    "slash": "/", "press": "▰", "flick": "'", "wring": "∞",
}
_LEVEL_ROW = {"high": "H", "middle": "M", "low": "L"}


def render_text(report: AnalysisReport) -> str:
    p = report.phrase
    lines: list[str] = []
    lines.append(f"# Motif score: {p.title}")
    lines.append(f"Feeling: {p.intended_feeling} | Context: {p.context} | Tempo: {p.tempo_band} | Space: {p.space_constraints}")
    lines.append("")
    lines.append("Phrase lane")
    lines.append("count | action | level | reach | initiation | recovery | movement")
    lines.append("----- | ------ | ----- | ----- | ---------- | -------- | --------")
    for b in p.beats:
        icon = _ACTION_ICON.get(b.effort_action, "?")
        lines.append(f"{b.count:>5} | {icon} {b.effort_action:<6} | {_LEVEL_ROW.get(b.level,b.level):<5} | {b.reach:<5} | {b.initiation:<10} | {b.recovery:<8} | {b.movement}")
    lines.append("")
    lines.append("Variety report")
    lines.append(f"- Variety score: {report.variety_score}/100")
    lines.append(f"- Effort spread: {_fmt_counts(report.effort_spread)}")
    lines.append(f"- Level spread: {_fmt_counts(report.level_spread)}")
    lines.append(f"- Reach spread: {_fmt_counts(report.reach_spread)}")
    lines.append(f"- Initiation spread: {_fmt_counts(report.initiation_spread)}")
    lines.append(f"- Recovery density: {report.recovery_density:.0%}")
    lines.append("")
    if report.prompts:
        lines.append("Repair prompts")
        for idx, prompt in enumerate(report.prompts, start=1):
            counts = ", ".join(prompt.affected_counts) if prompt.affected_counts else "phrase setup"
            lines.append(f"{idx}. [{prompt.severity.upper()}] {prompt.pattern_id} on counts {counts}")
            lines.append(f"   Try: {prompt.suggestion}")
            lines.append(f"   Why: {prompt.rationale}")
    else:
        lines.append("Repair prompts")
        lines.append("- No urgent repair prompts. Keep one contrast and one recovery cue intentional during rehearsal.")
    return "\n".join(lines) + "\n"


def render_markdown(report: AnalysisReport) -> str:
    return render_text(report)


def render_json(report: AnalysisReport) -> str:
    return json.dumps(report.to_dict(), indent=2)


def render_csv(phrase: Phrase) -> str:
    import csv, io
    fields = ["count", "movement", "weight", "time", "space", "flow", "level", "reach", "pathway", "initiation", "shape", "recovery", "effort_action"]
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fields)
    writer.writeheader()
    for beat in phrase.beats:
        writer.writerow(beat.to_dict())
    return buf.getvalue()


def rehearsal_card(report: AnalysisReport) -> str:
    lines = [f"MOTIF REHEARSAL CARD — {report.phrase.title}", ""]
    for b in report.phrase.beats:
        cue = _cue_for_beat(b)
        lines.append(f"Count {b.count}: {b.movement} ({b.effort_action}) — {cue}")
    lines.append("")
    lines.append("Top repair focus:")
    if report.prompts:
        for prompt in report.prompts[:3]:
            lines.append(f"- {prompt.suggestion}")
    else:
        lines.append("- Preserve the current balance; rehearse with clear initiations and recoveries.")
    return "\n".join(lines) + "\n"


def _cue_for_beat(b: BeatCard) -> str:
    bits = []
    if b.reach == "far":
        bits.append("send it beyond your body bubble")
    elif b.reach == "near":
        bits.append("keep it close and readable")
    if b.recovery != "none":
        bits.append(f"finish with {b.recovery}")
    if b.level == "high":
        bits.append("let the eye travel upward")
    elif b.level == "low":
        bits.append("ground the weight")
    return "; ".join(bits) if bits else "make the initiation clear"


def _fmt_counts(counts: dict[str, int]) -> str:
    return ", ".join(f"{k}={v}" for k, v in counts.items()) or "none"
