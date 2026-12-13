"""Unit tests for the zero-dependency Arabic LLM token optimizer."""

from __future__ import annotations

import io
import json
import sys
import pytest

from arabic_token_tax.optimizer import (
    DEFAULT_ARABIC_JSON_KEY_MAP,
    dumps_compact_json,
    main as optimizer_cli_main,
    normalize_alef_and_punctuation,
    normalize_eastern_numerals,
    optimize_arabic_for_llm,
    optimize_arabic_with_stats,
    optimize_json_payload,
    strip_optional_tashkeel,
    strip_tatweel_and_bidi,
)


def test_normalize_eastern_arabic_digits():
    raw = "الإيرادات ١٬٤٨٢٫٦ مليون ريال بنسبة نمو ١٤٫٨٪ عام ٢٠٢٦"
    assert normalize_eastern_numerals(raw) == "الإيرادات 1,482.6 مليون ريال بنسبة نمو 14.8% عام 2026"


def test_normalize_persian_extended_digits():
    assert normalize_eastern_numerals("۰۱۲۳۴۵۶۷۸۹") == "0123456789"


def test_normalize_eastern_numerals_ascii_passthrough():
    text = "Revenue grew 14.8% to SAR 1,482.6M in Q3 2026."
    assert normalize_eastern_numerals(text) == text


def test_strip_tatweel_kashida():
    raw = "المـــادة ٤ — الشـــركة وتوزيـــع الأربـــاح"
    assert strip_tatweel_and_bidi(raw) == "المادة ٤ — الشركة وتوزيع الأرباح"


def test_strip_bidi_and_zero_width_marks():
    raw = "\ufeff\u200fطلب \u200e#PA-2026\u200f \u202aنص\u202c \u2066بيان\u2069\u200b\u061c"
    cleaned = strip_tatweel_and_bidi(raw)
    for forbidden in ("\ufeff", "\u200f", "\u200e", "\u202a", "\u202c", "\u2066", "\u2069", "\u200b", "\u061c"):
        assert forbidden not in cleaned
    assert cleaned == "طلب #PA-2026 نص بيان"


def test_strip_tatweel_normalizes_whitespace_and_nbsp():
    raw = "بند\u00a0أول   مع   مسافات\t\tزائدة\r\n\r\n\r\nسطر ثانٍ  "
    assert strip_tatweel_and_bidi(raw) == "بند أول مع مسافات زائدة\n\nسطر ثانٍ"


def test_strip_optional_tashkeel_preserves_base_letters():
    raw = "يَلْتَزِمُ المُتَحَكِّمُ بِحِمَايَةِ البَيَانَاتِ الشَّخْصِيَّةِ"
    assert strip_optional_tashkeel(raw) == "يلتزم المتحكم بحماية البيانات الشخصية"


def test_strip_optional_tashkeel_removes_superscript_alef():
    raw = "ه\u0670ذا التقرير"
    assert "\u0670" not in strip_optional_tashkeel(raw)


def test_normalize_punctuation_preserves_hamza_by_default():
    raw = "أهلاً، كيف الحال؛ هل وصل الطلب؟؟ «نعم» — ممتاز!!"
    cleaned = normalize_alef_and_punctuation(raw)
    assert "أهلاً" in cleaned
    assert "," in cleaned and ";" in cleaned and "?" in cleaned
    assert "،" not in cleaned and "؛" not in cleaned and "؟" not in cleaned
    assert "??" not in cleaned and "!!" not in cleaned
    assert '"' in cleaned and "-" in cleaned


def test_normalize_punctuation_with_alef_flag():
    raw = "إدارة الأعمال الآلية وٱلنظام"
    cleaned = normalize_alef_and_punctuation(raw, normalize_alef=True)
    assert cleaned == "ادارة الاعمال الالية والنظام"


def test_normalize_collapses_whatsapp_elongations():
    raw = "لو سمحتواااا الطلب متأخرررر جججداً"
    cleaned = normalize_alef_and_punctuation(raw)
    assert "واااا" not in cleaned
    assert "رررر" not in cleaned


def test_optimize_safe_restores_arabic_presentation_forms():
    # \ufefb is Arabic Ligature Lam With Alef Isolated Form (ﻻ) found in legacy PDFs
    raw = "\ufefb يوجد تأخير"
    cleaned = optimize_arabic_for_llm(raw, mode="safe")
    assert cleaned == "لا يوجد تأخير"


def test_optimize_empty_and_invalid_mode():
    assert optimize_arabic_for_llm("") == ""
    with pytest.raises(ValueError):
        optimize_arabic_for_llm("نص", mode="turbo")


