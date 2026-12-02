import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    return subprocess.run([sys.executable, "-m", "artifact_claim_gate", *args],
                          cwd=ROOT, capture_output=True, text=True)


def write_config(path, **values):
    path.write_text(json.dumps(values), encoding="utf-8")


def test_clean_artifact_passes(tmp_path):
    config = tmp_path / "config.json"
    artifact = tmp_path / "artifact.md"
    write_config(config, banned_names=["Internal Placeholder"])
    artifact.write_text("A generic public note.\n", encoding="utf-8")
    result = run("--config", str(config), str(artifact))
    assert result.returncode == 0, result.stderr
    assert result.stdout == ""


def test_match_is_case_insensitive_and_reports_line(tmp_path):
    config = tmp_path / "config.json"
    artifact = tmp_path / "artifact.md"
    write_config(config, banned_names=["Internal Placeholder"])
    artifact.write_text("okay\ninternal placeholder appears here\n", encoding="utf-8")
    result = run("--config", str(config), str(artifact))
    assert result.returncode == 1
    assert f"{artifact}:2: banned name matched: Internal Placeholder" in result.stdout


def test_case_sensitive_config(tmp_path):
    config = tmp_path / "config.json"
    artifact = tmp_path / "artifact.txt"
    write_config(config, banned_names=["Exact Name"], case_sensitive=True)
    artifact.write_text("exact name is allowed here\n", encoding="utf-8")
    result = run("--config", str(config), str(artifact))
    assert result.returncode == 0


def test_bad_config_and_missing_file_are_bad_input(tmp_path):
    config = tmp_path / "config.json"
    config.write_text("{}", encoding="utf-8")
    result = run("--config", str(config), str(tmp_path / "missing.txt"))
    assert result.returncode == 2
    assert "bad input" in result.stderr


def test_duplicate_names_are_rejected(tmp_path):
    config = tmp_path / "config.json"
    artifact = tmp_path / "artifact.txt"
    write_config(config, banned_names=["Name", "Name"])
    artifact.write_text("text", encoding="utf-8")
    result = run("--config", str(config), str(artifact))
    assert result.returncode == 2
    assert "duplicates" in result.stderr


def test_whole_word_mode_avoids_substring_false_positive(tmp_path):
    config = tmp_path / "config.json"
    artifact = tmp_path / "artifact.txt"
    write_config(config, banned_names=["Acme"], match_mode="whole_word")
    artifact.write_text("Acme Labs is allowed; Acme is not.\n", encoding="utf-8")
    result = run("--config", str(config), str(artifact))
    assert result.returncode == 1
    assert result.stdout.count("banned name matched: Acme") == 1


def test_invalid_match_mode_is_rejected(tmp_path):
    config = tmp_path / "config.json"
    artifact = tmp_path / "artifact.txt"
    write_config(config, banned_names=["Name"], match_mode="fuzzy")
    artifact.write_text("Name", encoding="utf-8")
    result = run("--config", str(config), str(artifact))
    assert result.returncode == 2
    assert "match_mode" in result.stderr
