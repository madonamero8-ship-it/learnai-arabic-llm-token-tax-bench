"""Pure-Python SVG chart generator for Arabic LLM Token Tax Benchmark 2026.

Generates 3 publication-grade SVG charts directly from `results/benchmark_2026.json`
with ZERO external plotting dependencies, clean Learn AI Academy navy/teal/slate
visual styling, crisp typography, and mathematically spaced labels (zero overlap).

Charts generated:
1. `charts/token_tax_by_vertical.svg`       — 6 verticals: cl100k_base vs o200k_base multiplier
2. `charts/optimizer_savings_breakdown.svg` — Token reduction % across 6 verticals + JSON payloads
3. `charts/gcc_monthly_cost_savings.svg`    — 100K workflows/mo savings in USD, SAR, AED, QAR, EGP
"""

from __future__ import annotations

from html import escape
from pathlib import Path
from typing import Any, Dict, List

NAVY = "#0B1F3A"
NAVY_MID = "#153661"
TEAL = "#0D9488"
CYAN = "#0284C7"
AMBER = "#D97706"
CORAL = "#DC2626"
SLATE_TEXT = "#1E293B"
SLATE_MUTED = "#475569"
GRID_LINE = "#E2E8F0"
CARD_BG = "#F8FAFC"
WHITE = "#FFFFFF"


def _svg_header(width: int, height: int, title: str, subtitle: str) -> List[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{escape(title)}">',
        "  <defs>",
        '    <style>',
        '      .t-title { font: 700 21px "Inter", "Segoe UI", system-ui, -apple-system, sans-serif; fill: #0B1F3A; }',
        '      .t-sub { font: 500 13px "Inter", "Segoe UI", system-ui, -apple-system, sans-serif; fill: #475569; }',
        '      .t-axis { font: 600 12px "Inter", "Segoe UI", system-ui, -apple-system, sans-serif; fill: #334155; }',
        '      .t-tick { font: 500 11.5px "JetBrains Mono", ui-monospace, SFMono-Regular, monospace; fill: #64748B; }',
        '      .t-val { font: 700 12px "JetBrains Mono", ui-monospace, SFMono-Regular, monospace; }',
        '      .t-leg { font: 600 12.5px "Inter", "Segoe UI", system-ui, -apple-system, sans-serif; fill: #1E293B; }',
        '      .t-foot { font: 500 11px "Inter", "Segoe UI", system-ui, -apple-system, sans-serif; fill: #64748B; }',
        "    </style>",
        "  </defs>",
        f'  <rect x="0" y="0" width="{width}" height="{height}" rx="14" fill="{WHITE}" stroke="#CBD5E1" stroke-width="1.2"/>',
        f'  <rect x="0" y="0" width="{width}" height="6" rx="3" fill="{NAVY}"/>',
        f'  <text x="36" y="42" class="t-title">{escape(title)}</text>',
        f'  <text x="36" y="64" class="t-sub">{escape(subtitle)}</text>',
    ]


def _svg_footer(width: int, height: int, note: str) -> List[str]:
    return [
        f'  <line x1="36" y1="{height - 38}" x2="{width - 36}" y2="{height - 38}" stroke="{GRID_LINE}" stroke-width="1"/>',
        f'  <text x="36" y="{height - 16}" class="t-foot">{escape(note)}</text>',
        f'  <text x="{width - 36}" y="{height - 16}" text-anchor="end" class="t-foot">Learn AI Academy · Eng. Ibrahim Elghazaly · tantajobs.com</text>',
        "</svg>",
    ]