def test_optimize_safe_and_aggressive_idempotency():
    sample = "\u200fالمـــادة ١٤ — يَلْتَزِمُ المُوَرِّدُ بنسبة ١٥٪، لو سمحتوااا؟؟"
    safe_once = optimize_arabic_for_llm(sample, mode="safe")
    safe_twice = optimize_arabic_for_llm(safe_once, mode="safe")
    assert safe_once == safe_twice

    agg_once = optimize_arabic_for_llm(sample, mode="aggressive")
    agg_twice = optimize_arabic_for_llm(agg_once, mode="aggressive")
    assert agg_once == agg_twice


def test_optimize_with_stats_counts():
    sample = "\u200fالمـــادة ١٢: يَلْتَزِمُ بنسبة ١٥٪"
    report = optimize_arabic_with_stats(sample, mode="safe")
    assert report.eastern_numerals_converted == 5  # ١, ٢, ١, ٥, ٪
    assert report.tatweel_and_bidi_removed >= 4  # RLM + 3 tatweels
    assert report.tashkeel_removed >= 4
    assert report.optimized_utf8_bytes < report.original_utf8_bytes
    assert report.utf8_byte_reduction_pct > 0


def test_optimize_json_payload_maps_arabic_keys_and_nested_values():
    raw_obj = {
        "رقم_الفاتورة": "ZAT-٢٠٢٦-٠٠١",
        "اسم_المورد": "شركة الريـــاض",
        "المبلغ_الإجمالي": "١٣٨٬٠٠٠٫٠٠",
        "بنود_الفاتورة": [
            {"رمز_الصنف": "SKU-١", "الكمية": "١٠", "سعر_الوحدة": "٥٠٠"},
        ],
        "active": True,
        "count": 3,
        "meta": None,
    }
    opt = optimize_json_payload(raw_obj, mode="safe")
    assert opt["invoice_id"] == "ZAT-2026-001"
    assert opt["vendor_name"] == "شركة الرياض"
    assert opt["total_amount"] == "138,000.00"
    assert opt["line_items"][0]["sku"] == "SKU-1"
    assert opt["line_items"][0]["qty"] == "10"
    assert opt["active"] is True
    assert opt["count"] == 3
    assert opt["meta"] is None


def test_optimize_json_payload_custom_key_map_override():
    raw_obj = {"حقل_مخصص": "قيمة ١٢٣", "رقم_الفاتورة": "٩٩"}
    opt = optimize_json_payload(raw_obj, key_map={"حقل_مخصص": "custom_field"})
    assert opt == {"custom_field": "قيمة 123", "invoice_id": "99"}


def test_optimize_json_payload_invalid_mode():
    with pytest.raises(ValueError):
        optimize_json_payload({"a": "b"}, mode="invalid")


def test_dumps_compact_json_disables_ascii_escaping():
    raw_obj = {"اسم_العميل": "شركة النيل", "المبلغ_الإجمالي": "٥٬٠٠٠"}
    compact = dumps_compact_json(raw_obj, mode="safe")
    assert "\\u06" not in compact
    assert '"customer_name":"شركة النيل"' in compact
    assert '"total_amount":"5,000"' in compact
    default_escaped = json.dumps(raw_obj, ensure_ascii=True, indent=2)
    assert len(compact.encode("utf-8")) < len(default_escaped.encode("utf-8"))


def test_default_key_map_has_comprehensive_enterprise_coverage():
    assert len(DEFAULT_ARABIC_JSON_KEY_MAP) >= 60
    assert all(k.isascii() is False for k in DEFAULT_ARABIC_JSON_KEY_MAP.keys())
    assert all(v.isascii() for v in DEFAULT_ARABIC_JSON_KEY_MAP.values())


def test_optimizer_cli_text_and_json_modes(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("المـــادة ١٥ بنسبة ٢٥٪"))
    rc = optimizer_cli_main(["--mode", "safe", "--stats"])
    assert rc == 0
    captured = capsys.readouterr()
    assert captured.out.strip() == "المادة 15 بنسبة 25%"
    assert "UTF-8 bytes:" in captured.err

    monkeypatch.setattr(sys, "stdin", io.StringIO('{"رقم_الفاتورة": "٢٠٢٦"}'))
    rc2 = optimizer_cli_main(["--json", "--stats"])
    assert rc2 == 0
    captured2 = capsys.readouterr()
    assert captured2.out.strip() == '{"invoice_id":"2026"}'
    assert "UTF-8 bytes:" in captured2.err
