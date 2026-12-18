import json
import subprocess
from pathlib import Path

import pytest

import prereg_gate
import results_io
from paths import ROOT
from prereg_gate import PHASE_5_PATH, PHASE_5_TAG, PREREG_PATH, TAG, PreregistrationMismatch


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "test@example.invalid")
    git(tmp_path, "config", "user.name", "test")
    prereg = tmp_path / PREREG_PATH
    prereg.parent.mkdir(parents=True)
    prereg.write_text("# Pre-registration\n\nH1. A hypothesis.\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "Commit pre-registration")
    git(tmp_path, "tag", "-a", TAG, "-m", "tag")
    return tmp_path


def test_real_repository_passes():
    assert prereg_gate.check(ROOT)["tag"] == TAG


def test_untouched_file_passes(repo):
    assert len(prereg_gate.check(repo)["prereg_sha256"]) == 64


def test_edited_file_fails(repo):
    (repo / PREREG_PATH).write_text("# Pre-registration\n\nH1. A different hypothesis.\n")
    with pytest.raises(PreregistrationMismatch, match="does not match"):
        prereg_gate.check(repo)


def test_whitespace_change_fails(repo):
    path = repo / PREREG_PATH
    path.write_text(path.read_text() + " ")
    with pytest.raises(PreregistrationMismatch):
        prereg_gate.check(repo)


def test_missing_tag_fails(repo):
    git(repo, "tag", "-d", TAG)
    with pytest.raises(PreregistrationMismatch, match="missing"):
        prereg_gate.check(repo)


def test_lightweight_tag_fails(repo):
    git(repo, "tag", "-d", TAG)
    git(repo, "tag", TAG)
    with pytest.raises(PreregistrationMismatch, match="annotated"):
        prereg_gate.check(repo)


def test_deleted_file_fails(repo):
    (repo / PREREG_PATH).unlink()
    with pytest.raises(PreregistrationMismatch, match="missing"):
        prereg_gate.check(repo)


def test_nothing_is_written_on_mismatch(repo, tmp_path, monkeypatch):
    monkeypatch.setattr(results_io, "dataset_provenance", lambda: {"dataset": "x", "source": "x", "files_sha256": {}})
    out = tmp_path / "results"
    (repo / PREREG_PATH).write_text("edited after the tag\n")
    with pytest.raises(PreregistrationMismatch):
        results_io.write_result("anything", {"value": 1}, root=repo, results_dir=out)
    assert not out.exists()


def test_write_succeeds_when_gate_passes(repo, tmp_path, monkeypatch):
    monkeypatch.setattr(results_io, "dataset_provenance", lambda: {"dataset": "x", "source": "x", "files_sha256": {}})
    out = tmp_path / "results"
    path = results_io.write_result("anything", {"value": 1}, root=repo, results_dir=out)
    doc = json.loads(path.read_text())
    assert doc["provenance"]["preregistration"]["tag"] == TAG
    assert doc["data"] == {"value": 1}


def test_feature_derived_results_are_refused_without_a_leakage_gate(repo, tmp_path, monkeypatch):
    monkeypatch.setattr(results_io, "dataset_provenance", lambda: {"dataset": "x", "source": "x", "files_sha256": {}})
    out = tmp_path / "results"
    with pytest.raises(results_io.ResultRefused, match="has not run"):
        results_io.write_result("arm-a", {"value": 1}, uses_model_features=True, root=repo, results_dir=out)
    assert not out.exists()


def test_feature_derived_results_are_refused_when_the_gate_failed(repo, tmp_path, monkeypatch):
    monkeypatch.setattr(results_io, "dataset_provenance", lambda: {"dataset": "x", "source": "x", "files_sha256": {}})
    out = tmp_path / "results"
    results_io.write_result("leakage-tests", {"gate_passed": False, "dropped_features": []}, root=repo, results_dir=out)
    with pytest.raises(results_io.ResultRefused, match="did not pass"):
        results_io.write_result("arm-a", {"value": 1}, uses_model_features=True, root=repo, results_dir=out)
    assert not (out / "arm-a.json").exists()


def test_feature_derived_results_are_refused_after_a_new_commit(repo, tmp_path, monkeypatch):
    monkeypatch.setattr(results_io, "dataset_provenance", lambda: {"dataset": "x", "source": "x", "files_sha256": {}})
    out = tmp_path / "results"
    results_io.write_result("leakage-tests", {"gate_passed": True, "dropped_features": []}, root=repo, results_dir=out)
    (repo / "code.py").write_text("changed = True\n")
    git(repo, "add", "code.py")
    git(repo, "commit", "-q", "-m", "Change code after the gate ran")
    with pytest.raises(results_io.ResultRefused, match="different commit"):
        results_io.write_result("arm-a", {"value": 1}, uses_model_features=True, root=repo, results_dir=out)


def test_feature_derived_results_are_written_when_the_gate_passed(repo, tmp_path, monkeypatch):
    monkeypatch.setattr(results_io, "dataset_provenance", lambda: {"dataset": "x", "source": "x", "files_sha256": {}})
    out = tmp_path / "results"
    results_io.write_result("leakage-tests", {"gate_passed": True, "dropped_features": []}, root=repo, results_dir=out)
    path = results_io.write_result("arm-a", {"value": 1}, uses_model_features=True, root=repo, results_dir=out)
    assert json.loads(path.read_text())["provenance"]["leakage_gate"]["dropped_features"] == []


def no_data(monkeypatch):
    monkeypatch.setattr(results_io, "dataset_provenance", lambda: {"dataset": "x", "source": "x", "files_sha256": {}})


@pytest.fixture
def repo5(repo: Path) -> Path:
    """The Phase 5a pre-registration committed on its own after prereg-v1, with its own annotated tag."""
    path = repo / PHASE_5_PATH
    path.write_text("# Pre-registration, Phase 5a\n\nA firing rule.\n")
    git(repo, "add", PHASE_5_PATH)
    git(repo, "commit", "-q", "-m", "Commit the Phase 5a pre-registration")
    git(repo, "tag", "-a", PHASE_5_TAG, "-m", "tag")
    return repo


def test_real_repository_passes_the_phase_5_check():
    assert prereg_gate.check_phase_5(ROOT)["tag"] == PHASE_5_TAG


def test_a_phase_5_result_records_both_preregistrations(repo5, tmp_path, monkeypatch):
    no_data(monkeypatch)
    path = results_io.write_result("drift", {"value": 1}, phase_5=True, root=repo5, results_dir=tmp_path / "results")
    provenance = json.loads(path.read_text())["provenance"]
    assert provenance["preregistration"]["tag"] == TAG
    assert provenance["preregistration_phase_5"]["tag"] == PHASE_5_TAG


@pytest.mark.parametrize("edited", [PREREG_PATH, PHASE_5_PATH])
def test_a_phase_5_result_is_refused_when_either_preregistration_changed(repo5, tmp_path, monkeypatch, edited):
    no_data(monkeypatch)
    out = tmp_path / "results"
    (repo5 / edited).write_text("edited after the tag\n")
    with pytest.raises(PreregistrationMismatch, match="does not match"):
        results_io.write_result("drift", {"value": 1}, phase_5=True, root=repo5, results_dir=out)
    assert not out.exists()


def test_a_phase_5_result_is_refused_without_the_phase_5_tag(repo5, tmp_path, monkeypatch):
    no_data(monkeypatch)
    out = tmp_path / "results"
    git(repo5, "tag", "-d", PHASE_5_TAG)
    with pytest.raises(PreregistrationMismatch, match="missing"):
        results_io.write_result("drift", {"value": 1}, phase_5=True, root=repo5, results_dir=out)
    assert not out.exists()


def test_earlier_results_do_not_depend_on_the_phase_5_preregistration(repo5, tmp_path, monkeypatch):
    no_data(monkeypatch)
    (repo5 / PHASE_5_PATH).write_text("edited after the tag\n")
    path = results_io.write_result("anything", {"value": 1}, root=repo5, results_dir=tmp_path / "results")
    assert "preregistration_phase_5" not in json.loads(path.read_text())["provenance"]
