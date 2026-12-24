"""The copy under ``vendor/`` is a dependency, not a fork.

It must match its recorded provenance.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from scripts import vendor as vendor_script

ROOT = Path(__file__).resolve().parents[1]


def test_vendored_copies_match_their_provenance() -> None:
    """A change inside ``vendor/`` splits the copy from upstream; this fails."""
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "vendor.py"), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_bytecode_and_build_artifacts_are_ignored(tmp_path: Path) -> None:
    copy = tmp_path / "bond-api"
    tree = copy / "src" / "bond_api"
    tree.mkdir(parents=True)
    (tree / "module.py").write_text("VALUE = 1\n", encoding="utf-8")
    (tree / "__pycache__").mkdir()
    (tree / "__pycache__" / "module.cpython-313.pyc").write_bytes(b"\x00")
    (copy / "build").mkdir()
    (copy / "build" / "generated.py").write_text("x = 1\n", encoding="utf-8")

    manifest = vendor_script.Manifest(
        path=copy / "PROVENANCE.json",
        package="bond-api",
        module_path="src/bond_api",
        source_repository="docxology/bond-api",
        sha="0" * 40,
        copied_paths=[],
        sha256={},
        aggregate_sha256="",
        checker_sha256="",
    )
    assert manifest.module_tree() == ["src/bond_api/module.py"]


def test_unrecorded_source_file_is_still_a_finding(tmp_path: Path) -> None:
    copy = tmp_path / "bond-api"
    tree = copy / "src" / "bond_api"
    tree.mkdir(parents=True)
    (tree / "recorded.py").write_text("VALUE = 1\n", encoding="utf-8")
    (tree / "unrecorded.py").write_text("VALUE = 2\n", encoding="utf-8")

    manifest = vendor_script.Manifest(
        path=copy / "PROVENANCE.json",
        package="bond-api",
        module_path="src/bond_api",
        source_repository="docxology/bond-api",
        sha="0" * 40,
        copied_paths=["src/bond_api/recorded.py"],
        sha256={"src/bond_api/recorded.py": vendor_script.sha256(tree / "recorded.py")},
        aggregate_sha256="",
        checker_sha256="",
    )
    findings = vendor_script.check_one(manifest)
    assert any(
        finding.startswith("src/bond_api/unrecorded.py: not part of the recorded copy")
        for finding in findings
    )
