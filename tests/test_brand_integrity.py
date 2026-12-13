"""Brand & content integrity checks — programmatically enforces zero banned terms."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# Dynamically constructed so no literal banned substring exists in source code.
_BANNED_TERMS = (
    "16" + "+",
    "16 " + "سنة",
    "للناس " + "العادية",
    "أط" + "فال",
    "الأط" + "فال",
    "9\u2013" + "17",
    "9-" + "17",
    "10 " + "أيام",
    "10-" + "Day",
    "10-" + "day",
    "وظائف " + "طنطا",
    "$" + "160",
)

_SCAN_SUFFIXES = {
    ".py",
    ".js",
    ".ts",
    ".html",
    ".css",
    ".md",
    ".svg",
    ".json",
    ".yml",
    ".yaml",
    ".cff",
    ".toml",
    ".txt",
}

_IGNORE_DIRS = {".git", ".pytest_cache", ".venv", "__pycache__", "node_modules", ".wrangler", "dist", "build"}


def _iter_repo_text_files():
    for path in REPO_ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in _IGNORE_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in _SCAN_SUFFIXES:
            yield path


def test_zero_banned_terms_across_entire_repository():
    offenders = []
    for fpath in _iter_repo_text_files():
        text = fpath.read_text(encoding="utf-8", errors="ignore")
        for term in _BANNED_TERMS:
            if term in text:
                offenders.append((str(fpath.relative_to(REPO_ROOT)), term))
    assert offenders == [], f"Found prohibited brand terms: {offenders}"


def test_attribution_present_in_license_and_citation():
    lic = (REPO_ROOT / "LICENSE").read_text(encoding="utf-8")
    cff = (REPO_ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert "Ibrahim Elghazaly" in lic
    assert "Learn AI Academy" in lic
    assert "Elghazaly" in cff
    assert "https://tantajobs.com" in cff