def generate_token_tax_by_vertical_svg(results: Dict[str, Any]) -> str:
    """Chart 1: Grouped horizontal bars — cl100k_base vs o200k_base multiplier by vertical."""
    width, height = 960, 560
    ov = results["overall"]["ratios"]
    tk_ver = results["metadata"]["tiktoken_version"]

    lines = _svg_header(
        width,
        height,
        "Arabic LLM Token Tax Across 6 MENA Enterprise Verticals (2026)",
        f"Exact OpenAI tiktoken v{tk_ver} multiplier vs. semantically identical English baseline (1.00x = parity · 60 paired docs)",
    )

    # Legend
    leg_y = 92
    lines.append(f'  <rect x="36" y="{leg_y - 11}" width="14" height="14" rx="3" fill="{NAVY}"/>')
    lines.append(
        f'  <text x="58" y="{leg_y + 1}" class="t-leg">cl100k_base (GPT-4 / text-embedding-3) · Overall {ov["cl100k_tax_multiplier_raw"]:.2f}x</text>'
    )
    lines.append(f'  <rect x="465" y="{leg_y - 11}" width="14" height="14" rx="3" fill="{TEAL}"/>')
    lines.append(
        f'  <text x="487" y="{leg_y + 1}" class="t-leg">o200k_base (GPT-4o / o1 / o3 / GPT-4.1) · Overall {ov["o200k_tax_multiplier_raw"]:.2f}x</text>'
    )

    chart_left = 235
    chart_right = 885
    chart_top = 122
    chart_bottom = 478
    chart_w = chart_right - chart_left
    max_x = 4.5

    # Vertical grid lines + ticks
    ticks = [0.0, 1.0, 2.0, 3.0, 4.0, 4.5]
    for tv in ticks:
        x = chart_left + (tv / max_x) * chart_w
        is_parity = abs(tv - 1.0) < 1e-6
        stroke = CORAL if is_parity else GRID_LINE
        dash = ' stroke-dasharray="5,4"' if is_parity else ""
        sw = "1.6" if is_parity else "1"
        lines.append(
            f'  <line x1="{x:.1f}" y1="{chart_top}" x2="{x:.1f}" y2="{chart_bottom}" stroke="{stroke}" stroke-width="{sw}"{dash}/>'
        )
        lbl = "1.0x (EN)" if is_parity else f"{tv:.1f}x"
        fill_cls = ' fill="#DC2626"' if is_parity else ""
        lines.append(
            f'  <text x="{x:.1f}" y="{chart_bottom + 20}" text-anchor="middle" class="t-tick"{fill_cls}>{lbl}</text>'
        )

    verticals = list(results["by_vertical"].values())
    row_h = (chart_bottom - chart_top) / len(verticals)
    bar_h = 18

    for i, v in enumerate(verticals):
        cy = chart_top + i * row_h + row_h / 2.0
        cl_mult = v["ratios"]["cl100k_tax_multiplier_raw"]
        o2_mult = v["ratios"]["o200k_tax_multiplier_raw"]

        if i % 2 == 0:
            lines.append(
                f'  <rect x="36" y="{chart_top + i * row_h + 3:.1f}" width="{width - 72}" height="{row_h - 6:.1f}" rx="6" fill="{CARD_BG}"/>'
            )

        # Row label
        lines.append(
            f'  <text x="{chart_left - 14}" y="{cy - 2:.1f}" text-anchor="end" class="t-axis">{escape(v["short_en"])}</text>'
        )
        lines.append(
            f'  <text x="{chart_left - 14}" y="{cy + 14:.1f}" text-anchor="end" class="t-tick">10 paired docs</text>'
        )

        # cl100k bar
        w_cl = (cl_mult / max_x) * chart_w
        y_cl = cy - bar_h - 2
        lines.append(
            f'  <rect x="{chart_left}" y="{y_cl:.1f}" width="{w_cl:.1f}" height="{bar_h}" rx="4" fill="{NAVY}"/>'
        )
        lines.append(
            f'  <text x="{chart_left + w_cl + 8:.1f}" y="{y_cl + 13.5:.1f}" class="t-val" fill="{NAVY}">{cl_mult:.2f}x</text>'
        )

        # o200k bar
        w_o2 = (o2_mult / max_x) * chart_w
        y_o2 = cy + 2
        lines.append(
            f'  <rect x="{chart_left}" y="{y_o2:.1f}" width="{w_o2:.1f}" height="{bar_h}" rx="4" fill="{TEAL}"/>'
        )
        lines.append(
            f'  <text x="{chart_left + w_o2 + 8:.1f}" y="{y_o2 + 13.5:.1f}" class="t-val" fill="{TEAL}">{o2_mult:.2f}x</text>'
        )

    lines.extend(
        _svg_footer(
            width,
            height,
            f"Source: Empirical tiktoken v{tk_ver} benchmark (results/benchmark_2026.json). Higher bar = higher Arabic token overhead vs English.",
        )
    )
    return "\n".join(lines) + "\n"


