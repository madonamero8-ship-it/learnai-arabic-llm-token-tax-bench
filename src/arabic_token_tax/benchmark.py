"""Real tiktoken empirical benchmark engine & GCC/Egypt LLM FinOps cost simulator.

Computes exact `cl100k_base` (GPT-4 / GPT-4-turbo / text-embedding-3) and
`o200k_base` (GPT-4o / o1 / o3 / GPT-4.1) token counts across all 60 paired
EN/AR enterprise documents and 10 structured ERP/ReAct JSON payloads, then
simulates multi-turn enterprise RAG/Agent monthly and annual costs in USD,
SAR (3.75), AED (3.6725), QAR (3.64), and EGP (49.5).

Zero fabricated metrics: every single figure is empirically computed from
official OpenAI `tiktoken`.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import statistics
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import tiktoken

from .corpus import (
    PAIRED_CORPUS,
    VERTICAL_METADATA,
    PairedDocument,
    get_corpus_by_vertical,
    get_json_payload_pairs,
)
from .optimizer import dumps_compact_json, optimize_arabic_for_llm

FX_RATES: Dict[str, float] = {
    "USD": 1.0,
    "SAR": 3.75,
    "AED": 3.6725,
    "QAR": 3.64,
    "EGP": 49.5,
}

# Standard public LLM API pricing tiers (USD per 1,000,000 tokens).
MODEL_TIERS: Dict[str, Dict[str, Any]] = {
    "gpt_4o": {
        "label": "GPT-4o / GPT-4.1 Tier (o200k_base)",
        "encoding": "o200k_base",
        "input_per_1m_usd": 2.50,
        "output_per_1m_usd": 10.00,
    },
    "gpt_4_turbo": {
        "label": "GPT-4-Turbo / Legacy 100K Tier (cl100k_base)",
        "encoding": "cl100k_base",
        "input_per_1m_usd": 10.00,
        "output_per_1m_usd": 30.00,
    },
    "claude_sonnet_tier": {
        "label": "Frontier Reasoning / Claude-Tier Proxy (cl100k_base)",
        "encoding": "cl100k_base",
        "input_per_1m_usd": 3.00,
        "output_per_1m_usd": 15.00,
    },
    "gpt_4o_mini": {
        "label": "GPT-4o-mini High-Volume Tier (o200k_base)",
        "encoding": "o200k_base",
        "input_per_1m_usd": 0.15,
        "output_per_1m_usd": 0.60,
    },
}

# Transparent multi-turn enterprise RAG/ReAct workflow profile per document/ticket:
# - 20 corpus-chunk equivalents read across a 4-turn RAG session (~1,670 EN input tokens)
# - 4 structured ReAct ERP/CRM tool JSON payloads per workflow (~420 EN JSON tokens)
# - 5 corpus-chunk equivalents generated across reasoning + final reply (~420 EN output tokens)
WORKFLOW_PROFILE: Dict[str, int] = {
    "input_chunks_per_workflow": 20,
    "json_tool_payloads_per_workflow": 4,
    "output_chunks_per_workflow": 5,
    "context_window_tokens": 128000,
}


def _word_count(text: str) -> int:
    return len(text.split())


def _measure_text(text: str, enc_cl: Any, enc_o2: Any) -> Dict[str, Any]:
    chars = len(text)
    utf8_bytes = len(text.encode("utf-8"))
    words = _word_count(text)
    cl_toks = len(enc_cl.encode(text))
    o2_toks = len(enc_o2.encode(text))
    return {
        "chars": chars,
        "utf8_bytes": utf8_bytes,
        "words": words,
        "cl100k_tokens": cl_toks,
        "o200k_tokens": o2_toks,
        "cl100k_tokens_per_word": round(cl_toks / words, 4) if words else 0.0,
        "o200k_tokens_per_word": round(o2_toks / words, 4) if words else 0.0,
        "cl100k_chars_per_token": round(chars / cl_toks, 4) if cl_toks else 0.0,
        "o200k_chars_per_token": round(chars / o2_toks, 4) if o2_toks else 0.0,
    }


def _pct_saved(before: float, after: float) -> float:
    if before <= 0:
        return 0.0
    return round((before - after) / before * 100.0, 2)


def _convert_currencies(usd_amount: float) -> Dict[str, float]:
    return {ccy: round(usd_amount * rate, 2) for ccy, rate in FX_RATES.items()}


def _aggregate_doc_records(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    n = len(records)
    sum_en_cl = sum(r["english"]["cl100k_tokens"] for r in records)
    sum_en_o2 = sum(r["english"]["o200k_tokens"] for r in records)
    sum_en_bytes = sum(r["english"]["utf8_bytes"] for r in records)
    sum_en_chars = sum(r["english"]["chars"] for r in records)
    sum_en_words = sum(r["english"]["words"] for r in records)

    sum_ar_cl = sum(r["arabic_raw"]["cl100k_tokens"] for r in records)
    sum_ar_o2 = sum(r["arabic_raw"]["o200k_tokens"] for r in records)
    sum_ar_bytes = sum(r["arabic_raw"]["utf8_bytes"] for r in records)
    sum_ar_chars = sum(r["arabic_raw"]["chars"] for r in records)
    sum_ar_words = sum(r["arabic_raw"]["words"] for r in records)

    sum_safe_cl = sum(r["arabic_opt_safe"]["cl100k_tokens"] for r in records)
    sum_safe_o2 = sum(r["arabic_opt_safe"]["o200k_tokens"] for r in records)
    sum_safe_bytes = sum(r["arabic_opt_safe"]["utf8_bytes"] for r in records)

    sum_agg_cl = sum(r["arabic_opt_aggressive"]["cl100k_tokens"] for r in records)
    sum_agg_o2 = sum(r["arabic_opt_aggressive"]["o200k_tokens"] for r in records)
    sum_agg_bytes = sum(r["arabic_opt_aggressive"]["utf8_bytes"] for r in records)

    sum_alef_cl = sum(r["arabic_opt_aggressive_alef"]["cl100k_tokens"] for r in records)
    sum_alef_o2 = sum(r["arabic_opt_aggressive_alef"]["o200k_tokens"] for r in records)

    cl_mults = [r["tax_multiplier_cl100k_raw"] for r in records]
    o2_mults = [r["tax_multiplier_o200k_raw"] for r in records]

    return {
        "document_count": n,
        "totals": {
            "english": {
                "chars": sum_en_chars,
                "utf8_bytes": sum_en_bytes,
                "words": sum_en_words,
                "cl100k_tokens": sum_en_cl,
                "o200k_tokens": sum_en_o2,
                "cl100k_tokens_per_word": round(sum_en_cl / sum_en_words, 4),
                "o200k_tokens_per_word": round(sum_en_o2 / sum_en_words, 4),
            },
            "arabic_raw": {
                "chars": sum_ar_chars,
                "utf8_bytes": sum_ar_bytes,
                "words": sum_ar_words,
                "cl100k_tokens": sum_ar_cl,
                "o200k_tokens": sum_ar_o2,
                "cl100k_tokens_per_word": round(sum_ar_cl / sum_ar_words, 4),
                "o200k_tokens_per_word": round(sum_ar_o2 / sum_ar_words, 4),
            },
            "arabic_opt_safe": {
                "utf8_bytes": sum_safe_bytes,
                "cl100k_tokens": sum_safe_cl,
                "o200k_tokens": sum_safe_o2,
            },
            "arabic_opt_aggressive": {
                "utf8_bytes": sum_agg_bytes,
                "cl100k_tokens": sum_agg_cl,
                "o200k_tokens": sum_agg_o2,
            },
            "arabic_opt_aggressive_with_alef_norm": {
                "cl100k_tokens": sum_alef_cl,
                "o200k_tokens": sum_alef_o2,
            },
        },
        "averages_per_doc": {
            "en_cl100k_tokens": round(sum_en_cl / n, 2),
            "en_o200k_tokens": round(sum_en_o2 / n, 2),
            "ar_raw_cl100k_tokens": round(sum_ar_cl / n, 2),
            "ar_raw_o200k_tokens": round(sum_ar_o2 / n, 2),
            "ar_safe_cl100k_tokens": round(sum_safe_cl / n, 2),
            "ar_safe_o200k_tokens": round(sum_safe_o2 / n, 2),
            "ar_aggressive_cl100k_tokens": round(sum_agg_cl / n, 2),
            "ar_aggressive_o200k_tokens": round(sum_agg_o2 / n, 2),
        },
        "ratios": {
            "utf8_byte_ratio_raw": round(sum_ar_bytes / sum_en_bytes, 4),
            "cl100k_tax_multiplier_raw": round(sum_ar_cl / sum_en_cl, 4),
            "o200k_tax_multiplier_raw": round(sum_ar_o2 / sum_en_o2, 4),
            "cl100k_tax_multiplier_safe": round(sum_safe_cl / sum_en_cl, 4),
            "o200k_tax_multiplier_safe": round(sum_safe_o2 / sum_en_o2, 4),
            "cl100k_tax_multiplier_aggressive": round(sum_agg_cl / sum_en_cl, 4),
            "o200k_tax_multiplier_aggressive": round(sum_agg_o2 / sum_en_o2, 4),
            "cl100k_doc_median_multiplier": round(statistics.median(cl_mults), 4),
            "o200k_doc_median_multiplier": round(statistics.median(o2_mults), 4),
            "cl100k_doc_max_multiplier": round(max(cl_mults), 4),
            "o200k_doc_max_multiplier": round(max(o2_mults), 4),
        },
        "optimizer_savings_pct": {
            "safe_utf8_bytes_saved_pct": _pct_saved(sum_ar_bytes, sum_safe_bytes),
            "safe_cl100k_saved_pct": _pct_saved(sum_ar_cl, sum_safe_cl),
            "safe_o200k_saved_pct": _pct_saved(sum_ar_o2, sum_safe_o2),
            "aggressive_utf8_bytes_saved_pct": _pct_saved(sum_ar_bytes, sum_agg_bytes),
            "aggressive_cl100k_saved_pct": _pct_saved(sum_ar_cl, sum_agg_cl),
            "aggressive_o200k_saved_pct": _pct_saved(sum_ar_o2, sum_agg_o2),
            "aggressive_alef_norm_cl100k_saved_pct": _pct_saved(sum_ar_cl, sum_alef_cl),
            "aggressive_alef_norm_o200k_saved_pct": _pct_saved(sum_ar_o2, sum_alef_o2),
        },
        "context_window_128k_docs_fit": {
            "english_cl100k": int(WORKFLOW_PROFILE["context_window_tokens"] // (sum_en_cl / n)),
            "arabic_raw_cl100k": int(WORKFLOW_PROFILE["context_window_tokens"] // (sum_ar_cl / n)),
            "arabic_safe_cl100k": int(WORKFLOW_PROFILE["context_window_tokens"] // (sum_safe_cl / n)),
            "english_o200k": int(WORKFLOW_PROFILE["context_window_tokens"] // (sum_en_o2 / n)),
            "arabic_raw_o200k": int(WORKFLOW_PROFILE["context_window_tokens"] // (sum_ar_o2 / n)),
            "arabic_safe_o200k": int(WORKFLOW_PROFILE["context_window_tokens"] // (sum_safe_o2 / n)),
        },
    }


def _simulate_enterprise_costs(
    overall: Dict[str, Any],
    json_summary: Dict[str, Any],
    volumes: Tuple[int, ...] = (10000, 100000),
) -> Dict[str, Any]:
    """Compute exact USD/SAR/AED/QAR/EGP monthly & annual enterprise LLM spend."""
    in_chunks = WORKFLOW_PROFILE["input_chunks_per_workflow"]
    json_calls = WORKFLOW_PROFILE["json_tool_payloads_per_workflow"]
    out_chunks = WORKFLOW_PROFILE["output_chunks_per_workflow"]

    avgs = overall["averages_per_doc"]
    j_avgs = json_summary["averages_per_payload"]

    scenarios: Dict[str, Any] = {}
    for vol in volumes:
        vol_key = f"{vol}_workflows_per_month"
        tier_results: Dict[str, Any] = {}

        for tier_id, tier in MODEL_TIERS.items():
            enc_key = "cl100k" if tier["encoding"] == "cl100k_base" else "o200k"
            in_rate = tier["input_per_1m_usd"] / 1_000_000.0
            out_rate = tier["output_per_1m_usd"] / 1_000_000.0

            en_in_toks = vol * (in_chunks * avgs[f"en_{enc_key}_tokens"] + json_calls * j_avgs[f"en_compact_{enc_key}_tokens"])
            en_out_toks = vol * (out_chunks * avgs[f"en_{enc_key}_tokens"])
            en_usd = en_in_toks * in_rate + en_out_toks * out_rate

            # Raw Arabic enterprise baseline: raw prose + pretty UTF-8 Arabic JSON keys
            ar_raw_in_toks = vol * (in_chunks * avgs[f"ar_raw_{enc_key}_tokens"] + json_calls * j_avgs[f"ar_utf8_pretty_{enc_key}_tokens"])
            ar_raw_out_toks = vol * (out_chunks * avgs[f"ar_raw_{enc_key}_tokens"])
            ar_raw_usd = ar_raw_in_toks * in_rate + ar_raw_out_toks * out_rate

            # Worst-case default Python json.dumps(..., ensure_ascii=True) trap
            ar_esc_in_toks = vol * (in_chunks * avgs[f"ar_raw_{enc_key}_tokens"] + json_calls * j_avgs[f"ar_default_escaped_{enc_key}_tokens"])
            ar_esc_usd = ar_esc_in_toks * in_rate + ar_raw_out_toks * out_rate

            # Optimized Safe (prose safe + compact ASCII-key JSON)
            ar_safe_in_toks = vol * (in_chunks * avgs[f"ar_safe_{enc_key}_tokens"] + json_calls * j_avgs[f"ar_opt_safe_compact_{enc_key}_tokens"])
            ar_safe_out_toks = vol * (out_chunks * avgs[f"ar_safe_{enc_key}_tokens"])
            ar_safe_usd = ar_safe_in_toks * in_rate + ar_safe_out_toks * out_rate

            # Optimized Aggressive (prose aggressive + compact ASCII-key JSON)
            ar_agg_in_toks = vol * (in_chunks * avgs[f"ar_aggressive_{enc_key}_tokens"] + json_calls * j_avgs[f"ar_opt_aggressive_compact_{enc_key}_tokens"])
            ar_agg_out_toks = vol * (out_chunks * avgs[f"ar_aggressive_{enc_key}_tokens"])
            ar_agg_usd = ar_agg_in_toks * in_rate + ar_agg_out_toks * out_rate

            tax_waste_usd = ar_raw_usd - en_usd
            safe_savings_usd = ar_raw_usd - ar_safe_usd
            agg_savings_usd = ar_raw_usd - ar_agg_usd
            esc_fix_savings_usd = ar_esc_usd - ar_agg_usd

            tier_results[tier_id] = {
                "label": tier["label"],
                "encoding": tier["encoding"],
                "pricing_usd_per_1m": {
                    "input": tier["input_per_1m_usd"],
                    "output": tier["output_per_1m_usd"],
                },
                "monthly_tokens": {
                    "english_input": int(round(en_in_toks)),
                    "english_output": int(round(en_out_toks)),
                    "arabic_raw_input": int(round(ar_raw_in_toks)),
                    "arabic_raw_output": int(round(ar_raw_out_toks)),
                    "arabic_opt_safe_input": int(round(ar_safe_in_toks)),
                    "arabic_opt_safe_output": int(round(ar_safe_out_toks)),
                    "arabic_opt_aggressive_input": int(round(ar_agg_in_toks)),
                    "arabic_opt_aggressive_output": int(round(ar_agg_out_toks)),
                },
                "monthly_cost": {
                    "english": _convert_currencies(en_usd),
                    "arabic_raw": _convert_currencies(ar_raw_usd),
                    "arabic_default_escaped_json": _convert_currencies(ar_esc_usd),
                    "arabic_opt_safe": _convert_currencies(ar_safe_usd),
                    "arabic_opt_aggressive": _convert_currencies(ar_agg_usd),
                },
                "arabic_token_tax_monthly_waste": _convert_currencies(tax_waste_usd),
                "arabic_token_tax_annual_waste": _convert_currencies(tax_waste_usd * 12.0),
                "monthly_savings_safe": _convert_currencies(safe_savings_usd),
                "annual_savings_safe": _convert_currencies(safe_savings_usd * 12.0),
                "monthly_savings_aggressive": _convert_currencies(agg_savings_usd),
                "annual_savings_aggressive": _convert_currencies(agg_savings_usd * 12.0),
                "monthly_savings_vs_escaped_json": _convert_currencies(esc_fix_savings_usd),
                "annual_savings_vs_escaped_json": _convert_currencies(esc_fix_savings_usd * 12.0),
                "combined_cost_reduction_safe_pct": _pct_saved(ar_raw_usd, ar_safe_usd),
                "combined_cost_reduction_aggressive_pct": _pct_saved(ar_raw_usd, ar_agg_usd),
                "combined_cost_reduction_vs_escaped_json_pct": _pct_saved(ar_esc_usd, ar_agg_usd),
            }

        scenarios[vol_key] = {
            "monthly_workflows": vol,
            "tiers": tier_results,
        }

    return scenarios


def run_benchmark() -> Dict[str, Any]:
    """Execute the full 60-document + 10-JSON-payload empirical tiktoken benchmark."""
    enc_cl = tiktoken.get_encoding("cl100k_base")
    enc_o2 = tiktoken.get_encoding("o200k_base")

    doc_records: List[Dict[str, Any]] = []
    for doc in PAIRED_CORPUS:
        ar_safe = optimize_arabic_for_llm(doc.arabic, mode="safe")
        ar_agg = optimize_arabic_for_llm(doc.arabic, mode="aggressive", normalize_alef=False)
        ar_agg_alef = optimize_arabic_for_llm(doc.arabic, mode="aggressive", normalize_alef=True)

        en_m = _measure_text(doc.english, enc_cl, enc_o2)
        ar_m = _measure_text(doc.arabic, enc_cl, enc_o2)
        safe_m = _measure_text(ar_safe, enc_cl, enc_o2)
        agg_m = _measure_text(ar_agg, enc_cl, enc_o2)
        alef_m = _measure_text(ar_agg_alef, enc_cl, enc_o2)

        doc_records.append(
            {
                "doc_id": doc.doc_id,
                "vertical": doc.vertical,
                "title_en": doc.title_en,
                "title_ar": doc.title_ar,
                "region": doc.region,
                "english": en_m,
                "arabic_raw": ar_m,
                "arabic_opt_safe": safe_m,
                "arabic_opt_aggressive": agg_m,
                "arabic_opt_aggressive_alef": alef_m,
                "utf8_byte_ratio_raw": round(ar_m["utf8_bytes"] / en_m["utf8_bytes"], 4),
                "tax_multiplier_cl100k_raw": round(ar_m["cl100k_tokens"] / en_m["cl100k_tokens"], 4),
                "tax_multiplier_o200k_raw": round(ar_m["o200k_tokens"] / en_m["o200k_tokens"], 4),
                "safe_cl100k_saved_pct": _pct_saved(ar_m["cl100k_tokens"], safe_m["cl100k_tokens"]),
                "safe_o200k_saved_pct": _pct_saved(ar_m["o200k_tokens"], safe_m["o200k_tokens"]),
                "aggressive_cl100k_saved_pct": _pct_saved(ar_m["cl100k_tokens"], agg_m["cl100k_tokens"]),
                "aggressive_o200k_saved_pct": _pct_saved(ar_m["o200k_tokens"], agg_m["o200k_tokens"]),
            }
        )

    overall = _aggregate_doc_records(doc_records)

    by_vertical: Dict[str, Any] = {}
    grouped = get_corpus_by_vertical()
    for vertical_key, docs in grouped.items():
        ids = {d.doc_id for d in docs}
        v_records = [r for r in doc_records if r["doc_id"] in ids]
        agg = _aggregate_doc_records(v_records)
        agg["vertical"] = vertical_key
        agg["label_en"] = VERTICAL_METADATA[vertical_key]["label_en"]
        agg["label_ar"] = VERTICAL_METADATA[vertical_key]["label_ar"]
        agg["short_en"] = VERTICAL_METADATA[vertical_key]["short_en"]
        by_vertical[vertical_key] = agg

    # Structured ERP / ReAct JSON Payload Benchmark
    json_records: List[Dict[str, Any]] = []
    for doc in get_json_payload_pairs():
        en_compact = json.dumps(doc.json_payload_en, ensure_ascii=False, separators=(",", ":"))
        ar_utf8_pretty = json.dumps(doc.json_payload_ar, ensure_ascii=False, indent=2)
        ar_default_escaped = json.dumps(doc.json_payload_ar, ensure_ascii=True, indent=2)
        ar_opt_safe = dumps_compact_json(doc.json_payload_ar, mode="safe")
        ar_opt_agg = dumps_compact_json(doc.json_payload_ar, mode="aggressive", normalize_alef=False)

        en_m = _measure_text(en_compact, enc_cl, enc_o2)
        u8_m = _measure_text(ar_utf8_pretty, enc_cl, enc_o2)
        esc_m = _measure_text(ar_default_escaped, enc_cl, enc_o2)
        s_m = _measure_text(ar_opt_safe, enc_cl, enc_o2)
        a_m = _measure_text(ar_opt_agg, enc_cl, enc_o2)

        json_records.append(
            {
                "doc_id": doc.doc_id,
                "title_en": doc.title_en,
                "en_compact": en_m,
                "ar_utf8_pretty": u8_m,
                "ar_default_escaped": esc_m,
                "ar_opt_safe_compact": s_m,
                "ar_opt_aggressive_compact": a_m,
            }
        )

    jn = len(json_records)
    j_en_cl = sum(r["en_compact"]["cl100k_tokens"] for r in json_records)
    j_en_o2 = sum(r["en_compact"]["o200k_tokens"] for r in json_records)
    j_u8_cl = sum(r["ar_utf8_pretty"]["cl100k_tokens"] for r in json_records)
    j_u8_o2 = sum(r["ar_utf8_pretty"]["o200k_tokens"] for r in json_records)
    j_esc_cl = sum(r["ar_default_escaped"]["cl100k_tokens"] for r in json_records)
    j_esc_o2 = sum(r["ar_default_escaped"]["o200k_tokens"] for r in json_records)
    j_s_cl = sum(r["ar_opt_safe_compact"]["cl100k_tokens"] for r in json_records)
    j_s_o2 = sum(r["ar_opt_safe_compact"]["o200k_tokens"] for r in json_records)
    j_a_cl = sum(r["ar_opt_aggressive_compact"]["cl100k_tokens"] for r in json_records)
    j_a_o2 = sum(r["ar_opt_aggressive_compact"]["o200k_tokens"] for r in json_records)

    json_summary: Dict[str, Any] = {
        "payload_count": jn,
        "totals": {
            "en_compact": {"cl100k_tokens": j_en_cl, "o200k_tokens": j_en_o2},
            "ar_utf8_pretty": {"cl100k_tokens": j_u8_cl, "o200k_tokens": j_u8_o2},
            "ar_default_escaped": {"cl100k_tokens": j_esc_cl, "o200k_tokens": j_esc_o2},
            "ar_opt_safe_compact": {"cl100k_tokens": j_s_cl, "o200k_tokens": j_s_o2},
            "ar_opt_aggressive_compact": {"cl100k_tokens": j_a_cl, "o200k_tokens": j_a_o2},
        },
        "averages_per_payload": {
            "en_compact_cl100k_tokens": round(j_en_cl / jn, 2),
            "en_compact_o200k_tokens": round(j_en_o2 / jn, 2),
            "ar_utf8_pretty_cl100k_tokens": round(j_u8_cl / jn, 2),
            "ar_utf8_pretty_o200k_tokens": round(j_u8_o2 / jn, 2),
            "ar_default_escaped_cl100k_tokens": round(j_esc_cl / jn, 2),
            "ar_default_escaped_o200k_tokens": round(j_esc_o2 / jn, 2),
            "ar_opt_safe_compact_cl100k_tokens": round(j_s_cl / jn, 2),
            "ar_opt_safe_compact_o200k_tokens": round(j_s_o2 / jn, 2),
            "ar_opt_aggressive_compact_cl100k_tokens": round(j_a_cl / jn, 2),
            "ar_opt_aggressive_compact_o200k_tokens": round(j_a_o2 / jn, 2),
        },
        "multipliers_vs_en_compact": {
            "ar_utf8_pretty_cl100k": round(j_u8_cl / j_en_cl, 4),
            "ar_utf8_pretty_o200k": round(j_u8_o2 / j_en_o2, 4),
            "ar_default_escaped_cl100k": round(j_esc_cl / j_en_cl, 4),
            "ar_default_escaped_o200k": round(j_esc_o2 / j_en_o2, 4),
            "ar_opt_safe_compact_cl100k": round(j_s_cl / j_en_cl, 4),
            "ar_opt_safe_compact_o200k": round(j_s_o2 / j_en_o2, 4),
            "ar_opt_aggressive_compact_cl100k": round(j_a_cl / j_en_cl, 4),
            "ar_opt_aggressive_compact_o200k": round(j_a_o2 / j_en_o2, 4),
        },
        "savings_pct": {
            "safe_vs_ar_utf8_pretty_cl100k": _pct_saved(j_u8_cl, j_s_cl),
            "safe_vs_ar_utf8_pretty_o200k": _pct_saved(j_u8_o2, j_s_o2),
            "aggressive_vs_ar_utf8_pretty_cl100k": _pct_saved(j_u8_cl, j_a_cl),
            "aggressive_vs_ar_utf8_pretty_o200k": _pct_saved(j_u8_o2, j_a_o2),
            "safe_vs_ar_default_escaped_cl100k": _pct_saved(j_esc_cl, j_s_cl),
            "safe_vs_ar_default_escaped_o200k": _pct_saved(j_esc_o2, j_s_o2),
        },
        "payloads": json_records,
    }

    cost_simulation = _simulate_enterprise_costs(overall, json_summary)

    return {
        "metadata": {
            "benchmark_name": "Arabic LLM Token Tax & Enterprise Cost Benchmark 2026",
            "repo": "https://github.com/madonamero8-ship-it/learnai-arabic-llm-token-tax-bench",
            "live_calculator": "https://arabic-token-tax-bench.madonamero8.workers.dev",
            "version": "1.0.0",
            "generated_utc": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "tiktoken_version": getattr(tiktoken, "__version__", "unknown"),
            "encodings_measured": ["cl100k_base", "o200k_base"],
            "corpus_pairs": len(PAIRED_CORPUS),
            "verticals": len(VERTICAL_METADATA),
            "json_payload_pairs": jn,
            "fx_rates": FX_RATES,
            "workflow_profile": WORKFLOW_PROFILE,
            "author": {
                "name": "Eng. Ibrahim Elghazaly",
                "title": "AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy",
                "website": "https://tantajobs.com",
                "whatsapp": "+20 109 803 0332",
            },
        },
        "overall": overall,
        "by_vertical": by_vertical,
        "json_payload_benchmark": json_summary,
        "enterprise_cost_simulation": cost_simulation,
        "documents": doc_records,
    }


def render_markdown_summary(results: Dict[str, Any]) -> str:
    """Render a crisp, 100% data-driven Markdown summary from benchmark JSON."""
    ov = results["overall"]
    jp = results["json_payload_benchmark"]
    sim10k = results["enterprise_cost_simulation"]["10000_workflows_per_month"]["tiers"]
    sim100k = results["enterprise_cost_simulation"]["100000_workflows_per_month"]["tiers"]

    lines: List[str] = [
        "# Arabic LLM Token Tax & Enterprise Cost Benchmark 2026 — Empirical Summary",
        "",
        f"- **Tokenizer Engine:** Official OpenAI `tiktoken` v`{results['metadata']['tiktoken_version']}` (`cl100k_base` & `o200k_base`)",
        f"- **Corpus:** `{results['metadata']['corpus_pairs']}` semantically aligned EN/AR enterprise pairs across `{results['metadata']['verticals']}` GCC/MENA verticals + `{jp['payload_count']}` structured ERP/ReAct JSON payloads",
        f"- **Author:** Eng. Ibrahim Elghazaly (`AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy | https://tantajobs.com`)",
        "",
        "## 1. Headline Empirical Findings (All 60 Paired Documents)",
        "",
        "| Metric | English Baseline | Arabic Raw | Arabic Optimized (`safe`) | Arabic Optimized (`aggressive`) |",
        "|---|---:|---:|---:|---:|",
        f"| **`cl100k_base` Total Tokens** | {ov['totals']['english']['cl100k_tokens']:,} | {ov['totals']['arabic_raw']['cl100k_tokens']:,} (**{ov['ratios']['cl100k_tax_multiplier_raw']:.2f}x**) | {ov['totals']['arabic_opt_safe']['cl100k_tokens']:,} (**-{ov['optimizer_savings_pct']['safe_cl100k_saved_pct']:.2f}%**) | {ov['totals']['arabic_opt_aggressive']['cl100k_tokens']:,} (**-{ov['optimizer_savings_pct']['aggressive_cl100k_saved_pct']:.2f}%**) |",
        f"| **`o200k_base` Total Tokens** | {ov['totals']['english']['o200k_tokens']:,} | {ov['totals']['arabic_raw']['o200k_tokens']:,} (**{ov['ratios']['o200k_tax_multiplier_raw']:.2f}x**) | {ov['totals']['arabic_opt_safe']['o200k_tokens']:,} (**-{ov['optimizer_savings_pct']['safe_o200k_saved_pct']:.2f}%**) | {ov['totals']['arabic_opt_aggressive']['o200k_tokens']:,} (**-{ov['optimizer_savings_pct']['aggressive_o200k_saved_pct']:.2f}%**) |",
        f"| **UTF-8 Byte Volume** | {ov['totals']['english']['utf8_bytes']:,} B | {ov['totals']['arabic_raw']['utf8_bytes']:,} B (**{ov['ratios']['utf8_byte_ratio_raw']:.2f}x**) | {ov['totals']['arabic_opt_safe']['utf8_bytes']:,} B (**-{ov['optimizer_savings_pct']['safe_utf8_bytes_saved_pct']:.2f}%**) | {ov['totals']['arabic_opt_aggressive']['utf8_bytes']:,} B (**-{ov['optimizer_savings_pct']['aggressive_utf8_bytes_saved_pct']:.2f}%**) |",
        f"| **`cl100k_base` Tokens / Word** | {ov['totals']['english']['cl100k_tokens_per_word']:.2f} | {ov['totals']['arabic_raw']['cl100k_tokens_per_word']:.2f} | — | — |",
        f"| **`o200k_base` Tokens / Word** | {ov['totals']['english']['o200k_tokens_per_word']:.2f} | {ov['totals']['arabic_raw']['o200k_tokens_per_word']:.2f} | — | — |",
        "",
        "### Empirical Discovery: The `o200k_base` Alef-Hamza Normalization Trap",
        f"- Forcing Alef-Hamza stripping (`أ/إ/آ -> ا`) slightly helps legacy `cl100k_base` (`-{ov['optimizer_savings_pct']['aggressive_alef_norm_cl100k_saved_pct']:.2f}%` vs `-{ov['optimizer_savings_pct']['aggressive_cl100k_saved_pct']:.2f}%`), **but HURTS `o200k_base`** (`-{ov['optimizer_savings_pct']['aggressive_alef_norm_o200k_saved_pct']:.2f}%` vs `-{ov['optimizer_savings_pct']['aggressive_o200k_saved_pct']:.2f}%`, adding `+{ov['totals']['arabic_opt_aggressive_with_alef_norm']['o200k_tokens'] - ov['totals']['arabic_opt_aggressive']['o200k_tokens']}` tokens!) because `o200k_base` already learned multi-character BPE merges for correctly hamza-spelled Arabic words (`إلى`, `أن`, `أو`). Our optimizer therefore sets `normalize_alef=False` by default.",
        "",
        "## 2. Breakdown Across All 6 Enterprise Verticals",
        "",
        "| Enterprise Vertical | `cl100k` Tax | `o200k` Tax | Safe Savings (`cl100k`) | Safe Savings (`o200k`) | Agg Savings (`cl100k`) | Agg Savings (`o200k`) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    for vkey, vdata in results["by_vertical"].items():
        lines.append(
            f"| {vdata['label_en']} | **{vdata['ratios']['cl100k_tax_multiplier_raw']:.2f}x** | "
            f"**{vdata['ratios']['o200k_tax_multiplier_raw']:.2f}x** | "
            f"-{vdata['optimizer_savings_pct']['safe_cl100k_saved_pct']:.2f}% | "
            f"-{vdata['optimizer_savings_pct']['safe_o200k_saved_pct']:.2f}% | "
            f"-{vdata['optimizer_savings_pct']['aggressive_cl100k_saved_pct']:.2f}% | "
            f"-{vdata['optimizer_savings_pct']['aggressive_o200k_saved_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "## 3. Structured ERP / ReAct Agent JSON Payload Benchmark (10 Payloads)",
            "",
            "| JSON Serialization Format | `cl100k_base` Tokens | vs. EN Compact | `o200k_base` Tokens | vs. EN Compact |",
            "|---|---:|---:|---:|---:|",
            f"| English Compact JSON (ASCII keys) | {jp['totals']['en_compact']['cl100k_tokens']:,} | 1.00x | {jp['totals']['en_compact']['o200k_tokens']:,} | 1.00x |",
            f"| Arabic Pretty UTF-8 JSON (Arabic keys) | {jp['totals']['ar_utf8_pretty']['cl100k_tokens']:,} | **{jp['multipliers_vs_en_compact']['ar_utf8_pretty_cl100k']:.2f}x** | {jp['totals']['ar_utf8_pretty']['o200k_tokens']:,} | **{jp['multipliers_vs_en_compact']['ar_utf8_pretty_o200k']:.2f}x** |",
            f"| Python Default `json.dumps` (`ensure_ascii=True`) | {jp['totals']['ar_default_escaped']['cl100k_tokens']:,} | **{jp['multipliers_vs_en_compact']['ar_default_escaped_cl100k']:.2f}x** | {jp['totals']['ar_default_escaped']['o200k_tokens']:,} | **{jp['multipliers_vs_en_compact']['ar_default_escaped_o200k']:.2f}x** |",
            f"| **`dumps_compact_json(..., mode='safe')`** | **{jp['totals']['ar_opt_safe_compact']['cl100k_tokens']:,}** | **{jp['multipliers_vs_en_compact']['ar_opt_safe_compact_cl100k']:.2f}x** (-{jp['savings_pct']['safe_vs_ar_utf8_pretty_cl100k']:.2f}% vs UTF-8 / -{jp['savings_pct']['safe_vs_ar_default_escaped_cl100k']:.2f}% vs Escaped) | **{jp['totals']['ar_opt_safe_compact']['o200k_tokens']:,}** | **{jp['multipliers_vs_en_compact']['ar_opt_safe_compact_o200k']:.2f}x** (-{jp['savings_pct']['safe_vs_ar_utf8_pretty_o200k']:.2f}% vs UTF-8 / -{jp['savings_pct']['safe_vs_ar_default_escaped_o200k']:.2f}% vs Escaped) |",
            "",
            "## 4. Multi-Turn Enterprise RAG/Agent Monthly Cost & Savings (USD / SAR / AED / QAR / EGP)",
            "",
            "### 100,000 Workflows / Month (GCC / MENA Enterprise Scale — Combined Text + JSON Optimization)",
            "",
            "| API Tier | AR Raw Monthly (USD) | Optimized Monthly (USD) | Monthly Savings (USD) | Monthly Savings (SAR) | Monthly Savings (AED) | Monthly Savings (QAR) | Monthly Savings (EGP) | Cost Cut |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )

    for tid in ("gpt_4_turbo", "claude_sonnet_tier", "gpt_4o", "gpt_4o_mini"):
        t = sim100k[tid]
        ms = t["monthly_savings_aggressive"]
        lines.append(
            f"| {t['label']} | \\${t['monthly_cost']['arabic_raw']['USD']:,.2f} | "
            f"\\${t['monthly_cost']['arabic_opt_aggressive']['USD']:,.2f} | "
            f"**\\${ms['USD']:,.2f}** | SAR {ms['SAR']:,.2f} | AED {ms['AED']:,.2f} | "
            f"QAR {ms['QAR']:,.2f} | EGP {ms['EGP']:,.2f} | **-{t['combined_cost_reduction_aggressive_pct']:.2f}%** |"
        )

    lines.extend(
        [
            "",
            "### 10,000 Workflows / Month (Mid-Market Enterprise Scale)",
            "",
            "| API Tier | EN Baseline (USD) | AR Raw (USD) | Monthly Token Tax Waste (USD) | Monthly Savings (`aggressive`, USD) | Annual Savings (SAR) |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for tid in ("gpt_4_turbo", "claude_sonnet_tier", "gpt_4o", "gpt_4o_mini"):
        t = sim10k[tid]
        lines.append(
            f"| {t['label']} | \\${t['monthly_cost']['english']['USD']:,.2f} | "
            f"\\${t['monthly_cost']['arabic_raw']['USD']:,.2f} | "
            f"+\\${t['arabic_token_tax_monthly_waste']['USD']:,.2f} | "
            f"**\\${t['monthly_savings_aggressive']['USD']:,.2f}** | "
            f"SAR {t['annual_savings_aggressive']['SAR']:,.2f} |"
        )

    lines.append("")
    return "\n".join(lines)


def write_benchmark_outputs(out_dir: Path) -> Dict[str, Any]:
    """Run the empirical benchmark and write JSON + Markdown summary into `out_dir`."""
    results = run_benchmark()
    results_dir = out_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "benchmark_2026.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (results_dir / "summary.md").write_text(
        render_markdown_summary(results),
        encoding="utf-8",
    )
    return results


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="arabic-token-tax-bench",
        description="Run the 60-document empirical Arabic LLM Token Tax tiktoken benchmark.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("."),
        help="Output project root directory (writes results/benchmark_2026.json and results/summary.md).",
    )
    parser.add_argument(
        "--charts",
        action="store_true",
        help="Also generate the 3 publication-grade SVG charts in charts/.",
    )
    args = parser.parse_args(argv)
    results = write_benchmark_outputs(args.out_dir)
    if args.charts:
        from .charts import generate_all_charts

        generate_all_charts(results, args.out_dir / "charts")

    ov = results["overall"]["ratios"]
    sv = results["overall"]["optimizer_savings_pct"]
    print(
        f"Benchmark complete ({results['metadata']['corpus_pairs']} pairs, tiktoken {results['metadata']['tiktoken_version']}): "
        f"cl100k={ov['cl100k_tax_multiplier_raw']:.2f}x (safe -{sv['safe_cl100k_saved_pct']:.2f}%, agg -{sv['aggressive_cl100k_saved_pct']:.2f}%), "
        f"o200k={ov['o200k_tax_multiplier_raw']:.2f}x (safe -{sv['safe_o200k_saved_pct']:.2f}%, agg -{sv['aggressive_o200k_saved_pct']:.2f}%)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
