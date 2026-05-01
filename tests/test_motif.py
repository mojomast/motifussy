import json
import subprocess
import sys
from pathlib import Path

import pytest

from motif import BeatCard, Phrase, analyze_phrase, sample_phrase, save_phrase, load_phrase
from motif.render import rehearsal_card, render_json, render_text
from motif.cli import main


def test_effort_action_mapping_allows_punch():
    beat = BeatCard("1", "hit forward", "strong", "sudden", "direct", "bound")
    assert beat.effort_action == "punch"


def test_effort_action_mapping_allows_float():
    beat = BeatCard("1", "soft spiral", "light", "sustained", "indirect", "free")
    assert beat.effort_action == "float"


def test_invalid_choice_raises_value_error():
    with pytest.raises(ValueError):
        BeatCard("1", "move", weight="heavy")


def test_empty_phrase_reports_setup_prompt():
    report = analyze_phrase(Phrase("Empty", "open"))
    assert report.variety_score == 0
    assert report.prompts[0].pattern_id == "empty_phrase"


def test_flat_sample_triggers_effort_monotony():
    report = analyze_phrase(sample_phrase("flat"))
    ids = {p.pattern_id for p in report.prompts}
    assert "effort_monotony" in ids
    assert "kinesphere_compression" in ids


def test_tender_sample_triggers_emotional_mismatch():
    report = analyze_phrase(sample_phrase("tender"))
    ids = {p.pattern_id for p in report.prompts}
    assert "emotional_mismatch_tender" in ids


def test_balanced_sample_has_high_variety():
    report = analyze_phrase(sample_phrase("balanced"))
    assert report.variety_score >= 60
    assert report.recovery_density > 0.5


def test_level_flatness_for_long_single_level_phrase():
    phrase = sample_phrase("flat")
    report = analyze_phrase(phrase)
    assert any(p.pattern_id == "level_flatness" for p in report.prompts)


def test_recovery_debt_after_accents():
    phrase = sample_phrase("flat")
    report = analyze_phrase(phrase)
    debt = next(p for p in report.prompts if p.pattern_id == "recovery_debt")
    assert "1" in debt.affected_counts


def test_initation_overuse_detected():
    report = analyze_phrase(sample_phrase("flat"))
    assert any(p.pattern_id == "initiation_overuse" for p in report.prompts)


def test_render_text_contains_phrase_lane_and_prompts():
    text = render_text(analyze_phrase(sample_phrase("flat")))
    assert "Phrase lane" in text
    assert "Repair prompts" in text
    assert "punch" in text


def test_render_json_is_valid():
    data = json.loads(render_json(analyze_phrase(sample_phrase("balanced"))))
    assert data["phrase"]["title"] == "Balanced eight"
    assert isinstance(data["prompts"], list)


def test_rehearsal_card_has_top_repair_focus():
    card = rehearsal_card(analyze_phrase(sample_phrase("flat")))
    assert "MOTIF REHEARSAL CARD" in card
    assert "Top repair focus" in card


def test_save_and_load_json_roundtrip(tmp_path):
    path = tmp_path / "phrase.json"
    phrase = sample_phrase("balanced")
    save_phrase(phrase, path)
    loaded = load_phrase(path)
    assert loaded.title == phrase.title
    assert len(loaded.beats) == len(phrase.beats)


def test_save_and_load_csv_roundtrip(tmp_path):
    path = tmp_path / "phrase.csv"
    save_phrase(sample_phrase("balanced"), path)
    loaded = load_phrase(path)
    assert loaded.beats[0].effort_action == "float"
    assert loaded.title == "Balanced eight"


def test_cli_default_demo(capsys):
    assert main([]) == 0
    captured = capsys.readouterr()
    assert "Motif score" in captured.out


def test_cli_explain_actions(capsys):
    assert main(["explain", "actions"]) == 0
    captured = capsys.readouterr()
    assert "punch" in captured.out and "wring" in captured.out


def test_cli_sample_json(capsys):
    assert main(["sample", "--kind", "balanced"]) == 0
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert data["title"] == "Balanced eight"


def test_cli_analyze_json_file(tmp_path, capsys):
    path = tmp_path / "flat.json"
    save_phrase(sample_phrase("flat"), path)
    assert main(["analyze", str(path), "--format", "json"]) == 0
    captured = capsys.readouterr()
    assert json.loads(captured.out)["variety_score"] < 60


def test_cli_card_file(tmp_path, capsys):
    path = tmp_path / "balanced.json"
    save_phrase(sample_phrase("balanced"), path)
    assert main(["card", str(path)]) == 0
    captured = capsys.readouterr()
    assert "Count 1" in captured.out


def test_cli_bad_file_returns_error(capsys):
    assert main(["analyze", "missing.json"]) == 2
    captured = capsys.readouterr()
    assert "motif: error" in captured.err


def test_module_execution_smoke():
    result = subprocess.run([sys.executable, "-m", "motif", "explain", "fields"], capture_output=True, text=True)
    assert result.returncode == 0
    assert "weight" in result.stdout