def generate_optimizer_savings_svg(results: Dict[str, Any]) -> str:
    """Chart 2: Zero-dep optimizer token reduction % across all 6 verticals + JSON payloads."""
    width, height = 960, 580
    ov_sv = results["overall"]["optimizer_savings_pct"]
    jp_sv = results["json_payload_benchmark"]["savings_pct"]

    lines = _svg_header(
        width,
        height,
        "Zero-Dependency Arabic Token Optimizer: Empirical Token Savings (%)",
        "Real tiktoken token reduction across 6 prose verticals + structured ERP/ReAct JSON tool payloads",
    )

    leg_y = 92
    lines.append(f'  <rect x="36" y="{leg_y - 11}" width="14" height="14" rx="3" fill="{CYAN}"/>')
    lines.append(
        f'  <text x="58" y="{leg_y + 1}" class="t-leg">cl100k_base Savings (Prose Agg: -{ov_sv["aggressive_cl100k_saved_pct"]:.2f}% · JSON: -{jp_sv["safe_vs_ar_utf8_pretty_cl100k"]:.2f}%)</text>'
    )
    lines.append(f'  <rect x="520" y="{leg_y - 11}" width="14" height="14" rx="3" fill="{TEAL}"/>')
    lines.append(
        f'  <text x="542" y="{leg_y + 1}" class="t-leg">o200k_base Savings (Prose Agg: -{ov_sv["aggressive_o200k_saved_pct"]:.2f}% · JSON: -{jp_sv["safe_vs_ar_utf8_pretty_o200k"]:.2f}%)</text>'
    )

    rows: List[Dict[str, Any]] = []
    for v in results["by_vertical"].values():
        rows.append(
            {
                "label": v["short_en"],
                "sub": "Prose (Aggressive)",
                "cl": v["optimizer_savings_pct"]["aggressive_cl100k_saved_pct"],
                "o2": v["optimizer_savings_pct"]["aggressive_o200k_saved_pct"],
                "accent": False,
            }
        )
    rows.append(
        {
            "label": "ReAct JSON (vs UTF-8)",
            "sub": "ASCII Keys + Compact",
            "cl": jp_sv["safe_vs_ar_utf8_pretty_cl100k"],
            "o2": jp_sv["safe_vs_ar_utf8_pretty_o200k"],
            "accent": True,
        }
    )
    rows.append(
        {
            "label": "ReAct JSON (vs \\u06xx)",
            "sub": "Fixes default json.dumps",
            "cl": jp_sv["safe_vs_ar_default_escaped_cl100k"],
            "o2": jp_sv["safe_vs_ar_default_escaped_o200k"],
            "accent": True,
        }
    )

    chart_left = 235
    chart_right = 875
    chart_top = 120
    chart_bottom = 496
    chart_w = chart_right - chart_left
    max_x = 100.0

    for pct in (0, 20, 40, 60, 80, 100):
        x = chart_left + (pct / max_x) * chart_w
        lines.append(
            f'  <line x1="{x:.1f}" y1="{chart_top}" x2="{x:.1f}" y2="{chart_bottom}" stroke="{GRID_LINE}" stroke-width="1"/>'
        )
        lines.append(
            f'  <text x="{x:.1f}" y="{chart_bottom + 20}" text-anchor="middle" class="t-tick">-{pct}%</text>'
        )

    row_h = (chart_bottom - chart_top) / len(rows)
    bar_h = 14

    for i, r in enumerate(rows):
        cy = chart_top + i * row_h + row_h / 2.0
        bg = "#EFF6FF" if r["accent"] else (CARD_BG if i % 2 == 0 else WHITE)
        lines.append(
            f'  <rect x="36" y="{chart_top + i * row_h + 2:.1f}" width="{width - 72}" height="{row_h - 4:.1f}" rx="5" fill="{bg}"/>'
        )
        lines.append(
            f'  <text x="{chart_left - 14}" y="{cy - 1:.1f}" text-anchor="end" class="t-axis">{escape(r["label"])}</text>'
        )
        lines.append(
            f'  <text x="{chart_left - 14}" y="{cy + 13:.1f}" text-anchor="end" class="t-tick">{escape(r["sub"])}</text>'
        )

        cl_color = NAVY if r["accent"] else CYAN
        o2_color = AMBER if r["accent"] else TEAL

        w_cl = (r["cl"] / max_x) * chart_w
        y_cl = cy - bar_h - 1.5
        lines.append(
            f'  <rect x="{chart_left}" y="{y_cl:.1f}" width="{w_cl:.1f}" height="{bar_h}" rx="3.5" fill="{cl_color}"/>'
        )
        lines.append(
            f'  <text x="{chart_left + w_cl + 8:.1f}" y="{y_cl + 11:.1f}" class="t-val" fill="{cl_color}">-{r["cl"]:.2f}%</text>'
        )

        w_o2 = (r["o2"] / max_x) * chart_w
        y_o2 = cy + 1.5
        lines.append(
            f'  <rect x="{chart_left}" y="{y_o2:.1f}" width="{w_o2:.1f}" height="{bar_h}" rx="3.5" fill="{o2_color}"/>'
        )
        lines.append(
            f'  <text x="{chart_left + w_o2 + 8:.1f}" y="{y_o2 + 11:.1f}" class="t-val" fill="{o2_color}">-{r["o2"]:.2f}%</text>'
        )

    lines.extend(
        _svg_footer(
            width,
            height,
            "Zero runtime dependencies (Python stdlib only). Monotonic reduction verified on 60/60 docs + 10/10 ERP/ReAct JSON payloads.",
        )
    )
    return "\n".join(lines) + "\n"


