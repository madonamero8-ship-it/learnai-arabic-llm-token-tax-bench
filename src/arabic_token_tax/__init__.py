"""Arabic LLM Token Tax & Enterprise Cost Benchmark 2026.

Zero-dependency production Arabic token optimizer for enterprise LLM, RAG,
and ReAct agent pipelines, paired with a 60-document empirical tiktoken
(cl100k_base & o200k_base) benchmark across 6 MENA/GCC enterprise verticals.

Author: Eng. Ibrahim Elghazaly
        AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy
        https://tantajobs.com | Direct WhatsApp: +20 109 803 0332
License: MIT
"""

from .optimizer import (
    DEFAULT_ARABIC_JSON_KEY_MAP,
    OptimizationReport,
    dumps_compact_json,
    normalize_alef_and_punctuation,
    normalize_eastern_numerals,
    optimize_arabic_for_llm,
    optimize_arabic_with_stats,
    optimize_json_payload,
    strip_optional_tashkeel,
    strip_tatweel_and_bidi,
)

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "DEFAULT_ARABIC_JSON_KEY_MAP",
    "OptimizationReport",
    "dumps_compact_json",
    "normalize_alef_and_punctuation",
    "normalize_eastern_numerals",
    "optimize_arabic_for_llm",
    "optimize_arabic_with_stats",
    "optimize_json_payload",
    "strip_optional_tashkeel",
    "strip_tatweel_and_bidi",
]
