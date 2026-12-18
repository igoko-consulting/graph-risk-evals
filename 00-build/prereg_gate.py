import hashlib
import subprocess
from pathlib import Path

TAG = "prereg-v1"
PREREG_PATH = "01-the-bet/pre-registration.md"
PHASE_5_TAG = "prereg-phase5-v1"
PHASE_5_PATH = "01-the-bet/pre-registration-phase-5.md"


class PreregistrationMismatch(RuntimeError):
    pass


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True)


def check(root: Path, tag: str = TAG, path: str = PREREG_PATH) -> dict:
    if _git(root, "cat-file", "-t", tag).stdout.strip() != b"tag":
        raise PreregistrationMismatch(f"{tag} is missing or is not an annotated tag")
    tagged = _git(root, "show", f"{tag}:{path}")
    if tagged.returncode != 0:
        raise PreregistrationMismatch(f"{path} is not in the commit tagged {tag}")
    current_path = root / path
    if not current_path.is_file():
        raise PreregistrationMismatch(f"{path} is missing from the working tree")
    tagged_sha = hashlib.sha256(tagged.stdout).hexdigest()
    current_sha = hashlib.sha256(current_path.read_bytes()).hexdigest()
    if tagged_sha != current_sha:
        raise PreregistrationMismatch(
            f"{path} sha256 {current_sha} does not match {tag} sha256 {tagged_sha}"
        )
    commit = _git(root, "rev-parse", f"{tag}^{{commit}}").stdout.decode().strip()
    return {"tag": tag, "tag_commit": commit, "prereg_sha256": current_sha}


def check_phase_5(root: Path) -> dict:
    return check(root, PHASE_5_TAG, PHASE_5_PATH)


if __name__ == "__main__":
    from paths import ROOT

    print(check(ROOT))
    print(check_phase_5(ROOT))