def generate_gcc_monthly_cost_savings_svg(results: Dict[str, Any]) -> str:
    """Chart 3: Monthly enterprise savings at 100K workflows/mo across tiers + GCC/Egypt currencies."""
    width, height = 960, 560
    tiers = results["enterprise_cost_simulation"]["100000_workflows_per_month"]["tiers"]
    fx = results["metadata"]["fx_rates"]

    lines = _svg_header(
        width,
        height,
        "GCC & Egypt Enterprise LLM Monthly Cost Savings (100K Workflows/Mo)",
        "Multi-turn RAG + ReAct Agent monthly spend: Raw Arabic vs. Optimized Arabic (Text + Compact ASCII-Key JSON)",
    )

    leg_y = 92
    lines.append(f'  <rect x="36" y="{leg_y - 11}" width="14" height="14" rx="3" fill="{CORAL}"/>')
    lines.append(f'  <text x="58" y="{leg_y + 1}" class="t-leg">Raw Arabic Monthly Spend (USD)</text>')
    lines.append(f'  <rect x="315" y="{leg_y - 11}" width="14" height="14" rx="3" fill="{NAVY}"/>')
    lines.append(f'  <text x="337" y="{leg_y + 1}" class="t-leg">Optimized Arabic Spend (USD)</text>')
    lines.append(f'  <rect x="585" y="{leg_y - 11}" width="14" height="14" rx="3" fill="{TEAL}"/>')
    lines.append(f'  <text x="607" y="{leg_y + 1}" class="t-leg">English Baseline Spend (USD)</text>')

    # Left panel: 4 API tiers horizontal comparison (top area), Bottom cards: 5 currencies for GPT-4-Turbo & GPT-4o
    tier_order = [
        ("gpt_4_turbo", "GPT-4-Turbo (cl100k)"),
        ("claude_sonnet_tier", "Claude-Tier (cl100k)"),
        ("gpt_4o", "GPT-4o / 4.1 (o200k)"),
        ("gpt_4o_mini", "GPT-4o-mini (o200k)"),
    ]

    chart_left = 225
    chart_right = 760
    chart_top = 118
    chart_bottom = 352
    chart_w = chart_right - chart_left
    max_usd = max(tiers[k]["monthly_cost"]["arabic_raw"]["USD"] for k, _ in tier_order) * 1.12

    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        val = max_usd * frac
        x = chart_left + frac * chart_w
        lines.append(
            f'  <line x1="{x:.1f}" y1="{chart_top}" x2="{x:.1f}" y2="{chart_bottom}" stroke="{GRID_LINE}" stroke-width="1"/>'
        )
        lines.append(
            f'  <text x="{x:.1f}" y="{chart_bottom + 17}" text-anchor="middle" class="t-tick">${val:,.0f}</text>'
        )

    row_h = (chart_bottom - chart_top) / len(tier_order)
    bar_h = 12

    for i, (tid, short_lbl) in enumerate(tier_order):
        t = tiers[tid]
        cy = chart_top + i * row_h + row_h / 2.0
        raw_u = t["monthly_cost"]["arabic_raw"]["USD"]
        opt_u = t["monthly_cost"]["arabic_opt_aggressive"]["USD"]
        en_u = t["monthly_cost"]["english"]["USD"]
        sav_u = t["monthly_savings_aggressive"]["USD"]
        sav_pct = t["combined_cost_reduction_aggressive_pct"]

        if i % 2 == 0:
            lines.append(
                f'  <rect x="36" y="{chart_top + i * row_h + 2:.1f}" width="{width - 72}" height="{row_h - 4:.1f}" rx="6" fill="{CARD_BG}"/>'
            )

        lines.append(
            f'  <text x="{chart_left - 14}" y="{cy - 2:.1f}" text-anchor="end" class="t-axis">{escape(short_lbl)}</text>'
        )
        lines.append(
            f'  <text x="{chart_left - 14}" y="{cy + 13:.1f}" text-anchor="end" class="t-tick">${t["pricing_usd_per_1m"]["input"]:.2f} / ${t["pricing_usd_per_1m"]["output"]:.2f} per 1M</text>'
        )

        # Raw, Opt, EN stacked bars
        for idx_b, (val_u, col) in enumerate([(raw_u, CORAL), (opt_u, NAVY), (en_u, TEAL)]):
            bw = max(4.0, (val_u / max_usd) * chart_w)
            by = cy - 20 + idx_b * (bar_h + 2)
            lines.append(
                f'  <rect x="{chart_left}" y="{by:.1f}" width="{bw:.1f}" height="{bar_h}" rx="3" fill="{col}"/>'
            )

        # Right-side savings callout badge
        lines.append(
            f'  <rect x="774" y="{cy - 20:.1f}" width="144" height="40" rx="7" fill="#ECFDF5" stroke="#A7F3D0" stroke-width="1"/>'
        )
        lines.append(
            f'  <text x="846" y="{cy - 3:.1f}" text-anchor="middle" class="t-val" fill="#047857">Save ${sav_u:,.0f}/mo</text>'
        )
        lines.append(
            f'  <text x="846" y="{cy + 13:.1f}" text-anchor="middle" class="t-tick" fill="#065F46">-{sav_pct:.1f}% vs Raw AR</text>'
        )

    # Bottom Regional Currency Cards (USD, SAR, AED, QAR, EGP) — GPT-4-Turbo & GPT-4o monthly savings
    lines.append(
        '  <text x="36" y="396" class="t-leg">Monthly Savings by Regional Currency at 100K Workflows/Mo (Top: GPT-4-Turbo cl100k · Bottom: GPT-4o o200k)</text>'
    )

    currencies = [
        ("USD", "$", "US Dollar"),
        ("SAR", "SAR ", f"Saudi Riyal ({fx['SAR']})"),
        ("AED", "AED ", f"UAE Dirham ({fx['AED']})"),
        ("QAR", "QAR ", f"Qatari Riyal ({fx['QAR']})"),
        ("EGP", "EGP ", f"Egyptian Pound ({fx['EGP']})"),
    ]
    card_gap = 12
    card_w = (width - 72 - card_gap * (len(currencies) - 1)) / len(currencies)
    card_y = 408
    card_h = 98

    turbo_sav = tiers["gpt_4_turbo"]["monthly_savings_aggressive"]
    g4o_sav = tiers["gpt_4o"]["monthly_savings_aggressive"]

    for idx_c, (ccy, prefix, subtitle_c) in enumerate(currencies):
        cx = 36 + idx_c * (card_w + card_gap)
        lines.append(
            f'  <rect x="{cx:.1f}" y="{card_y}" width="{card_w:.1f}" height="{card_h}" rx="9" fill="{NAVY}" />'
        )
        lines.append(
            f'  <text x="{cx + 12:.1f}" y="{card_y + 22}" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="#93C5FD">{escape(ccy)} · {escape(subtitle_c.split(" (")[0])}</text>'
        )
        lines.append(
            f'  <text x="{cx + 12:.1f}" y="{card_y + 49}" font-family="JetBrains Mono, monospace" font-size="14.5" font-weight="700" fill="#FFFFFF">{prefix}{turbo_sav[ccy]:,.0f}</text>'
        )
        lines.append(
            f'  <text x="{cx + 12:.1f}" y="{card_y + 66}" font-family="Inter, sans-serif" font-size="10.5" fill="#CBD5E1">GPT-4-Turbo / mo</text>'
        )
        lines.append(
            f'  <text x="{cx + 12:.1f}" y="{card_y + 87}" font-family="JetBrains Mono, monospace" font-size="12" font-weight="700" fill="#5EEAD4">GPT-4o: {prefix}{g4o_sav[ccy]:,.0f}/mo</text>'
        )

    lines.extend(
        _svg_footer(
            width,
            height,
            "Workflow profile: 20 RAG chunks + 4 ReAct JSON payloads input, 5 chunks output per workflow. Public LLM API rates.",
        )
    )
    return "\n".join(lines) + "\n"


def generate_all_charts(results: Dict[str, Any], charts_dir: Path) -> List[Path]:
    """Generate all 3 publication-grade SVG charts and return their file paths."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    outputs = [
        (charts_dir / "token_tax_by_vertical.svg", generate_token_tax_by_vertical_svg(results)),
        (charts_dir / "optimizer_savings_breakdown.svg", generate_optimizer_savings_svg(results)),
        (charts_dir / "gcc_monthly_cost_savings.svg", generate_gcc_monthly_cost_savings_svg(results)),
    ]
    paths: List[Path] = []
    for path, content in outputs:
        path.write_text(content, encoding="utf-8")
        paths.append(path)
    return paths
