"""Zero-dependency production Arabic text & JSON optimizer for LLM/RAG pipelines.

Uses ONLY the Python standard library (`re`, `json`, `unicodedata`, `dataclasses`,
`argparse`, `sys`) so any FastAPI, Django, AWS Lambda, Cloudflare Python Worker,
or n8n enterprise backend can import or vendor this module with zero package bloat.

Transform layers:
- `mode="safe"` (Recommended default for legal, financial, and clinical prompts):
  1. NFKC normalization of Arabic Presentation Forms (PDF/Word glyph artifacts)
  2. Strip tatweel / kashida (`U+0640`) & invisible BiDi control marks
  3. Normalize Eastern Arabic-Indic (`٠-٩`) & Persian (`۰-۹`) numerals + `٫٬٪` -> ASCII
  4. Strip optional tashkeel / diacritical marks (`U+064B-U+065F`, `U+0670`)
  5. Normalize irregular whitespace (NBSP, repeated spaces, excessive blank lines)
- `mode="aggressive"` (Best for RAG indexing, embeddings, search, and high-volume chats):
  All `"safe"` steps plus:
  6. Normalize Arabic punctuation (`،` `؛` `؟` `«»`) & fancy quotes/dashes to 1-byte ASCII
  7. Collapse 3+ repeated character elongations common in WhatsApp/CRM messages
  8. Tighten whitespace around punctuation & brackets (`normalize_alef=False` by default,
     because empirical `o200k_base` measurements show preserving Hamza `أ/إ/آ` preserves
     learned BPE merges; pass `normalize_alef=True` explicitly for `cl100k_base` or lexical search)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional, Tuple

# Eastern Arabic-Indic (U+0660-U+0669), Extended Arabic-Indic / Persian (U+06F0-U+06F9),
# plus Arabic decimal/thousands/percent punctuation.
_EASTERN_NUMERAL_TABLE = str.maketrans(
    {
        "\u0660": "0",
        "\u0661": "1",
        "\u0662": "2",
        "\u0663": "3",
        "\u0664": "4",
        "\u0665": "5",
        "\u0666": "6",
        "\u0667": "7",
        "\u0668": "8",
        "\u0669": "9",
        "\u06f0": "0",
        "\u06f1": "1",
        "\u06f2": "2",
        "\u06f3": "3",
        "\u06f4": "4",
        "\u06f5": "5",
        "\u06f6": "6",
        "\u06f7": "7",
        "\u06f8": "8",
        "\u06f9": "9",
        "\u066b": ".",  # Arabic Decimal Separator (٫)
        "\u066c": ",",  # Arabic Thousands Separator (٬)
        "\u066a": "%",  # Arabic Percent Sign (٪)
    }
)

# Tatweel / kashida (U+0640) + invisible BiDi & zero-width marks frequently injected
# by Microsoft Word, Adobe PDF exporters, WhatsApp exports, and mixed RTL/LTR tables.
_TATWEEL_AND_BIDI_RE = re.compile(
    r"[\u0640\u061c\u200b\u200e\u200f\u202a-\u202e\u2066-\u2069\ufeff]+"
)

# Non-standard horizontal spaces (NBSP, narrow NBSP, figure space, thin space, etc.)
_SPECIAL_SPACES_RE = re.compile(r"[\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]")

# Optional Arabic diacritics / harakat / honorifics (U+0610-U+061A, U+064B-U+065F, U+0670)
_OPTIONAL_TASHKEEL_RE = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670]+")

# Arabic Presentation Forms-A (FB50-FDFF) and Forms-B (FE70-FEFF) from legacy PDFs
_ARABIC_PRESENTATION_FORMS_RE = re.compile(r"[\ufb50-\ufdff\ufe70-\ufeff]+")

# Arabic & typographic punctuation -> compact 1-byte ASCII punctuation
_ARABIC_PUNCT_TABLE = str.maketrans(
    {
        "\u060c": ",",  # Arabic Comma (،)
        "\u061b": ";",  # Arabic Semicolon (؛)
        "\u061f": "?",  # Arabic Question Mark (؟)
        "\u00ab": '"',  # Left-pointing double angle quote («)
        "\u00bb": '"',  # Right-pointing double angle quote (»)
        "\u201c": '"',  # Left double quotation mark (“)
        "\u201d": '"',  # Right double quotation mark (”)
        "\u2018": "'",  # Left single quotation mark (‘)
        "\u2019": "'",  # Right single quotation mark (’)
        "\u2013": "-",  # En dash (–)
        "\u2014": "-",  # Em dash (—)
        "\u2026": "...",  # Horizontal ellipsis (…)
    }
)

# Alef orthographic variants -> bare Alef (ا)
_ALEF_NORM_TABLE = str.maketrans(
    {
        "\u0622": "\u0627",  # آ -> ا
        "\u0623": "\u0627",  # أ -> ا
        "\u0625": "\u0627",  # إ -> ا
        "\u0671": "\u0627",  # ٱ -> ا
    }
)

# Collapse 3+ repeated Arabic letters or punctuation (common in WhatsApp/social tickets)
_ELONGATED_ARABIC_RE = re.compile(r"([\u0621-\u063a\u0641-\u064a])\1{2,}")
_REPEATED_PUNCT_RE = re.compile(r"([?!])\1{1,}")
_MULTI_HORIZ_SPACE_RE = re.compile(r"[ \t]{2,}")
_MULTI_NEWLINE_RE = re.compile(r"\n{3,}")
_SPACE_BEFORE_PUNCT_RE = re.compile(r"[ \t]+([,;:.?!])")
_SPACE_AFTER_OPEN_RE = re.compile(r"([(\[])[ \t]+")
_SPACE_BEFORE_CLOSE_RE = re.compile(r"[ \t]+([)\]])")

# Curated enterprise Arabic JSON key -> compact ASCII key dictionary covering
# ERP (SAP/Oracle), ZATCA VAT, HR/Payroll, NPHIES Healthcare, CRM/Support & ReAct tools.
DEFAULT_ARABIC_JSON_KEY_MAP: Dict[str, str] = {
    # ERP & Invoicing / ZATCA
    "رقم_الفاتورة": "invoice_id",
    "تاريخ_الفاتورة": "invoice_date",
    "تاريخ_الإصدار": "issue_date",
    "تاريخ_الاستحقاق": "due_date",
    "اسم_المورد": "vendor_name",
    "رقم_المورد": "vendor_id",
    "الرقم_الضريبي": "vat_number",
    "اسم_العميل": "customer_name",
    "رقم_العميل": "customer_id",
    "الفرع": "branch",
    "مركز_التكلفة": "cost_center",
    "رقم_أمر_الشراء": "po_number",
    "المبلغ_قبل_الضريبة": "subtotal",
    "ضريبة_القيمة_المضافة": "vat_amount",
    "نسبة_الضريبة": "vat_rate",
    "المبلغ_الإجمالي": "total_amount",
    "العملة": "currency",
    "حالة_السداد": "payment_status",
    "حالة_الاعتماد": "approval_status",
    "طريقة_الدفع": "payment_method",
    "بنود_الفاتورة": "line_items",
    "رمز_الصنف": "sku",
    "وصف_الصنف": "item_desc",
    "الكمية": "qty",
    "سعر_الوحدة": "unit_price",
    "الإجمالي_الفرعي": "line_total",
    "المستودع_المصدر": "source_wh",
    "المستودع_الوجهة": "target_wh",
    "رقم_أمر_التحويل": "transfer_id",
    "الرصيد_المتاح": "available_qty",
    "حد_إعادة_الطلب": "reorder_point",
    "الملاحظات": "notes",
    "ملاحظات": "notes",
    # HR & Payroll / WPS
    "رقم_الموظف": "employee_id",
    "اسم_الموظف": "employee_name",
    "الإدارة": "department",
    "المسمى_الوظيفي": "job_title",
    "تاريخ_التعيين": "hire_date",
    "الراتب_الأساسي": "base_salary",
    "بدل_السكن": "housing_allowance",
    "بدل_النقل": "transport_allowance",
    "الاستقطاعات": "deductions",
    "صافي_الراتب": "net_salary",
    "نوع_الإجازة": "leave_type",
    "تاريخ_البداية": "start_date",
    "تاريخ_النهاية": "end_date",
    "عدد_الأيام": "days",
    "رصيد_الإجازات": "leave_balance",
    "مكافأة_نهاية_الخدمة": "eos_gratuity",
    "نظام_حماية_الأجور": "wps_batch",
    # Fixed Assets & Accounting
    "رقم_الأصل": "asset_id",
    "فئة_الأصل": "asset_class",
    "القيمة_الدفترية": "book_value",
    "الإهلاك_المتراكم": "accum_depr",
    "العمر_الإنتاجي_بالسنوات": "useful_life_yrs",
    # Vendor KYC / Compliance
    "السجل_التجاري": "cr_number",
    "شهادة_الزكاة": "zakat_cert",
    "الحساب_البنكي_آيبان": "iban",
    "تصنيف_المخاطر": "risk_tier",
    "حالة_التحقق": "kyc_status",
    # ReAct Agent / ServiceNow / ITSM / Support
    "اسم_الأداة": "tool_name",
    "معاملات_الاستدعاء": "tool_args",
    "نتيجة_التنفيذ": "tool_result",
    "معرف_الجلسة": "session_id",
    "رقم_التذكرة": "ticket_id",
    "الأولوية": "priority",
    "الحالة": "status",
    "القناة": "channel",
    "ملخص_المشكلة": "summary",
    "الفريق_المسؤول": "assigned_team",
    "مستوى_الخدمة_بالساعات": "sla_hours",
    "التاريخ_والوقت": "timestamp",
    "الخطوة_التالية": "next_action",
    "السبب": "reason",
    "المعتمد": "approver",
    "المرفقات": "attachments",
    "رمز_الاستجابة": "status_code",
}


@dataclass(frozen=True)
class OptimizationReport:
    """Lightweight stats returned by `optimize_arabic_with_stats` (zero external deps)."""

    mode: str
    original_chars: int
    optimized_chars: int
    original_utf8_bytes: int
    optimized_utf8_bytes: int
    char_reduction_pct: float
    utf8_byte_reduction_pct: float
    eastern_numerals_converted: int
    tatweel_and_bidi_removed: int
    tashkeel_removed: int
    optimized_text: str


def _normalize_arabic_presentation_forms(text: str) -> str:
    """Apply NFKC only to Arabic Presentation Form spans so regular text is untouched."""
    if not _ARABIC_PRESENTATION_FORMS_RE.search(text):
        return text
    return _ARABIC_PRESENTATION_FORMS_RE.sub(
        lambda m: unicodedata.normalize("NFKC", m.group(0)), text
    )


def normalize_eastern_numerals(text: str) -> str:
    """Convert Eastern Arabic-Indic (`٠-٩`), Persian (`۰-۹`), and `٫٬٪` to ASCII.

    Examples:
        >>> normalize_eastern_numerals("نمو الإيرادات بنسبة ٢٤٫٥٪ ليصل إلى ١٬٢٥٠ مليون ريال")
        'نمو الإيرادات بنسبة 24.5% ليصل إلى 1,250 مليون ريال'
    """
    return text.translate(_EASTERN_NUMERAL_TABLE)


def strip_tatweel_and_bidi(text: str) -> str:
    """Remove tatweel/kashida (`U+0640`), BiDi control marks, and redundant spaces.

    Removes `U+0640`, `U+061C`, `U+200B`, `U+200E`, `U+200F`, `U+202A-U+202E`,
    `U+2066-U+2069`, and `U+FEFF`, converts non-breaking/typographic spaces to
    plain ASCII space, and collapses repeated horizontal spaces and excess blank lines.
    """
    cleaned = _TATWEEL_AND_BIDI_RE.sub("", text)
    cleaned = _SPECIAL_SPACES_RE.sub(" ", cleaned)
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = "\n".join(_MULTI_HORIZ_SPACE_RE.sub(" ", line).strip() for line in cleaned.split("\n"))
    cleaned = _MULTI_NEWLINE_RE.sub("\n\n", cleaned)
    return cleaned.strip()


def strip_optional_tashkeel(text: str) -> str:
    """Strip non-essential Arabic diacritics (`U+064B-U+065F`, `U+0670`, `U+0610-U+061A`)."""
    return _OPTIONAL_TASHKEEL_RE.sub("", text)


def normalize_alef_and_punctuation(text: str, *, normalize_alef: bool = False) -> str:
    """Normalize Arabic/typographic punctuation, elongation, spacing, and optionally Alef.

    Always normalizes Alef Wasla (`ٱ` -> `ا`) and converts Arabic punctuation
    (`،`->`,`, `؛`->`;`, `؟`->`?`, `«»`->`"`) to compact 1-byte ASCII equivalents.
    By default `normalize_alef=False` because empirical `o200k_base` benchmarks show
    that preserving Hamza (`أ/إ/آ`) retains multi-character BPE merges; set
    `normalize_alef=True` when targeting `cl100k_base` or lexical RAG indexing.
    """
    out = text.translate(_ARABIC_PUNCT_TABLE).replace("\u0671", "\u0627")
    if normalize_alef:
        out = out.translate(_ALEF_NORM_TABLE)
    out = _ELONGATED_ARABIC_RE.sub(r"\1", out)
    out = _REPEATED_PUNCT_RE.sub(r"\1", out)
    out = _SPACE_BEFORE_PUNCT_RE.sub(r"\1", out)
    out = _SPACE_AFTER_OPEN_RE.sub(r"\1", out)
    out = _SPACE_BEFORE_CLOSE_RE.sub(r"\1", out)
    out = _MULTI_HORIZ_SPACE_RE.sub(" ", out)
    return out.strip()


def optimize_arabic_for_llm(
    text: str,
    mode: str = "safe",
    *,
    normalize_alef: bool = False,
) -> str:
    """Optimize Arabic enterprise text for LLM tokenization (`safe` or `aggressive`).

    Args:
        text: Input Arabic (or mixed Arabic/English) text.
        mode: `"safe"` preserves all orthography while removing Eastern digits,
              tatweel, BiDi control characters, optional diacritics, PDF presentation
              forms, and redundant whitespace. `"aggressive"` additionally normalizes
              Arabic punctuation to ASCII, collapses elongated letters, tightens
              punctuation spacing, and optionally unifies Alef forms.
        normalize_alef: Applies only when `mode="aggressive"`. Defaults to False
              to preserve `o200k_base` BPE merges; set True for `cl100k_base`/search.

    Returns:
        Token-optimized UTF-8 string.
    """
    if mode not in ("safe", "aggressive"):
        raise ValueError(f"Unsupported mode {mode!r}; expected 'safe' or 'aggressive'.")
    if not text:
        return ""

    out = _normalize_arabic_presentation_forms(text)
    out = strip_tatweel_and_bidi(out)
    out = normalize_eastern_numerals(out)
    out = strip_optional_tashkeel(out)

    if mode == "aggressive":
        out = normalize_alef_and_punctuation(out, normalize_alef=normalize_alef)

    return out


def optimize_arabic_with_stats(
    text: str,
    mode: str = "safe",
    *,
    normalize_alef: bool = False,
) -> OptimizationReport:
    """Run `optimize_arabic_for_llm` and return character/UTF-8 byte reduction stats."""
    eastern_count = sum(1 for ch in text if ord(ch) in _EASTERN_NUMERAL_TABLE)
    tatweel_bidi_count = sum(len(m.group(0)) for m in _TATWEEL_AND_BIDI_RE.finditer(text))
    tashkeel_count = sum(len(m.group(0)) for m in _OPTIONAL_TASHKEEL_RE.finditer(text))

    optimized = optimize_arabic_for_llm(text, mode=mode, normalize_alef=normalize_alef)
    orig_chars = len(text)
    opt_chars = len(optimized)
    orig_bytes = len(text.encode("utf-8"))
    opt_bytes = len(optimized.encode("utf-8"))

    char_red = ((orig_chars - opt_chars) / orig_chars * 100.0) if orig_chars else 0.0
    byte_red = ((orig_bytes - opt_bytes) / orig_bytes * 100.0) if orig_bytes else 0.0

    return OptimizationReport(
        mode=mode,
        original_chars=orig_chars,
        optimized_chars=opt_chars,
        original_utf8_bytes=orig_bytes,
        optimized_utf8_bytes=opt_bytes,
        char_reduction_pct=round(char_red, 2),
        utf8_byte_reduction_pct=round(byte_red, 2),
        eastern_numerals_converted=eastern_count,
        tatweel_and_bidi_removed=tatweel_bidi_count,
        tashkeel_removed=tashkeel_count,
        optimized_text=optimized,
    )


def optimize_json_payload(
    obj: Any,
    key_map: Optional[Mapping[str, str]] = None,
    *,
    mode: str = "safe",
    normalize_alef: bool = False,
) -> Any:
    """Recursively optimize Arabic JSON payloads for LLM ReAct & tool-calling agents.

    Converts verbose Arabic JSON keys to compact ASCII keys (using
    `DEFAULT_ARABIC_JSON_KEY_MAP` merged with any custom `key_map`) and applies
    `optimize_arabic_for_llm` to all nested string values.
    """
    if mode not in ("safe", "aggressive"):
        raise ValueError(f"Unsupported mode {mode!r}; expected 'safe' or 'aggressive'.")

    merged_map: Dict[str, str] = dict(DEFAULT_ARABIC_JSON_KEY_MAP)
    if key_map:
        merged_map.update(key_map)

    def _transform(node: Any) -> Any:
        if isinstance(node, dict):
            result: Dict[str, Any] = {}
            for raw_k, raw_v in node.items():
                if isinstance(raw_k, str):
                    clean_k = optimize_arabic_for_llm(raw_k, mode="safe")
                    mapped_k = merged_map.get(raw_k) or merged_map.get(clean_k) or clean_k
                else:
                    mapped_k = str(raw_k)
                result[mapped_k] = _transform(raw_v)
            return result
        if isinstance(node, list):
            return [_transform(item) for item in node]
        if isinstance(node, str):
            return optimize_arabic_for_llm(node, mode=mode, normalize_alef=normalize_alef)
        return node

    return _transform(obj)


def dumps_compact_json(
    obj: Any,
    key_map: Optional[Mapping[str, str]] = None,
    *,
    mode: str = "safe",
    normalize_alef: bool = False,
) -> str:
    """Optimize a JSON payload and serialize with `ensure_ascii=False` and compact separators.

    Avoiding Python's default `json.dumps(..., ensure_ascii=True)` prevents catastrophic
    `\\u06xx` 6-character escape expansion on Arabic strings.
    """
    optimized_obj = optimize_json_payload(
        obj, key_map=key_map, mode=mode, normalize_alef=normalize_alef
    )
    return json.dumps(optimized_obj, ensure_ascii=False, separators=(",", ":"))


def _cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="arabic-token-optimize",
        description="Zero-dependency Arabic LLM token optimizer (safe / aggressive / JSON).",
    )
    parser.add_argument(
        "--mode",
        choices=("safe", "aggressive"),
        default="safe",
        help="Optimization mode (default: safe).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Parse input as JSON, map Arabic keys to ASCII, and output compact UTF-8 JSON.",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Print character and UTF-8 byte reduction stats to stderr.",
    )
    return parser


def main(argv: Optional[Tuple[str, ...]] = None) -> int:
    args = _cli_parser().parse_args(argv)
    raw = sys.stdin.read()
    if args.json:
        payload = json.loads(raw)
        out = dumps_compact_json(payload, mode=args.mode)
        sys.stdout.write(out + "\n")
        if args.stats:
            orig_b = len(raw.encode("utf-8"))
            opt_b = len(out.encode("utf-8"))
            red = ((orig_b - opt_b) / orig_b * 100.0) if orig_b else 0.0
            sys.stderr.write(f"UTF-8 bytes: {orig_b} -> {opt_b} (-{red:.2f}%)\n")
        return 0

    report = optimize_arabic_with_stats(raw, mode=args.mode)
    sys.stdout.write(report.optimized_text + "\n")
    if args.stats:
        sys.stderr.write(
            f"Chars: {report.original_chars} -> {report.optimized_chars} (-{report.char_reduction_pct:.2f}%) | "
            f"UTF-8 bytes: {report.original_utf8_bytes} -> {report.optimized_utf8_bytes} (-{report.utf8_byte_reduction_pct:.2f}%)\n"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
