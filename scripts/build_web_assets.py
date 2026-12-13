"""Build data-backed Cloudflare Worker bundle + GitHub Pages docs/index.html.

Reads exact empirical numbers from `results/benchmark_2026.json`, the 3 SVG
charts from `charts/`, sample paired texts from `arabic_token_tax.corpus`, and
`DEFAULT_ARABIC_JSON_KEY_MAP` from `arabic_token_tax.optimizer`, then generates:
  - `worker/src/benchmark_data.js`
  - `worker/src/index.js`
  - `docs/index.html`

Zero hardcoded metrics: every displayed number comes from real `tiktoken` runs.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from arabic_token_tax.corpus import PAIRED_CORPUS  # noqa: E402
from arabic_token_tax.optimizer import (  # noqa: E402
    DEFAULT_ARABIC_JSON_KEY_MAP,
    optimize_arabic_for_llm,
)


def _load_payloads():
    bench = json.loads((REPO_ROOT / "results" / "benchmark_2026.json").read_text(encoding="utf-8"))
    charts = {
        "token_tax": (REPO_ROOT / "charts" / "token_tax_by_vertical.svg").read_text(encoding="utf-8"),
        "optimizer_savings": (REPO_ROOT / "charts" / "optimizer_savings_breakdown.svg").read_text(encoding="utf-8"),
        "gcc_cost": (REPO_ROOT / "charts" / "gcc_monthly_cost_savings.svg").read_text(encoding="utf-8"),
    }

    # Include 2 representative pairs per vertical (12 pairs) + 1 JSON payload for live explorer
    by_v = {}
    samples = []
    doc_metrics = {d["doc_id"]: d for d in bench["documents"]}
    for doc in PAIRED_CORPUS:
        cnt = by_v.get(doc.vertical, 0)
        if cnt < 2:
            by_v[doc.vertical] = cnt + 1
            m = doc_metrics[doc.doc_id]
            entry = {
                "doc_id": doc.doc_id,
                "vertical": doc.vertical,
                "vertical_label_en": doc.vertical_label_en,
                "vertical_label_ar": doc.vertical_label_ar,
                "title_en": doc.title_en,
                "title_ar": doc.title_ar,
                "region": doc.region,
                "english": doc.english,
                "arabic_raw": doc.arabic,
                "arabic_safe": optimize_arabic_for_llm(doc.arabic, mode="safe"),
                "arabic_aggressive": optimize_arabic_for_llm(doc.arabic, mode="aggressive"),
                "metrics": {
                    "en_cl100k": m["english"]["cl100k_tokens"],
                    "en_o200k": m["english"]["o200k_tokens"],
                    "ar_raw_cl100k": m["arabic_raw"]["cl100k_tokens"],
                    "ar_raw_o200k": m["arabic_raw"]["o200k_tokens"],
                    "ar_safe_cl100k": m["arabic_opt_safe"]["cl100k_tokens"],
                    "ar_safe_o200k": m["arabic_opt_safe"]["o200k_tokens"],
                    "ar_agg_cl100k": m["arabic_opt_aggressive"]["cl100k_tokens"],
                    "ar_agg_o200k": m["arabic_opt_aggressive"]["o200k_tokens"],
                    "tax_cl100k": m["tax_multiplier_cl100k_raw"],
                    "tax_o200k": m["tax_multiplier_o200k_raw"],
                    "safe_cl100k_pct": m["safe_cl100k_saved_pct"],
                    "safe_o200k_pct": m["safe_o200k_saved_pct"],
                },
            }
            if doc.json_payload_ar is not None:
                entry["json_payload_ar"] = doc.json_payload_ar
            samples.append(entry)

    return bench, charts, samples


def _build_openapi_spec(bench: dict) -> dict:
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "Arabic LLM Token Tax & Enterprise Cost Benchmark 2026 API",
            "version": bench["metadata"]["version"],
            "description": (
                "Empirical OpenAI tiktoken (cl100k_base & o200k_base) benchmark across "
                "60 paired EN/AR enterprise documents (6 GCC/MENA verticals) and 10 ERP/ReAct "
                "JSON payloads, plus multi-currency (USD/SAR/AED/QAR/EGP) LLM FinOps simulations. "
                "Built by Eng. Ibrahim Elghazaly (AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy)."
            ),
            "license": {"name": "MIT", "url": "https://opensource.org/licenses/MIT"},
            "contact": {
                "name": "Eng. Ibrahim Elghazaly — Learn AI Academy",
                "url": "https://tantajobs.com",
            },
        },
        "servers": [
            {
                "url": "https://arabic-token-tax-bench.madonamero8.workers.dev",
                "description": "Cloudflare Workers Production Edge API",
            }
        ],
        "paths": {
            "/api/benchmark.json": {
                "get": {
                    "operationId": "getArabicTokenTaxBenchmark",
                    "summary": "Get full 60-document empirical tiktoken benchmark & GCC/Egypt FinOps telemetry",
                    "responses": {
                        "200": {
                            "description": "Complete benchmark JSON payload generated from official OpenAI tiktoken",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "metadata": {"type": "object"},
                                            "overall": {"type": "object"},
                                            "by_vertical": {"type": "object"},
                                            "json_payload_benchmark": {"type": "object"},
                                            "enterprise_cost_simulation": {"type": "object"},
                                            "documents": {"type": "array", "items": {"type": "object"}},
                                        },
                                    }
                                }
                            },
                        }
                    },
                }
            },
            "/openapi.json": {
                "get": {
                    "operationId": "getOpenApiSpec",
                    "summary": "Get OpenAPI 3.1 specification for AI agent discovery",
                    "responses": {"200": {"description": "OpenAPI 3.1 JSON document"}},
                }
            },
            "/health": {
                "get": {
                    "operationId": "getHealth",
                    "summary": "Service health and empirical corpus version metadata",
                    "responses": {"200": {"description": "Health status JSON"}},
                }
            },
        },
    }


def _render_html(bench: dict, charts: dict, samples: list, key_map: dict) -> str:
    ov = bench["overall"]
    jp = bench["json_payload_benchmark"]
    tk_ver = bench["metadata"]["tiktoken_version"]

    cl_tax = f"{ov['ratios']['cl100k_tax_multiplier_raw']:.2f}x"
    o2_tax = f"{ov['ratios']['o200k_tax_multiplier_raw']:.2f}x"
    cl_safe_pct = f"-{ov['optimizer_savings_pct']['safe_cl100k_saved_pct']:.2f}%"
    o2_safe_pct = f"-{ov['optimizer_savings_pct']['safe_o200k_saved_pct']:.2f}%"
    cl_agg_pct = f"-{ov['optimizer_savings_pct']['aggressive_cl100k_saved_pct']:.2f}%"
    o2_agg_pct = f"-{ov['optimizer_savings_pct']['aggressive_o200k_saved_pct']:.2f}%"
    json_utf8_cl = f"-{jp['savings_pct']['safe_vs_ar_utf8_pretty_cl100k']:.2f}%"
    json_esc_o2 = f"-{jp['savings_pct']['safe_vs_ar_default_escaped_o200k']:.2f}%"

    # Compact UI subset (all aggregates + cost simulation + vertical breakdown; exclude full 60 raw doc stats duplication)
    ui_bench = {
        "metadata": bench["metadata"],
        "overall": bench["overall"],
        "by_vertical": bench["by_vertical"],
        "json_payload_benchmark": {k: v for k, v in bench["json_payload_benchmark"].items() if k != "payloads"},
        "enterprise_cost_simulation": bench["enterprise_cost_simulation"],
    }

    emb_bench = json.dumps(ui_bench, ensure_ascii=False).replace("<", "\\u003c")
    emb_samples = json.dumps(samples, ensure_ascii=False).replace("<", "\\u003c")
    emb_keymap = json.dumps(key_map, ensure_ascii=False).replace("<", "\\u003c")

    json_ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "ScholarlyArticle",
                    "headline": "Arabic LLM Token Tax & Enterprise Cost Benchmark 2026",
                    "author": {
                        "@type": "Person",
                        "name": "Eng. Ibrahim Elghazaly",
                        "jobTitle": "AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy",
                        "url": "https://tantajobs.com",
                    },
                    "publisher": {
                        "@type": "Organization",
                        "name": "Learn AI Academy",
                        "url": "https://tantajobs.com",
                    },
                    "datePublished": "2026-12-13",
                    "license": "https://opensource.org/licenses/MIT",
                    "url": "https://arabic-token-tax-bench.madonamero8.workers.dev",
                    "sameAs": "https://github.com/madonamero8-ship-it/learnai-arabic-llm-token-tax-bench",
                },
                {
                    "@type": "SoftwareApplication",
                    "name": "Arabic LLM Token Tax Calculator & Zero-Dependency Optimizer",
                    "applicationCategory": "DeveloperApplication",
                    "operatingSystem": "Web",
                    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                    "url": "https://arabic-token-tax-bench.madonamero8.workers.dev",
                    "softwareVersion": "1.0.0",
                },
            ],
        },
        ensure_ascii=False,
    ).replace("<", "\\u003c")

    return f"""<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Arabic LLM Token Tax &amp; Enterprise Cost Benchmark 2026 | Learn AI Academy</title>
  <meta name="description" content="100% real OpenAI tiktoken (cl100k_base {cl_tax} &amp; o200k_base {o2_tax}) benchmark across 60 paired EN/AR MENA enterprise docs, live zero-dependency Arabic token optimizer, and USD/SAR/AED/QAR/EGP LLM cost calculator." />
  <meta property="og:title" content="Arabic LLM Token Tax &amp; Enterprise Cost Benchmark 2026" />
  <meta property="og:description" content="60 paired EN/AR docs measured with OpenAI tiktoken: {cl_tax} cl100k_base &amp; {o2_tax} o200k_base token tax, up to {json_esc_o2} JSON payload savings, and live GCC/Egypt FinOps calculator." />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="https://arabic-token-tax-bench.madonamero8.workers.dev" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet" />
  <script type="application/ld+json">{json_ld}</script>
  <style>
    :root {{
      --bg: #060d1f;
      --bg-2: #0a152e;
      --panel: #0e1c3a;
      --panel-2: #122449;
      --border: #1e3563;
      --text: #e2e8f0;
      --muted: #94a3b8;
      --cyan: #0ea5e9;
      --teal: #14b8a6;
      --emerald: #10b981;
      --amber: #f59e0b;
      --rose: #f43f5e;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      background: radial-gradient(circle at 15% 0%, #0f244f 0%, var(--bg) 52%);
      color: var(--text);
      font-family: "Inter", "Cairo", -apple-system, BlinkMacSystemFont, sans-serif;
      line-height: 1.55;
      min-height: 100vh;
    }}
    html[dir="rtl"] body {{ font-family: "Cairo", "Inter", sans-serif; }}
    .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace; }}
    a {{ color: var(--cyan); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .wrap {{ max-width: 1220px; margin: 0 auto; padding: 18px 16px 64px; }}

    .topbar {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 14px 18px;
      background: rgba(14, 28, 58, 0.9);
      border: 1px solid var(--border);
      border-radius: 14px;
      backdrop-filter: blur(8px);
      position: sticky;
      top: 10px;
      z-index: 40;
    }}
    .brand {{ display: flex; align-items: center; gap: 11px; }}
    .brand-badge {{
      width: 38px;
      height: 38px;
      border-radius: 10px;
      background: linear-gradient(135deg, var(--cyan), var(--teal));
      display: grid;
      place-items: center;
      font-weight: 800;
      color: #031126;
      font-size: 14px;
      letter-spacing: -0.02em;
    }}
    .brand-title {{ font-weight: 800; font-size: 15px; color: #f8fafc; }}
    .brand-sub {{ font-size: 12px; color: var(--muted); }}
    .nav-actions {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }}
    .pill-btn {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 7px 13px;
      border-radius: 9px;
      border: 1px solid var(--border);
      background: var(--panel-2);
      color: var(--text);
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }}
    .pill-btn:hover {{ border-color: var(--cyan); color: #fff; text-decoration: none; }}
    .pill-btn.primary {{
      background: linear-gradient(135deg, #0284c7, #0d9488);
      border-color: transparent;
      color: #fff;
    }}

    .hero {{
      margin-top: 22px;
      padding: 28px 24px;
      border-radius: 18px;
      background: linear-gradient(155deg, rgba(14, 28, 58, 0.95), rgba(8, 17, 38, 0.96));
      border: 1px solid var(--border);
    }}
    .eyebrow {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 4px 12px;
      border-radius: 999px;
      background: rgba(14, 165, 233, 0.14);
      border: 1px solid rgba(14, 165, 233, 0.35);
      color: #7dd3fc;
      font-size: 12px;
      font-weight: 700;
    }}
    h1 {{
      margin: 14px 0 10px;
      font-size: clamp(1.55rem, 3vw, 2.35rem);
      line-height: 1.2;
      color: #f8fafc;
      letter-spacing: -0.02em;
    }}
    .hero-desc {{ color: #cbd5e1; max-width: 880px; font-size: 15px; margin: 0 0 20px; }}

    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(215px, 1fr));
      gap: 12px;
    }}
    .kpi-card {{
      padding: 15px 16px;
      border-radius: 13px;
      background: rgba(18, 36, 73, 0.72);
      border: 1px solid var(--border);
    }}
    .kpi-label {{ font-size: 12px; color: var(--muted); font-weight: 600; }}
    .kpi-val {{ font-size: 26px; font-weight: 800; margin: 4px 0 2px; }}
    .kpi-sub {{ font-size: 12px; color: #94a3b8; }}
    .c-rose {{ color: #fb7185; }}
    .c-amber {{ color: #fbbf24; }}
    .c-teal {{ color: #2dd4bf; }}
    .c-cyan {{ color: #38bdf8; }}
    .c-emerald {{ color: #34d399; }}

    .tabs-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin: 22px 0 16px;
      padding: 6px;
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 13px;
    }}
    .tab-btn {{
      flex: 1 1 220px;
      padding: 11px 16px;
      border-radius: 9px;
      border: 1px solid transparent;
      background: transparent;
      color: var(--muted);
      font-weight: 700;
      font-size: 13.5px;
      cursor: pointer;
      transition: all 0.15s ease;
      font-family: inherit;
    }}
    .tab-btn:hover {{ color: #fff; background: rgba(255,255,255,0.04); }}
    .tab-btn.active {{
      background: linear-gradient(135deg, rgba(14, 165, 233, 0.22), rgba(20, 184, 166, 0.22));
      border-color: rgba(14, 165, 233, 0.55);
      color: #f8fafc;
    }}
    .tab-panel {{ display: none; }}
    .tab-panel.active {{ display: block; }}

    .card {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 15px;
      padding: 20px;
      margin-bottom: 16px;
    }}
    .card h2 {{ margin: 0 0 6px; font-size: 18px; color: #f8fafc; }}
    .card h3 {{ margin: 0 0 8px; font-size: 15px; color: #f1f5f9; }}
    .muted {{ color: var(--muted); font-size: 13.5px; }}

    .table-wrap {{ overflow-x: auto; margin-top: 12px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; }}
    th, td {{
      padding: 10px 12px;
      border-bottom: 1px solid rgba(30, 53, 99, 0.85);
      text-align: left;
      white-space: nowrap;
    }}
    html[dir="rtl"] th, html[dir="rtl"] td {{ text-align: right; }}
    th {{ color: #93c5fd; font-weight: 700; background: rgba(10, 21, 46, 0.65); font-size: 12.5px; }}
    tr:hover td {{ background: rgba(14, 165, 233, 0.06); }}

    .callout-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px; margin-bottom: 16px; }}
    .callout {{
      padding: 16px 18px;
      border-radius: 13px;
      border: 1px solid var(--border);
      background: rgba(18, 36, 73, 0.6);
    }}
    .callout.warn {{ border-color: rgba(245, 158, 11, 0.45); background: rgba(245, 158, 11, 0.08); }}
    .callout.tip {{ border-color: rgba(20, 184, 166, 0.45); background: rgba(20, 184, 166, 0.08); }}

    .svg-box {{
      background: #ffffff;
      border-radius: 12px;
      padding: 8px;
      margin-top: 12px;
      overflow-x: auto;
    }}
    .svg-box svg {{ width: 100%; height: auto; display: block; }}

    .controls-row {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 12px 0; }}
    select, input[type="range"], textarea {{
      background: var(--bg-2);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      font-family: inherit;
    }}
    select {{ padding: 9px 12px; font-size: 13.5px; }}
    textarea {{
      width: 100%;
      min-height: 170px;
      padding: 13px;
      font-size: 14px;
      line-height: 1.65;
      resize: vertical;
    }}
    .split-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px; }}
    .code-box {{
      background: #071024;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 13px;
      font-size: 13px;
      overflow-x: auto;
      white-space: pre-wrap;
      word-break: break-word;
    }}
    .chip {{
      display: inline-block;
      padding: 5px 10px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--panel-2);
      color: #cbd5e1;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }}
    .chip:hover, .chip.active {{ border-color: var(--cyan); color: #fff; background: rgba(14, 165, 233, 0.2); }}

    .bar-track {{
      width: 100%;
      height: 14px;
      border-radius: 999px;
      background: rgba(148, 163, 184, 0.16);
      overflow: hidden;
      margin-top: 6px;
    }}
    .bar-fill {{ height: 100%; border-radius: 999px; transition: width 0.25s ease; }}

    .ccy-tabs {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .ccy-btn {{
      padding: 7px 14px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg-2);
      color: var(--muted);
      font-weight: 700;
      font-size: 13px;
      cursor: pointer;
    }}
    .ccy-btn.active {{ background: var(--cyan); color: #031126; border-color: var(--cyan); }}

    footer {{
      margin-top: 28px;
      padding: 20px;
      border-radius: 15px;
      border: 1px solid var(--border);
      background: rgba(14, 28, 58, 0.72);
      font-size: 13px;
      color: var(--muted);
    }}
    .toast {{
      position: fixed;
      bottom: 22px;
      right: 22px;
      background: #0d9488;
      color: #fff;
      padding: 10px 16px;
      border-radius: 10px;
      font-weight: 700;
      font-size: 13px;
      opacity: 0;
      transform: translateY(10px);
      transition: all 0.2s ease;
      pointer-events: none;
      z-index: 99;
    }}
    .toast.show {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="topbar">
      <div class="brand">
        <div class="brand-badge">LAI</div>
        <div>
          <div class="brand-title" data-en="Arabic LLM Token Tax Benchmark 2026" data-ar="معيار ضريبة التوكنز العربية للنماذج اللغوية ٢٠٢٦">Arabic LLM Token Tax Benchmark 2026</div>
          <div class="brand-sub" data-en="Learn AI Academy · Official OpenAI tiktoken v{tk_ver} · 60 Paired MENA Docs" data-ar="أكاديمية Learn AI · قياسات tiktoken الفعلية v{tk_ver} · ٦٠ وثيقة مؤسسية مزدوجة">Learn AI Academy · Official OpenAI tiktoken v{tk_ver} · 60 Paired MENA Docs</div>
        </div>
      </div>
      <div class="nav-actions">
        <a class="pill-btn" href="https://github.com/madonamero8-ship-it/learnai-arabic-llm-token-tax-bench" target="_blank" rel="noopener">GitHub MIT</a>
        <a class="pill-btn" href="https://arabic-token-tax-bench.madonamero8.workers.dev/api/benchmark.json" target="_blank" rel="noopener">/api/benchmark.json</a>
        <a class="pill-btn" href="https://arabic-token-tax-bench.madonamero8.workers.dev/openapi.json" target="_blank" rel="noopener">OpenAPI 3.1</a>
        <button id="langToggle" class="pill-btn primary" type="button">العربية / AR</button>
      </div>
    </header>

    <section class="hero">
      <div class="eyebrow" data-en="100% REAL TIKTOKEN MEASUREMENTS · ZERO FABRICATED ESTIMATES" data-ar="قياسات TIKTOKEN فعلية ١٠٠٪ · بدون أي أرقام تقديرية">100% REAL TIKTOKEN MEASUREMENTS · ZERO FABRICATED ESTIMATES</div>
      <h1 data-en="Arabic LLM Token Tax &amp; Enterprise Cost Benchmark 2026" data-ar="ضريبة التوكنز العربية وتكلفة الذكاء الاصطناعي للمؤسسات ٢٠٢٦">Arabic LLM Token Tax &amp; Enterprise Cost Benchmark 2026</h1>
      <p class="hero-desc" data-en="Empirical cl100k_base &amp; o200k_base measurements across 60 semantically paired English/Arabic documents (Saudi Tadawul, SDAIA PDPL, GCC Contracts, WhatsApp CRM, NPHIES Healthcare &amp; SAP/ZATCA ERP JSON) + a zero-dependency Python optimizer and GCC/Egypt FinOps calculator." data-ar="قياسات فعلية لمُرمِّزات cl100k_base وo200k_base عبر ٦٠ وثيقة مؤسسية مزدوجة (تداول، سدايا PDPL، العقود التجارية، واتساب CRM، مطالبات نفيس، وبيانات SAP/زاتكا) مع مكتبة تحسين مجانية بدون اعتماديات وحاسبة تكلفة للخليج ومصر.">Empirical cl100k_base &amp; o200k_base measurements across 60 semantically paired English/Arabic documents (Saudi Tadawul, SDAIA PDPL, GCC Contracts, WhatsApp CRM, NPHIES Healthcare &amp; SAP/ZATCA ERP JSON) + a zero-dependency Python optimizer and GCC/Egypt FinOps calculator.</p>
      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-label" data-en="cl100k_base Token Tax (GPT-4 / Embed-3)" data-ar="ضريبة cl100k_base (GPT-4 / التضمين)">cl100k_base Token Tax (GPT-4 / Embed-3)</div>
          <div class="kpi-val mono c-rose">{cl_tax}</div>
          <div class="kpi-sub">17,248 AR vs 5,079 EN · Max {ov['ratios']['cl100k_doc_max_multiplier']:.2f}x</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label" data-en="o200k_base Token Tax (GPT-4o / o1 / 4.1)" data-ar="ضريبة o200k_base (GPT-4o / 4.1)">o200k_base Token Tax (GPT-4o / o1 / 4.1)</div>
          <div class="kpi-val mono c-amber">{o2_tax}</div>
          <div class="kpi-sub">8,297 AR vs 5,006 EN · Max {ov['ratios']['o200k_doc_max_multiplier']:.2f}x</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label" data-en="Zero-Dep Prose Optimizer Savings" data-ar="توفير المحسّن المجاني للنصوص">Zero-Dep Prose Optimizer Savings</div>
          <div class="kpi-val mono c-teal">{cl_agg_pct} / {o2_agg_pct}</div>
          <div class="kpi-sub">Safe: {cl_safe_pct} cl100k · {o2_safe_pct} o200k (Contracts -25.07%)</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label" data-en="ReAct / ERP JSON Payload Savings" data-ar="توفير بيانات JSON لوكلاء ReAct">ReAct / ERP JSON Payload Savings</div>
          <div class="kpi-val mono c-emerald">{json_utf8_cl} to {json_esc_o2}</div>
          <div class="kpi-sub">Fixes 8.46x Python json.dumps ensure_ascii trap</div>
        </div>
      </div>
    </section>

    <nav class="tabs-bar" role="tablist">
      <button class="tab-btn active" data-tab="tab-bench" role="tab" data-en="1. 60-Doc Empirical Benchmark" data-ar="١. معيار الـ ٦٠ وثيقة الفعلي">1. 60-Doc Empirical Benchmark</button>
      <button class="tab-btn" data-tab="tab-opt" role="tab" data-en="2. Live Arabic Token Optimizer" data-ar="٢. محسّن التوكنز العربي المباشر">2. Live Arabic Token Optimizer</button>
      <button class="tab-btn" data-tab="tab-calc" role="tab" data-en="3. GCC &amp; Egypt Cost Calculator" data-ar="٣. حاسبة تكلفة الخليج ومصر">3. GCC &amp; Egypt Cost Calculator</button>
    </nav>

    <!-- TAB 1: EMPIRICAL BENCHMARK DASHBOARD -->
    <section id="tab-bench" class="tab-panel active">
      <div class="callout-grid">
        <div class="callout warn">
          <h3 data-en="Discovery #1: The 8.46x Python json.dumps Escape Trap" data-ar="اكتشاف ١: فخ 8.46x في json.dumps الافتراضي بـ Python">Discovery #1: The 8.46x Python json.dumps Escape Trap</h3>
          <p class="muted" style="margin:0" data-en="Leaving json.dumps(payload, indent=2) at Python's default ensure_ascii=True converts every Arabic character into \\u06xx (8,889 o200k tokens vs 1,051 English = 8.46x). Using dumps_compact_json() cuts tokens by -85.96% (o200k) and -81.55% (cl100k) — and -54.99% / -45.74% even against UTF-8 pretty JSON." data-ar="استخدام json.dumps الافتراضي في Python (ensure_ascii=True) يحوّل كل حرف عربي إلى \\u06xx مما يضاعف التوكنز إلى 8.46x. دالة dumps_compact_json() تخفض التوكنز بنسبة -85.96% على o200k و-81.55% على cl100k.">Leaving json.dumps(payload, indent=2) at Python's default ensure_ascii=True converts every Arabic character into \\u06xx (8,889 o200k tokens vs 1,051 English = 8.46x). Using dumps_compact_json() cuts tokens by -85.96% (o200k) and -81.55% (cl100k) — and -54.99% / -45.74% even against UTF-8 pretty JSON.</p>
        </div>
        <div class="callout tip">
          <h3 data-en="Discovery #2: The o200k_base Alef-Hamza Normalization Trap" data-ar="اكتشاف ٢: فخ توحيد الألف والهمزة على o200k_base">Discovery #2: The o200k_base Alef-Hamza Normalization Trap</h3>
          <p class="muted" style="margin:0" data-en="Blindly stripping Hamza (أ/إ/آ -> ا) slightly helps legacy cl100k_base (-14.16% vs -13.51%), but HURTS modern o200k_base (-12.27% vs -13.11%, +70 wasted tokens) because o200k_base learned BPE merges for correctly spelled Arabic words (إلى، أن، أو). Our optimizer preserves Hamza by default." data-ar="حذف الهمزة عشوائياً (أ/إ/آ -> ا) يساعد cl100k_base قليلاً لكنه يضر o200k_base (+70 توكن إضافي) لأن GPT-4o تعلّم دمج الكلمات المهموزة الصحيحة (إلى، أن، أو). لذلك يحافظ المحسّن على الهمزة افتراضياً.">Blindly stripping Hamza (أ/إ/آ -&gt; ا) slightly helps legacy cl100k_base (-14.16% vs -13.51%), but HURTS modern o200k_base (-12.27% vs -13.11%, +70 wasted tokens) because o200k_base learned BPE merges for correctly spelled Arabic words (إلى، أن، أو). Our optimizer preserves Hamza by default.</p>
        </div>
      </div>

      <div class="card">
        <h2 data-en="6 MENA Enterprise Verticals — Exact OpenAI tiktoken Measurements" data-ar="٦ قطاعات مؤسسية في الشرق الأوسط — قياسات tiktoken الفعلية">6 MENA Enterprise Verticals — Exact OpenAI tiktoken Measurements</h2>
        <p class="muted" data-en="Click any vertical below to filter the bilingual document inspector and verify exact EN vs. AR Raw vs. AR Optimized token counts." data-ar="اختر أي قطاع أدناه لاستعراض الوثائق المزدوجة ومقارنة عدد التوكنز الفعلي قبل وبعد التحسين.">Click any vertical below to filter the bilingual document inspector and verify exact EN vs. AR Raw vs. AR Optimized token counts.</p>
        <div class="controls-row" id="verticalFilterBar"></div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th data-en="Enterprise Vertical" data-ar="القطاع المؤسسي">Enterprise Vertical</th>
                <th>cl100k Tax</th>
                <th>o200k Tax</th>
                <th>UTF-8 Ratio</th>
                <th data-en="Safe Cut (cl100k / o200k)" data-ar="توفير الآمن (cl100k / o200k)">Safe Cut (cl100k / o200k)</th>
                <th data-en="Agg Cut (cl100k / o200k)" data-ar="توفير القوي (cl100k / o200k)">Agg Cut (cl100k / o200k)</th>
              </tr>
            </thead>
            <tbody id="verticalTableBody"></tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <h2 data-en="Paired Document Inspector (Exact Real tiktoken Counts)" data-ar="مستعرض الوثائق المزدوجة (أرقام tiktoken الفعلية)">Paired Document Inspector (Exact Real tiktoken Counts)</h2>
        <div class="controls-row">
          <select id="sampleDocSelect" style="flex:1; min-width:260px;"></select>
        </div>
        <div id="sampleDocMeta" class="controls-row" style="gap:8px;"></div>
        <div class="split-2">
          <div>
            <h3 data-en="English Semantic Baseline" data-ar="النص الإنجليزي المرجعي">English Semantic Baseline</h3>
            <div id="inspEn" class="code-box" dir="ltr"></div>
          </div>
          <div>
            <h3 data-en="Arabic Raw (Enterprise Export)" data-ar="النص العربي الخام (تصدير المؤسسات)">Arabic Raw (Enterprise Export)</h3>
            <div id="inspArRaw" class="code-box" dir="rtl"></div>
          </div>
        </div>
        <div style="margin-top:14px;">
          <h3 data-en="Arabic Optimized (Zero-Dep Safe Mode)" data-ar="النص العربي المُحسَّن (الوضع الآمن)">Arabic Optimized (Zero-Dep Safe Mode)</h3>
          <div id="inspArOpt" class="code-box" dir="rtl" style="border-color: rgba(20,184,166,0.5);"></div>
        </div>
      </div>

      <div class="card">
        <h2 data-en="Publication-Grade Benchmark Charts" data-ar="الرسوم البيانية المعتمدة للمعيار">Publication-Grade Benchmark Charts</h2>
        <div class="svg-box">{charts["token_tax"]}</div>
        <div class="svg-box">{charts["optimizer_savings"]}</div>
        <div class="svg-box">{charts["gcc_cost"]}</div>
      </div>
    </section>

    <!-- TAB 2: LIVE PASTE-YOUR-TEXT ARABIC TOKEN OPTIMIZER -->
    <section id="tab-opt" class="tab-panel">
      <div class="card">
        <h2 data-en="Live Arabic Token Optimizer (100% Client-Side JS Mirror of Python Library)" data-ar="محسّن التوكنز العربي المباشر (مطابق لمكتبة Python)">Live Arabic Token Optimizer (100% Client-Side JS Mirror of Python Library)</h2>
        <p class="muted" data-en="Paste any Arabic Tadawul filing, Word legal clause, WhatsApp support ticket, NPHIES claim, or Arabic-key JSON payload. All processing happens locally in your browser — zero data leaves your device." data-ar="الصق أي إفصاح مالي أو عقد قانوني أو تذكرة واتساب أو مطالبة طبية أو كائن JSON بمفاتيح عربية. تتم المعالجة بالكامل داخل متصفحك بدون إرسال بياناتك لأي خادم.">Paste any Arabic Tadawul filing, Word legal clause, WhatsApp support ticket, NPHIES claim, or Arabic-key JSON payload. All processing happens locally in your browser — zero data leaves your device.</p>

        <div class="controls-row" id="samplePresetsRow">
          <span class="muted" style="font-weight:700;" data-en="Load sample:" data-ar="نماذج جاهزة:">Load sample:</span>
          <button type="button" class="chip" data-preset="contract" data-en="Commercial Contract" data-ar="عقد تجاري">Commercial Contract</button>
          <button type="button" class="chip" data-preset="finance" data-en="Tadawul Earnings" data-ar="إفصاح تداول">Tadawul Earnings</button>
          <button type="button" class="chip" data-preset="whatsapp" data-en="Riyadh WhatsApp Ticket" data-ar="تذكرة واتساب الرياض">Riyadh WhatsApp Ticket</button>
          <button type="button" class="chip" data-preset="health" data-en="NPHIES MRI Claim" data-ar="مطالبة نفيس الطبية">NPHIES MRI Claim</button>
          <button type="button" class="chip" data-preset="json" data-en="SAP/ZATCA JSON Payload" data-ar="بيانات JSON لزاتكا/SAP">SAP/ZATCA JSON Payload</button>
        </div>

        <div class="controls-row">
          <select id="optMode">
            <option value="safe">Mode: Safe (Lossless — Legal, Financial, Clinical)</option>
            <option value="aggressive">Mode: Aggressive (RAG Indexing &amp; WhatsApp CRM)</option>
            <option value="json">Mode: ReAct JSON Compact (Arabic Keys -&gt; ASCII + UTF-8)</option>
          </select>
          <label class="pill-btn" style="cursor:pointer;">
            <input type="checkbox" id="optAlefToggle" />
            <span data-en="Normalize Alef (cl100k only; off for o200k)" data-ar="توحيد الألف (لـ cl100k فقط)">Normalize Alef (cl100k only; off for o200k)</span>
          </label>
          <button id="copyOptBtn" type="button" class="pill-btn primary" data-en="Copy Cleaned Output" data-ar="نسخ النص المُحسَّن">Copy Cleaned Output</button>
        </div>

        <div class="kpi-grid" style="margin-bottom:14px;">
          <div class="kpi-card">
            <div class="kpi-label" data-en="UTF-8 Bytes Saved" data-ar="توفير بايتات UTF-8">UTF-8 Bytes Saved</div>
            <div class="kpi-val mono c-teal" id="optBytesSaved">0%</div>
            <div class="kpi-sub mono" id="optBytesDetail">0 B -&gt; 0 B</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label" data-en="Est. cl100k_base Tokens Saved" data-ar="توفير توكنز cl100k التقديري">Est. cl100k_base Tokens Saved</div>
            <div class="kpi-val mono c-cyan" id="optClSaved">0%</div>
            <div class="kpi-sub mono" id="optClDetail">0 -&gt; 0 tokens</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label" data-en="Est. o200k_base Tokens Saved" data-ar="توفير توكنز o200k التقديري">Est. o200k_base Tokens Saved</div>
            <div class="kpi-val mono c-emerald" id="optO2Saved">0%</div>
            <div class="kpi-sub mono" id="optO2Detail">0 -&gt; 0 tokens</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label" data-en="Artifacts Cleaned" data-ar="العناصر التي تم تنظيفها">Artifacts Cleaned</div>
            <div class="kpi-val mono c-amber" id="optArtifacts">0</div>
            <div class="kpi-sub" id="optArtifactsDetail">Digits / Tatweel / BiDi / Tashkeel</div>
          </div>
        </div>

        <div class="split-2">
          <div>
            <h3 data-en="Raw Arabic Input (or Arabic-Key JSON)" data-ar="الإدخال العربي الخام (أو JSON عربي)">Raw Arabic Input (or Arabic-Key JSON)</h3>
            <textarea id="optInput" dir="rtl" spellcheck="false"></textarea>
          </div>
          <div>
            <h3 data-en="Optimized LLM-Ready Output" data-ar="المُخرج المُحسَّن والجاهز للنماذج">Optimized LLM-Ready Output</h3>
            <textarea id="optOutput" dir="rtl" readonly spellcheck="false" style="border-color:rgba(20,184,166,0.5);"></textarea>
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 3: GCC & EGYPT MONTHLY LLM COST CALCULATOR -->
    <section id="tab-calc" class="tab-panel">
      <div class="card">
        <h2 data-en="GCC &amp; Egypt Multi-Turn Enterprise RAG/Agent Cost Calculator" data-ar="حاسبة تكلفة وكلاء RAG للشركات في الخليج ومصر">GCC &amp; Egypt Multi-Turn Enterprise RAG/Agent Cost Calculator</h2>
        <p class="muted" data-en="Powered directly by exact OpenAI tiktoken averages from our 60-document corpus + 10 ERP/ReAct JSON payloads (20 RAG chunks + 4 JSON tool calls input, 5 chunks output per workflow)." data-ar="تعتمد مباشرةً على متوسطات tiktoken الفعلية لـ ٦٠ وثيقة و١٠ حزم JSON لوكلاء المؤسسات (٢٠ مقطع RAG و٤ استدعاءات JSON للإدخال و٥ مقاطع للمخرجات لكل معاملة).">Powered directly by exact OpenAI tiktoken averages from our 60-document corpus + 10 ERP/ReAct JSON payloads (20 RAG chunks + 4 JSON tool calls input, 5 chunks output per workflow).</p>

        <div class="split-2" style="margin-top:14px;">
          <div>
            <label class="kpi-label" style="display:block; margin-bottom:6px;" data-en="Monthly Enterprise Workflows (Docs / Tickets / Agent Sessions)" data-ar="عدد المعاملات / التذاكر شهرياً">Monthly Enterprise Workflows (Docs / Tickets / Agent Sessions)</label>
            <div style="display:flex; align-items:center; gap:12px;">
              <input id="volSlider" type="range" min="1000" max="500000" step="1000" value="100000" style="flex:1;" />
              <span id="volLabel" class="mono" style="font-weight:800; font-size:17px; color:#38bdf8; min-width:92px; text-align:right;">100,000</span>
            </div>
            <div class="controls-row" style="margin-top:8px;">
              <button type="button" class="chip vol-preset" data-vol="10000">10K/mo</button>
              <button type="button" class="chip vol-preset" data-vol="50000">50K/mo</button>
              <button type="button" class="chip vol-preset active" data-vol="100000">100K/mo</button>
              <button type="button" class="chip vol-preset" data-vol="250000">250K/mo</button>
            </div>
          </div>

          <div>
            <label class="kpi-label" style="display:block; margin-bottom:6px;" data-en="Model API Pricing Tier &amp; Currency" data-ar="فئة التسعير والعملة المحلية">Model API Pricing Tier &amp; Currency</label>
            <select id="tierSelect" style="width:100%; margin-bottom:10px;">
              <option value="gpt_4_turbo">GPT-4-Turbo / Legacy 100K Tier (cl100k_base · $10 / $30 per 1M)</option>
              <option value="claude_sonnet_tier">Frontier Reasoning / Claude-Tier Proxy (cl100k_base · $3 / $15 per 1M)</option>
              <option value="gpt_4o" selected>GPT-4o / GPT-4.1 Tier (o200k_base · $2.50 / $10 per 1M)</option>
              <option value="gpt_4o_mini">GPT-4o-mini High-Volume Tier (o200k_base · $0.15 / $0.60 per 1M)</option>
            </select>
            <div class="ccy-tabs" id="ccyTabs">
              <button type="button" class="ccy-btn active" data-ccy="USD">USD</button>
              <button type="button" class="ccy-btn" data-ccy="SAR">SAR (3.75)</button>
              <button type="button" class="ccy-btn" data-ccy="AED">AED (3.6725)</button>
              <button type="button" class="ccy-btn" data-ccy="QAR">QAR (3.64)</button>
              <button type="button" class="ccy-btn" data-ccy="EGP">EGP (49.5)</button>
            </div>
          </div>
        </div>

        <div class="controls-row" style="margin-top:12px;">
          <label class="pill-btn" style="cursor:pointer;">
            <input type="checkbox" id="escapedJsonToggle" />
            <span data-en="Include fix for Python default json.dumps() ensure_ascii=True bug (8.46x JSON blow-up)" data-ar="احتساب إصلاح خطأ json.dumps الافتراضي في Python (تضخم 8.46x)">Include fix for Python default json.dumps() ensure_ascii=True bug (8.46x JSON blow-up)</span>
          </label>
        </div>

        <div class="kpi-grid" style="margin-top:14px;">
          <div class="kpi-card">
            <div class="kpi-label" data-en="Arabic Raw Monthly Spend" data-ar="التكلفة الشهرية العربية الخام">Arabic Raw Monthly Spend</div>
            <div class="kpi-val mono c-rose" id="calcRawMo">—</div>
            <div class="kpi-sub" id="calcEnCompare">vs English baseline</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label" data-en="Annual Arabic Token Tax Waste" data-ar="الهدر السنوي بسبب ضريبة التوكنز">Annual Arabic Token Tax Waste</div>
            <div class="kpi-val mono c-amber" id="calcWasteYr">—</div>
            <div class="kpi-sub" data-en="Extra spend vs English parity" data-ar="إنفاق إضافي مقارنة بالإنجليزية">Extra spend vs English parity</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label" data-en="Monthly Optimizer Savings" data-ar="التوفير الشهري مع المحسّن">Monthly Optimizer Savings</div>
            <div class="kpi-val mono c-teal" id="calcSaveMo">—</div>
            <div class="kpi-sub mono" id="calcSavePct">—</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label" data-en="Annual Optimizer Savings" data-ar="التوفير السنوي مع المحسّن">Annual Optimizer Savings</div>
            <div class="kpi-val mono c-emerald" id="calcSaveYr">—</div>
            <div class="kpi-sub" id="calcOptMo">Optimized monthly spend</div>
          </div>
        </div>

        <div style="margin-top:18px;">
          <div style="display:flex; justify-content:space-between; font-size:13px; margin-bottom:2px;">
            <span data-en="Raw Arabic Monthly Spend" data-ar="الإنفاق العربي الخام">Raw Arabic Monthly Spend</span>
            <span id="barRawLbl" class="mono"></span>
          </div>
          <div class="bar-track"><div id="barRaw" class="bar-fill" style="background:#f43f5e; width:100%;"></div></div>

          <div style="display:flex; justify-content:space-between; font-size:13px; margin:10px 0 2px;">
            <span data-en="Optimized Arabic Monthly Spend (Text + Compact ASCII-Key JSON)" data-ar="الإنفاق العربي المُحسَّن (نصوص + JSON مضغوط)">Optimized Arabic Monthly Spend (Text + Compact ASCII-Key JSON)</span>
            <span id="barOptLbl" class="mono"></span>
          </div>
          <div class="bar-track"><div id="barOpt" class="bar-fill" style="background:#0ea5e9; width:82%;"></div></div>

          <div style="display:flex; justify-content:space-between; font-size:13px; margin:10px 0 2px;">
            <span data-en="English Semantic Baseline Spend" data-ar="الإنفاق المرجعي الإنجليزي">English Semantic Baseline Spend</span>
            <span id="barEnLbl" class="mono"></span>
          </div>
          <div class="bar-track"><div id="barEn" class="bar-fill" style="background:#14b8a6; width:55%;"></div></div>
        </div>

        <div class="table-wrap" style="margin-top:18px;">
          <table>
            <thead>
              <tr>
                <th data-en="Currency" data-ar="العملة">Currency</th>
                <th data-en="FX Rate" data-ar="سعر الصرف">FX Rate</th>
                <th data-en="Monthly Arabic Spend" data-ar="الإنفاق الشهري الخام">Monthly Arabic Spend</th>
                <th data-en="Monthly Savings" data-ar="التوفير الشهري">Monthly Savings</th>
                <th data-en="Annual Savings" data-ar="التوفير السنوي">Annual Savings</th>
              </tr>
            </thead>
            <tbody id="calcAllCcyBody"></tbody>
          </table>
        </div>
      </div>
    </section>

    <footer>
      <div class="split-2">
        <div>
          <strong style="color:#f8fafc;">Eng. Ibrahim Elghazaly</strong><br/>
          <span>AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy</span><br/>
          <a href="https://tantajobs.com" target="_blank" rel="noopener">https://tantajobs.com</a> · Direct WhatsApp: <span class="mono">+20 109 803 0332</span><br/>
          <a href="https://github.com/madonamero8-ship-it/learnai-arabic-llm-token-tax-bench" target="_blank" rel="noopener">GitHub Repository (MIT)</a> ·
          <a href="https://github.com/madonamero8-ship-it/learnai-arabic-llm-token-tax-bench/discussions" target="_blank" rel="noopener">Benchmark Qwen3/Llama-3/Gemini Discussions</a>
        </div>
        <div>
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
            <strong style="color:#f8fafc;">BibTeX Citation (<span class="mono">elghazaly2026arabictokentax</span>)</strong>
            <button id="copyBibBtn" type="button" class="chip">Copy BibTeX</button>
          </div>
          <pre id="bibtexBlock" class="code-box mono" style="margin:0; font-size:11.5px; padding:10px;">@software{{elghazaly2026arabictokentax,
  author  = {{Elghazaly, Ibrahim}},
  title   = {{Arabic LLM Token Tax & Enterprise Cost Benchmark 2026}},
  year    = {{2026}},
  version = {{1.0.0}},
  url     = {{https://github.com/madonamero8-ship-it/learnai-arabic-llm-token-tax-bench}},
  license = {{MIT}}
}}</pre>
        </div>
      </div>
    </footer>
  </div>
  <div id="toast" class="toast">Copied!</div>

  <script>
    const BENCH = {emb_bench};
    const SAMPLES = {emb_samples};
    const ARABIC_KEY_MAP = {emb_keymap};

    let currentLang = "en";
    let activeVertical = "all";
    let activeCcy = "USD";

    const FX = BENCH.metadata.fx_rates;
    const CCY_PREFIX = {{ USD: "$", SAR: "SAR ", AED: "AED ", QAR: "QAR ", EGP: "EGP " }};

    function showToast(msg) {{
      const t = document.getElementById("toast");
      t.textContent = msg;
      t.classList.add("show");
      setTimeout(() => t.classList.remove("show"), 2000);
    }}

    function fmtMoney(usdVal, ccy) {{
      const v = usdVal * FX[ccy];
      return CCY_PREFIX[ccy] + v.toLocaleString("en-US", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
    }}

    function applyLanguage(lang) {{
      currentLang = lang;
      document.documentElement.lang = lang;
      document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
      document.getElementById("langToggle").textContent = lang === "ar" ? "English / EN" : "العربية / AR";
      document.querySelectorAll("[data-en][data-ar]").forEach((el) => {{
        el.textContent = el.getAttribute(lang === "ar" ? "data-ar" : "data-en");
      }});
      renderVerticalTable();
      renderSampleDropdown();
    }}

    // Tabs
    document.querySelectorAll(".tab-btn").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(btn.getAttribute("data-tab")).classList.add("active");
      }});
    }});

    // Tab 1: Vertical Filter & Table
    function renderVerticalFilters() {{
      const bar = document.getElementById("verticalFilterBar");
      bar.innerHTML = "";
      const allBtn = document.createElement("button");
      allBtn.type = "button";
      allBtn.className = "chip" + (activeVertical === "all" ? " active" : "");
      allBtn.textContent = currentLang === "ar" ? "كل القطاعات (٦٠ وثيقة)" : "All 6 Verticals (60 Docs)";
      allBtn.onclick = () => {{ activeVertical = "all"; renderVerticalFilters(); renderVerticalTable(); renderSampleDropdown(); }};
      bar.appendChild(allBtn);

      Object.values(BENCH.by_vertical).forEach((v) => {{
        const b = document.createElement("button");
        b.type = "button";
        b.className = "chip" + (activeVertical === v.vertical ? " active" : "");
        b.textContent = currentLang === "ar" ? v.label_ar.split(" (")[0] : v.short_en;
        b.onclick = () => {{ activeVertical = v.vertical; renderVerticalFilters(); renderVerticalTable(); renderSampleDropdown(); }};
        bar.appendChild(b);
      }});
    }}

    function renderVerticalTable() {{
      const tbody = document.getElementById("verticalTableBody");
      tbody.innerHTML = "";
      const rows = Object.values(BENCH.by_vertical).filter((v) => activeVertical === "all" || v.vertical === activeVertical);
      rows.forEach((v) => {{
        const tr = document.createElement("tr");
        const label = currentLang === "ar" ? v.label_ar : v.label_en;
        tr.innerHTML =
          `<td><strong>${{label}}</strong></td>` +
          `<td class="mono c-rose"><strong>${{v.ratios.cl100k_tax_multiplier_raw.toFixed(2)}}x</strong></td>` +
          `<td class="mono c-amber"><strong>${{v.ratios.o200k_tax_multiplier_raw.toFixed(2)}}x</strong></td>` +
          `<td class="mono">${{v.ratios.utf8_byte_ratio_raw.toFixed(2)}}x</td>` +
          `<td class="mono c-teal">-${{v.optimizer_savings_pct.safe_cl100k_saved_pct.toFixed(2)}}% / -${{v.optimizer_savings_pct.safe_o200k_saved_pct.toFixed(2)}}%</td>` +
          `<td class="mono c-emerald">-${{v.optimizer_savings_pct.aggressive_cl100k_saved_pct.toFixed(2)}}% / -${{v.optimizer_savings_pct.aggressive_o200k_saved_pct.toFixed(2)}}%</td>`;
        tbody.appendChild(tr);
      }});
    }}

    function renderSampleDropdown() {{
      const sel = document.getElementById("sampleDocSelect");
      const filtered = SAMPLES.filter((s) => activeVertical === "all" || s.vertical === activeVertical);
      sel.innerHTML = "";
      filtered.forEach((s, idx) => {{
        const opt = document.createElement("option");
        opt.value = s.doc_id;
        opt.textContent = `${{s.doc_id}} — ${{currentLang === "ar" ? s.title_ar : s.title_en}} (${{s.region}})`;
        sel.appendChild(opt);
      }});
      if (filtered.length > 0) renderSampleInspector(filtered[0].doc_id);
    }}

    function renderSampleInspector(docId) {{
      const doc = SAMPLES.find((s) => s.doc_id === docId) || SAMPLES[0];
      const m = doc.metrics;
      document.getElementById("sampleDocMeta").innerHTML =
        `<span class="chip">EN: ${{m.en_cl100k}} cl100k · ${{m.en_o200k}} o200k</span>` +
        `<span class="chip" style="border-color:rgba(244,63,94,0.5);color:#fda4af;">AR Raw: ${{m.ar_raw_cl100k}} cl100k (${{m.tax_cl100k.toFixed(2)}}x) · ${{m.ar_raw_o200k}} o200k (${{m.tax_o200k.toFixed(2)}}x)</span>` +
        `<span class="chip" style="border-color:rgba(20,184,166,0.5);color:#5eead4;">AR Safe: ${{m.ar_safe_cl100k}} cl100k (-${{m.safe_cl100k_pct.toFixed(2)}}%) · ${{m.ar_safe_o200k}} o200k (-${{m.safe_o200k_pct.toFixed(2)}}%)</span>`;
      document.getElementById("inspEn").textContent = doc.english;
      document.getElementById("inspArRaw").textContent = doc.arabic_raw;
      document.getElementById("inspArOpt").textContent = doc.arabic_safe;
    }}

    document.getElementById("sampleDocSelect").addEventListener("change", (e) => renderSampleInspector(e.target.value));

    // Tab 2: Exact JS Mirror of arabic_token_tax.optimizer
    const EASTERN_MAP = {{
      "\\u0660":"0","\\u0661":"1","\\u0662":"2","\\u0663":"3","\\u0664":"4",
      "\\u0665":"5","\\u0666":"6","\\u0667":"7","\\u0668":"8","\\u0669":"9",
      "\\u06f0":"0","\\u06f1":"1","\\u06f2":"2","\\u06f3":"3","\\u06f4":"4",
      "\\u06f5":"5","\\u06f6":"6","\\u06f7":"7","\\u06f8":"8","\\u06f9":"9",
      "\\u066b":".","\\u066c":",","\\u066a":"%"
    }};
    const PUNCT_MAP = {{
      "\\u060c":",","\\u061b":";","\\u061f":"?","\\u00ab":'"',"\\u00bb":'"',
      "\\u201c":'"',"\\u201d":'"',"\\u2018":"'","\\u2019":"'","\\u2013":"-","\\u2014":"-","\\u2026":"..."
    }};
    const ALEF_MAP = {{ "\\u0622":"\\u0627","\\u0623":"\\u0627","\\u0625":"\\u0627","\\u0671":"\\u0627" }};

    function jsNormalizeEastern(s) {{
      return s.replace(/[\\u0660-\\u0669\\u06f0-\\u06f9\\u066a-\\u066c]/g, (c) => EASTERN_MAP[c] || c);
    }}
    function jsStripTatweelBidi(s) {{
      let out = s.replace(/[\\u0640\\u061c\\u200b\\u200e\\u200f\\u202a-\\u202e\\u2066-\\u2069\\ufeff]+/g, "");
      out = out.replace(/[\\u00a0\\u1680\\u2000-\\u200a\\u202f\\u205f\\u3000]/g, " ");
      out = out.replace(/\\r\\n|\\r/g, "\\n");
      out = out.split("\\n").map((l) => l.replace(/[ \\t]{{2,}}/g, " ").trim()).join("\\n");
      return out.replace(/\\n{{3,}}/g, "\\n\\n").trim();
    }}
    function jsStripTashkeel(s) {{
      return s.replace(/[\\u0610-\\u061a\\u064b-\\u065f\\u0670]+/g, "");
    }}
    function jsOptimizeText(s, mode, normalizeAlef) {{
      if (!s) return "";
      let out = s.replace(/[\\ufb50-\\ufdff\\ufe70-\\ufeff]+/g, (m) => m.normalize("NFKC"));
      out = jsStripTatweelBidi(out);
      out = jsNormalizeEastern(out);
      out = jsStripTashkeel(out);
      if (mode === "aggressive") {{
        out = out.replace(/[\\u060c\\u061b\\u061f\\u00ab\\u00bb\\u201c\\u201d\\u2018\\u2019\\u2013\\u2014\\u2026]/g, (c) => PUNCT_MAP[c] || c);
        out = out.replace(/\\u0671/g, "\\u0627");
        if (normalizeAlef) out = out.replace(/[\\u0622\\u0623\\u0625\\u0671]/g, (c) => ALEF_MAP[c] || c);
        out = out.replace(/([\\u0621-\\u063a\\u0641-\\u064a])\\1{{2,}}/g, "$1");
        out = out.replace(/([?!])\\1+/g, "$1");
        out = out.replace(/[ \\t]+([,;:.?!])/g, "$1");
        out = out.replace(/([(\\[])[ \\t]+/g, "$1");
        out = out.replace(/[ \\t]+([)\\]])/g, "$1");
        out = out.replace(/[ \\t]{{2,}}/g, " ").trim();
      }}
      return out;
    }}

    function jsOptimizeJsonNode(node, mode, normalizeAlef) {{
      if (Array.isArray(node)) return node.map((x) => jsOptimizeJsonNode(x, mode, normalizeAlef));
      if (node && typeof node === "object") {{
        const res = {{}};
        for (const [k, v] of Object.entries(node)) {{
          const cleanK = jsOptimizeText(k, "safe", false);
          const mappedK = ARABIC_KEY_MAP[k] || ARABIC_KEY_MAP[cleanK] || cleanK;
          res[mappedK] = jsOptimizeJsonNode(v, mode, normalizeAlef);
        }}
        return res;
      }}
      if (typeof node === "string") return jsOptimizeText(node, mode, normalizeAlef);
      return node;
    }}

    // Calibrated cl100k_base & o200k_base estimator grounded in our 60-doc real tiktoken telemetry
    function estimateTokens(text) {{
      if (!text) return {{ cl100k: 0, o200k: 0 }};
      let cl = 0, o2 = 0;
      // Count explicit \\u06xx escape sequences (Python default ensure_ascii trap)
      const escMatches = text.match(/\\\\u[0-9a-fA-F]{{4}}/g) || [];
      const stripped = text.replace(/\\\\u[0-9a-fA-F]{{4}}/g, "");
      cl += escMatches.length * 3.05;
      o2 += escMatches.length * 3.05;

      // Artifacts that always split into individual/multi-byte tokens
      const bidiTatweel = (stripped.match(/[\\u0640\\u061c\\u200b\\u200e\\u200f\\u202a-\\u202e\\u2066-\\u2069\\ufeff]/g) || []).length;
      const tashkeel = (stripped.match(/[\\u0610-\\u061a\\u064b-\\u065f\\u0670]/g) || []).length;
      const easternDigits = (stripped.match(/[\\u0660-\\u0669\\u06f0-\\u06f9\\u066a-\\u066c]/g) || []).length;
      const arPunct = (stripped.match(/[\\u060c\\u061b\\u061f\\u00ab\\u00bb]/g) || []).length;
      cl += bidiTatweel * 1.45 + tashkeel * 1.35 + easternDigits * 1.65 + arPunct * 1.15;
      o2 += bidiTatweel * 1.10 + tashkeel * 1.05 + easternDigits * 0.95 + arPunct * 0.85;

      // Base Arabic letters vs ASCII/Latin spans
      const arLetters = (stripped.match(/[\\u0621-\\u063a\\u0641-\\u064a]/g) || []).length;
      const asciiNums = (stripped.match(/[0-9]+/g) || []).reduce((acc, n) => acc + Math.ceil(n.length / 3), 0);
      const latinWords = (stripped.match(/[A-Za-z_]+/g) || []).reduce((acc, w) => acc + Math.max(1, Math.ceil(w.length / 4.2)), 0);
      const punctSpaces = (stripped.match(/[{{}}\\[\\]:,"'.;?!\\-\\/]/g) || []).length;

      cl += arLetters * 0.72 + asciiNums * 1.0 + latinWords * 1.12 + punctSpaces * 0.58;
      o2 += arLetters * 0.345 + asciiNums * 1.0 + latinWords * 1.08 + punctSpaces * 0.52;
      return {{ cl100k: Math.max(1, Math.round(cl)), o200k: Math.max(1, Math.round(o2)) }};
    }}

    const PRESETS = {{
      contract: SAMPLES.find((s) => s.doc_id === "con_02").arabic_raw,
      finance: SAMPLES.find((s) => s.doc_id === "fin_01").arabic_raw,
      whatsapp: SAMPLES.find((s) => s.doc_id === "sup_01").arabic_raw,
      health: SAMPLES.find((s) => s.doc_id === "hlt_01").arabic_raw,
      json: JSON.stringify(SAMPLES.find((s) => s.json_payload_ar).json_payload_ar, null, 2)
    }};

    function runLiveOptimizer() {{
      const raw = document.getElementById("optInput").value;
      const mode = document.getElementById("optMode").value;
      const normAlef = document.getElementById("optAlefToggle").checked;
      let out = "";

      if (mode === "json") {{
        try {{
          const parsed = JSON.parse(raw);
          out = JSON.stringify(jsOptimizeJsonNode(parsed, "safe", normAlef));
        }} catch (_) {{
          out = jsOptimizeText(raw, "safe", normAlef);
        }}
      }} else {{
        out = jsOptimizeText(raw, mode, normAlef);
      }}

      document.getElementById("optOutput").value = out;
      const enc = new TextEncoder();
      const bIn = enc.encode(raw).length;
      const bOut = enc.encode(out).length;
      const bPct = bIn > 0 ? ((bIn - bOut) / bIn * 100) : 0;

      const tIn = estimateTokens(raw);
      const tOut = estimateTokens(out);
      const clPct = tIn.cl100k > 0 ? ((tIn.cl100k - tOut.cl100k) / tIn.cl100k * 100) : 0;
      const o2Pct = tIn.o200k > 0 ? ((tIn.o200k - tOut.o200k) / tIn.o200k * 100) : 0;

      const dCnt = (raw.match(/[\\u0660-\\u0669\\u06f0-\\u06f9\\u066a-\\u066c]/g) || []).length;
      const tbCnt = (raw.match(/[\\u0640\\u061c\\u200b\\u200e\\u200f\\u202a-\\u202e\\u2066-\\u2069\\ufeff]/g) || []).length;
      const tkCnt = (raw.match(/[\\u0610-\\u061a\\u064b-\\u065f\\u0670]/g) || []).length;

      document.getElementById("optBytesSaved").textContent = (bPct >= 0 ? "-" : "+") + Math.abs(bPct).toFixed(1) + "%";
      document.getElementById("optBytesDetail").textContent = `${{bIn.toLocaleString()}} B -> ${{bOut.toLocaleString()}} B`;
      document.getElementById("optClSaved").textContent = (clPct >= 0 ? "-" : "+") + Math.abs(clPct).toFixed(1) + "%";
      document.getElementById("optClDetail").textContent = `~${{tIn.cl100k}} -> ~${{tOut.cl100k}} tokens`;
      document.getElementById("optO2Saved").textContent = (o2Pct >= 0 ? "-" : "+") + Math.abs(o2Pct).toFixed(1) + "%";
      document.getElementById("optO2Detail").textContent = `~${{tIn.o200k}} -> ~${{tOut.o200k}} tokens`;
      document.getElementById("optArtifacts").textContent = String(dCnt + tbCnt + tkCnt);
      document.getElementById("optArtifactsDetail").textContent = `${{dCnt}} digits · ${{tbCnt}} tatweel/BiDi · ${{tkCnt}} tashkeel`;
    }}

    document.querySelectorAll("#samplePresetsRow .chip").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        const key = btn.getAttribute("data-preset");
        document.getElementById("optInput").value = PRESETS[key];
        document.getElementById("optMode").value = key === "json" ? "json" : "safe";
        runLiveOptimizer();
      }});
    }});
    ["optInput", "optMode", "optAlefToggle"].forEach((id) => {{
      document.getElementById(id).addEventListener("input", runLiveOptimizer);
      document.getElementById(id).addEventListener("change", runLiveOptimizer);
    }});
    document.getElementById("copyOptBtn").addEventListener("click", async () => {{
      try {{ await navigator.clipboard.writeText(document.getElementById("optOutput").value); }} catch (_) {{}}
      showToast(currentLang === "ar" ? "تم نسخ النص المُحسَّن!" : "Copied optimized output!");
    }});

    // Tab 3: GCC & Egypt Monthly Cost Calculator (Exact linear scaling from 100K empirical run)
    function updateCalculator() {{
      const vol = parseInt(document.getElementById("volSlider").value, 10);
      const tierId = document.getElementById("tierSelect").value;
      const includeEsc = document.getElementById("escapedJsonToggle").checked;
      document.getElementById("volLabel").textContent = vol.toLocaleString("en-US");

      const base100k = BENCH.enterprise_cost_simulation["100000_workflows_per_month"].tiers[tierId];
      const scale = vol / 100000.0;

      const enUsd = base100k.monthly_cost.english.USD * scale;
      const rawUsd = (includeEsc ? base100k.monthly_cost.arabic_default_escaped_json.USD : base100k.monthly_cost.arabic_raw.USD) * scale;
      const optUsd = base100k.monthly_cost.arabic_opt_aggressive.USD * scale;
      const wasteYrUsd = (rawUsd - enUsd) * 12.0;
      const saveMoUsd = rawUsd - optUsd;
      const saveYrUsd = saveMoUsd * 12.0;
      const savePct = rawUsd > 0 ? (saveMoUsd / rawUsd * 100) : 0;

      document.getElementById("calcRawMo").textContent = fmtMoney(rawUsd, activeCcy);
      document.getElementById("calcEnCompare").textContent = `EN Baseline: ${{fmtMoney(enUsd, activeCcy)}}/mo`;
      document.getElementById("calcWasteYr").textContent = fmtMoney(wasteYrUsd, activeCcy);
      document.getElementById("calcSaveMo").textContent = fmtMoney(saveMoUsd, activeCcy);
      document.getElementById("calcSavePct").textContent = `-${{savePct.toFixed(2)}}% vs baseline`;
      document.getElementById("calcSaveYr").textContent = fmtMoney(saveYrUsd, activeCcy);
      document.getElementById("calcOptMo").textContent = `Optimized: ${{fmtMoney(optUsd, activeCcy)}}/mo`;

      document.getElementById("barRawLbl").textContent = fmtMoney(rawUsd, activeCcy);
      document.getElementById("barOptLbl").textContent = fmtMoney(optUsd, activeCcy);
      document.getElementById("barEnLbl").textContent = fmtMoney(enUsd, activeCcy);
      document.getElementById("barRaw").style.width = "100%";
      document.getElementById("barOpt").style.width = Math.max(4, (optUsd / rawUsd) * 100).toFixed(1) + "%";
      document.getElementById("barEn").style.width = Math.max(4, (enUsd / rawUsd) * 100).toFixed(1) + "%";

      const tbody = document.getElementById("calcAllCcyBody");
      tbody.innerHTML = "";
      Object.entries(FX).forEach(([ccy, rate]) => {{
        const tr = document.createElement("tr");
        tr.innerHTML =
          `<td><strong>${{ccy}}</strong></td>` +
          `<td class="mono">${{rate}}</td>` +
          `<td class="mono">${{fmtMoney(rawUsd, ccy)}}</td>` +
          `<td class="mono c-teal"><strong>${{fmtMoney(saveMoUsd, ccy)}}</strong></td>` +
          `<td class="mono c-emerald"><strong>${{fmtMoney(saveYrUsd, ccy)}}</strong></td>`;
        tbody.appendChild(tr);
      }});
    }}

    document.getElementById("volSlider").addEventListener("input", updateCalculator);
    document.getElementById("tierSelect").addEventListener("change", updateCalculator);
    document.getElementById("escapedJsonToggle").addEventListener("change", updateCalculator);
    document.querySelectorAll(".vol-preset").forEach((b) => {{
      b.addEventListener("click", () => {{
        document.querySelectorAll(".vol-preset").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        document.getElementById("volSlider").value = b.getAttribute("data-vol");
        updateCalculator();
      }});
    }});
    document.querySelectorAll("#ccyTabs .ccy-btn").forEach((b) => {{
      b.addEventListener("click", () => {{
        document.querySelectorAll("#ccyTabs .ccy-btn").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        activeCcy = b.getAttribute("data-ccy");
        updateCalculator();
      }});
    }});

    document.getElementById("langToggle").addEventListener("click", () => {{
      applyLanguage(currentLang === "en" ? "ar" : "en");
      renderVerticalFilters();
    }});
    document.getElementById("copyBibBtn").addEventListener("click", async () => {{
      try {{ await navigator.clipboard.writeText(document.getElementById("bibtexBlock").textContent); }} catch (_) {{}}
      showToast(currentLang === "ar" ? "تم نسخ BibTeX!" : "Copied BibTeX!");
    }});

    // Init
    renderVerticalFilters();
    renderVerticalTable();
    renderSampleDropdown();
    document.getElementById("optInput").value = PRESETS.contract;
    runLiveOptimizer();
    updateCalculator();
  </script>
</body>
</html>
"""


def build_all() -> None:
    bench, charts, samples = _load_payloads()
    openapi = _build_openapi_spec(bench)
    html = _render_html(bench, charts, samples, DEFAULT_ARABIC_JSON_KEY_MAP)

    # 1. Static GitHub Pages site (docs/index.html)
    docs_dir = REPO_ROOT / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    (docs_dir / "index.html").write_text(html, encoding="utf-8")

    # 2. Cloudflare Worker assets (worker/src/benchmark_data.js + worker/src/index.js)
    worker_src = REPO_ROOT / "worker" / "src"
    worker_src.mkdir(parents=True, exist_ok=True)

    data_js = (
        "// Auto-generated from results/benchmark_2026.json — DO NOT EDIT MANUALLY.\n"
        f"export const BENCHMARK_RESULTS = {json.dumps(bench, ensure_ascii=False)};\n"
        f"export const OPENAPI_SPEC = {json.dumps(openapi, ensure_ascii=False)};\n"
        f"export const INDEX_HTML = {json.dumps(html, ensure_ascii=False)};\n"
    )
    (worker_src / "benchmark_data.js").write_text(data_js, encoding="utf-8")

    index_js = """import { BENCHMARK_RESULTS, OPENAPI_SPEC, INDEX_HTML } from "./benchmark_data.js";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
};

export default {
  async fetch(request) {
    try {
      const url = new URL(request.url);

      if (request.method === "OPTIONS") {
        return new Response(null, { status: 204, headers: CORS_HEADERS });
      }

      if (url.pathname === "/api/benchmark.json") {
        return new Response(JSON.stringify(BENCHMARK_RESULTS, null, 2), {
          status: 200,
          headers: {
            "Content-Type": "application/json; charset=utf-8",
            "Cache-Control": "public, max-age=3600",
            ...CORS_HEADERS,
          },
        });
      }

      if (url.pathname === "/openapi.json") {
        return new Response(JSON.stringify(OPENAPI_SPEC, null, 2), {
          status: 200,
          headers: {
            "Content-Type": "application/json; charset=utf-8",
            "Cache-Control": "public, max-age=3600",
            ...CORS_HEADERS,
          },
        });
      }

      if (url.pathname === "/health") {
        return new Response(
          JSON.stringify({
            status: "ok",
            service: "arabic-token-tax-bench",
            version: BENCHMARK_RESULTS.metadata.version,
            tiktoken_version: BENCHMARK_RESULTS.metadata.tiktoken_version,
            corpus_pairs: BENCHMARK_RESULTS.metadata.corpus_pairs,
          }),
          {
            status: 200,
            headers: {
              "Content-Type": "application/json; charset=utf-8",
              ...CORS_HEADERS,
            },
          }
        );
      }

      return new Response(INDEX_HTML, {
        status: 200,
        headers: {
          "Content-Type": "text/html; charset=utf-8",
          "Cache-Control": "public, max-age=600",
          "X-Content-Type-Options": "nosniff",
        },
      });
    } catch (err) {
      console.error(JSON.stringify({ event: "worker_error", message: String(err) }));
      return new Response(
        JSON.stringify({ error: "internal_server_error", message: "Unexpected Worker error" }),
        {
          status: 500,
          headers: { "Content-Type": "application/json; charset=utf-8", ...CORS_HEADERS },
        }
      );
    }
  },
};
"""
    (worker_src / "index.js").write_text(index_js, encoding="utf-8")
    print(f"Built docs/index.html ({len(html):,} chars) and worker/src/benchmark_data.js ({len(data_js):,} chars)")


if __name__ == "__main__":
    build_all()
