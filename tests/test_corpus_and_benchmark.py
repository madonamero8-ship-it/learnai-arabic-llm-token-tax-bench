"""Empirical tiktoken benchmark, corpus completeness, currency math, and SVG tests."""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import tiktoken

from arabic_token_tax.benchmark import (
    FX_RATES,
    MODEL_TIERS,
    render_markdown_summary,
    run_benchmark,
)
from arabic_token_tax.charts import generate_all_charts
from arabic_token_tax.corpus import (
    PAIRED_CORPUS,
    VERTICAL_METADATA,
    get_corpus_by_vertical,
    get_json_payload_pairs,
)
from arabic_token_tax.optimizer import optimize_arabic_for_llm

REPO_ROOT = Path(__file__).resolve().parents[1]
ARABIC_LETTER_RE = re.compile(r"[\u0621-\u064a]")


@pytest.fixture(scope="module")
def benchmark_results():
    return run_benchmark()


def test_corpus_has_exactly_60_paired_docs_across_6_verticals():
    assert len(PAIRED_CORPUS) == 60
    grouped = get_corpus_by_vertical()
    assert len(grouped) == 6
    assert set(grouped.keys()) == set(VERTICAL_METADATA.keys())
    for vkey, docs in grouped.items():
        assert len(docs) == 10, f"Vertical {vkey} expected 10 docs, got {len(docs)}"


def test_corpus_unique_ids_and_bilingual_content():
    ids = [d.doc_id for d in PAIRED_CORPUS]
    assert len(ids) == len(set(ids))
    for doc in PAIRED_CORPUS:
        assert len(doc.english.strip()) >= 120
        assert len(doc.arabic.strip()) >= 100
        assert ARABIC_LETTER_RE.search(doc.arabic), f"{doc.doc_id} missing Arabic letters"
        assert not ARABIC_LETTER_RE.search(doc.english), f"{doc.doc_id} English contains Arabic"


def test_json_payload_pairs_exist_and_serialize():
    pairs = get_json_payload_pairs()
    assert len(pairs) == 10
    for doc in pairs:
        assert isinstance(doc.json_payload_en, dict)
        assert isinstance(doc.json_payload_ar, dict)
        assert json.dumps(doc.json_payload_en)
        assert json.dumps(doc.json_payload_ar, ensure_ascii=False)


def test_real_tiktoken_encodings_available():
    cl = tiktoken.get_encoding("cl100k_base")
    o2 = tiktoken.get_encoding("o200k_base")
    assert len(cl.encode("مرحبا بالعالم")) > 0
    assert len(o2.encode("مرحبا بالعالم")) > 0


@pytest.mark.parametrize("doc", PAIRED_CORPUS, ids=[d.doc_id for d in PAIRED_CORPUS])
def test_monotonic_token_reduction_every_document(doc):
    """Optimized token count must never exceed raw token count on any of the 60 docs."""
    cl = tiktoken.get_encoding("cl100k_base")
    o2 = tiktoken.get_encoding("o200k_base")

    safe_txt = optimize_arabic_for_llm(doc.arabic, mode="safe")
    agg_txt = optimize_arabic_for_llm(doc.arabic, mode="aggressive")

    raw_cl, safe_cl, agg_cl = len(cl.encode(doc.arabic)), len(cl.encode(safe_txt)), len(cl.encode(agg_txt))
    raw_o2, safe_o2, agg_o2 = len(o2.encode(doc.arabic)), len(o2.encode(safe_txt)), len(o2.encode(agg_txt))

    assert safe_cl <= raw_cl, f"{doc.doc_id} cl100k safe regressed: {safe_cl} > {raw_cl}"
    assert agg_cl <= raw_cl, f"{doc.doc_id} cl100k agg regressed: {agg_cl} > {raw_cl}"
    assert safe_o2 <= raw_o2, f"{doc.doc_id} o200k safe regressed: {safe_o2} > {raw_o2}"
    assert agg_o2 <= raw_o2, f"{doc.doc_id} o200k agg regressed: {agg_o2} > {raw_o2}"


def test_overall_token_tax_multipliers_are_realistic(benchmark_results):
    ratios = benchmark_results["overall"]["ratios"]
    assert 2.5 <= ratios["cl100k_tax_multiplier_raw"] <= 4.5
    assert 1.3 <= ratios["o200k_tax_multiplier_raw"] <= 2.3
    assert ratios["cl100k_tax_multiplier_raw"] > ratios["o200k_tax_multiplier_raw"]
    assert ratios["utf8_byte_ratio_raw"] > 1.4


def test_every_vertical_achieves_positive_savings(benchmark_results):
    for vkey, vdata in benchmark_results["by_vertical"].items():
        sv = vdata["optimizer_savings_pct"]
        assert sv["safe_cl100k_saved_pct"] > 5.0, f"{vkey} safe cl100k savings too low"
        assert sv["safe_o200k_saved_pct"] > 5.0, f"{vkey} safe o200k savings too low"
        assert sv["aggressive_cl100k_saved_pct"] >= sv["safe_cl100k_saved_pct"]
        assert sv["aggressive_o200k_saved_pct"] >= sv["safe_o200k_saved_pct"]


def test_o200k_alef_hamza_trap_empirical_finding(benchmark_results):
    """Preserving Hamza (normalize_alef=False) must beat blind Alef stripping on o200k_base."""
    totals = benchmark_results["overall"]["totals"]
    agg_preserve = totals["arabic_opt_aggressive"]["o200k_tokens"]
    agg_strip_alef = totals["arabic_opt_aggressive_with_alef_norm"]["o200k_tokens"]
    assert agg_preserve < agg_strip_alef


def test_json_payload_optimizer_massive_savings(benchmark_results):
    jp = benchmark_results["json_payload_benchmark"]
    assert jp["payload_count"] == 10
    assert jp["multipliers_vs_en_compact"]["ar_default_escaped_cl100k"] > 7.0
    assert jp["multipliers_vs_en_compact"]["ar_default_escaped_o200k"] > 7.0
    assert jp["savings_pct"]["safe_vs_ar_utf8_pretty_cl100k"] > 45.0
    assert jp["savings_pct"]["safe_vs_ar_utf8_pretty_o200k"] > 40.0
    assert jp["savings_pct"]["safe_vs_ar_default_escaped_cl100k"] > 75.0
    assert jp["savings_pct"]["safe_vs_ar_default_escaped_o200k"] > 80.0


def test_enterprise_cost_simulation_currency_math(benchmark_results):
    sim = benchmark_results["enterprise_cost_simulation"]
    assert "10000_workflows_per_month" in sim
    assert "100000_workflows_per_month" in sim

    for vol_key in ("10000_workflows_per_month", "100000_workflows_per_month"):
        tiers = sim[vol_key]["tiers"]
        assert set(tiers.keys()) == set(MODEL_TIERS.keys())
        for tid, t in tiers.items():
            en_usd = t["monthly_cost"]["english"]["USD"]
            raw_usd = t["monthly_cost"]["arabic_raw"]["USD"]
            safe_usd = t["monthly_cost"]["arabic_opt_safe"]["USD"]
            agg_usd = t["monthly_cost"]["arabic_opt_aggressive"]["USD"]
            esc_usd = t["monthly_cost"]["arabic_default_escaped_json"]["USD"]

            assert esc_usd > raw_usd > safe_usd >= agg_usd > en_usd > 0
            assert t["combined_cost_reduction_aggressive_pct"] > 10.0

            # Verify exact FX conversions accounting for unrounded-USD precision
            for ccy, rate in FX_RATES.items():
                expected_sav = round(t["monthly_savings_aggressive"]["USD"] * rate, 2)
                tol = 0.005 * rate + 0.02
                assert abs(t["monthly_savings_aggressive"][ccy] - expected_sav) <= tol
                expected_ann = round(t["monthly_savings_aggressive"][ccy] * 12.0, 2)
                assert abs(t["annual_savings_aggressive"][ccy] - expected_ann) <= 0.12


def test_committed_benchmark_json_matches_fresh_run(benchmark_results):
    json_path = REPO_ROOT / "results" / "benchmark_2026.json"
    assert json_path.exists()
    saved = json.loads(json_path.read_text(encoding="utf-8"))
    assert saved["overall"] == benchmark_results["overall"]
    assert saved["json_payload_benchmark"]["totals"] == benchmark_results["json_payload_benchmark"]["totals"]
    assert saved["enterprise_cost_simulation"] == benchmark_results["enterprise_cost_simulation"]


def test_markdown_summary_renders_verified_numbers(benchmark_results):
    md = render_markdown_summary(benchmark_results)
    ov = benchmark_results["overall"]["ratios"]
    assert f"{ov['cl100k_tax_multiplier_raw']:.2f}x" in md
    assert f"{ov['o200k_tax_multiplier_raw']:.2f}x" in md
    assert "SAR" in md and "AED" in md and "QAR" in md and "EGP" in md


def test_svg_charts_are_valid_xml_and_data_backed(benchmark_results, tmp_path):
    paths = generate_all_charts(benchmark_results, tmp_path)
    assert len(paths) == 3
    for p in paths:
        content = p.read_text(encoding="utf-8")
        root = ET.fromstring(content)
        assert root.tag.endswith("svg")
        assert "Learn AI Academy" in content
    # Verify committed charts also parse cleanly
    for fname in (
        "token_tax_by_vertical.svg",
        "optimizer_savings_breakdown.svg",
        "gcc_monthly_cost_savings.svg",
    ):
        committed = REPO_ROOT / "charts" / fname
        assert committed.exists()
        root = ET.fromstring(committed.read_text(encoding="utf-8"))
        assert root.tag.endswith("svg")
