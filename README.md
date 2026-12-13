# Arabic LLM Token Tax & Enterprise Cost Benchmark 2026

[![CI](https://github.com/madonamero8-ship-it/learnai-arabic-llm-token-tax-bench/actions/workflows/ci.yml/badge.svg)](https://github.com/madonamero8-ship-it/learnai-arabic-llm-token-tax-bench/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-0D9488.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-0B1F3A.svg)](pyproject.toml)
[![Zero Runtime Dependencies](https://img.shields.io/badge/Optimizer-Zero%20Dependencies-0284C7.svg)](src/arabic_token_tax/optimizer.py)
[![Live Calculator](https://img.shields.io/badge/Live%20Calculator-Cloudflare%20Workers-F38020.svg)](https://arabic-token-tax-bench.madonamero8.workers.dev)

**100% empirically measured with official OpenAI `tiktoken` (`v0.14.0`) across 60 paired English/Arabic enterprise documents and 10 structured ERP/ReAct JSON payloads — accompanied by a zero-dependency Python production optimizer and an interactive GCC/Egypt FinOps cost calculator.**

- **Live Interactive Calculator & Optimizer:** https://arabic-token-tax-bench.madonamero8.workers.dev
- **GitHub Pages Dashboard:** https://madonamero8-ship-it.github.io/learnai-arabic-llm-token-tax-bench/
- **Public JSON Benchmark API:** https://arabic-token-tax-bench.madonamero8.workers.dev/api/benchmark.json
- **OpenAPI 3.1 Spec (Agent-Ready):** https://arabic-token-tax-bench.madonamero8.workers.dev/openapi.json

---

## Executive Summary: Why MENA Enterprises Quietly Overpay for Every Arabic Prompt

Every time a Saudi, UAE, Qatari, or Egyptian enterprise feeds Arabic financial filings, legal contracts, WhatsApp CRM tickets, NPHIES healthcare claims, or SAP/ZATCA JSON payloads into a Western BPE tokenizer, it pays a structural **Arabic Token Tax** — inflating API bills, shrinking effective context windows, and increasing Time-To-First-Token (TTFT) latency.

Measuring **60 semantically aligned EN/AR enterprise documents** (6 GCC/MENA verticals × 10 paired documents) + **10 structured ERP/ReAct tool JSON payloads** using official OpenAI **`tiktoken` (`cl100k_base` & `o200k_base`)** reveals four concrete production realities:

1. **The Raw Prose Token Tax:** Across all 60 paired enterprise documents, raw Arabic consumes **3.40×** as many tokens as semantically identical English on `cl100k_base` (`17,248` vs. `5,079` tokens; up to **4.84×** on individual legal clauses) and **1.66×** on modern `o200k_base` (`8,297` vs. `5,006` tokens; up to **2.34×**). Even on GPT-4o / GPT-4.1, Arabic still shrinks a 128K context window from **1,534** English documents down to **925** Arabic documents (`-39.7%` capacity; `-70.6%` on `cl100k_base`).
2. **Instant Zero-Dependency Prose Savings (`-13.33%` to `-25.07%`):** Real MENA documents exported from Word, PDF, Tadawul, and WhatsApp carry Eastern Arabic-Indic digits (`٠-٩`), tatweel/kashida justification (`ـ`), invisible BiDi control marks (`U+200E/F`, `U+2066-9`), and optional diacritics. Our pure-stdlib `optimize_arabic_for_llm()` cuts **`-13.33%`** (`cl100k_base`) / **`-12.99%`** (`o200k_base`) in `safe` mode and **`-13.51%`** / **`-13.11%`** in `aggressive` mode overall — peaking at **`-21.71%` (`cl100k`) / `-25.07%` (`o200k`)** on Arabic Commercial Contracts.
3. **The `8.46×` Python `json.dumps` Escape Trap in ReAct Agents:** Passing Arabic ERP/CRM tool payloads through Python's default `json.dumps(obj, indent=2)` (`ensure_ascii=True`) turns every Arabic letter into `\u06xx`, exploding token counts to **8.41×** (`cl100k_base`) and **8.46×** (`o200k_base`) vs. compact English JSON! Our `dumps_compact_json()` (ASCII key mapping + `ensure_ascii=False` + compact separators) slashes JSON tokens by **`-54.99%` (`cl100k`) / `-45.74%` (`o200k`)** vs. pretty UTF-8 Arabic JSON — and **`-81.55%` / `-85.96%`** vs. Python's default escaped JSON.
4. **Empirical Discovery — The `o200k_base` Alef-Hamza Normalization Trap:** Traditional Arabic NLP pipelines blindly normalize `أ / إ / آ -> ا`. Our real `tiktoken` ablation proves that while Alef stripping saves a tiny extra `0.65%` on legacy `cl100k_base` (`-14.16%` vs. `-13.51%`), **it actively HURTS `o200k_base`** (`-12.27%` vs. `-13.11%`, adding `+70` tokens across 60 docs!) because `o200k_base` learned multi-character BPE merges for correctly hamza-spelled words (`إلى`, `أن`, `أو`). Our optimizer preserves Hamza by default (`normalize_alef=False`) and lets you opt in explicitly for `cl100k_base` or lexical search.

---

## 1. Visual Benchmark Results (100% Generated from `results/benchmark_2026.json`)

### Token Tax Multiplier Across 6 MENA Enterprise Verticals
![Arabic LLM Token Tax by Vertical](charts/token_tax_by_vertical.svg)

### Zero-Dependency Optimizer Savings Across Prose Verticals & ReAct JSON Payloads
![Arabic Token Optimizer Savings Breakdown](charts/optimizer_savings_breakdown.svg)

### Monthly GCC & Egypt Enterprise Savings at 100K Workflows/Month
![GCC and Egypt Monthly LLM Cost Savings](charts/gcc_monthly_cost_savings.svg)

---

## 2. Exact Empirical Tables (`tiktoken v0.14.0`)

### A. Overall 60-Document Bilingual Corpus

| Metric | English Baseline | Arabic Raw | Arabic Optimized (`safe`) | Arabic Optimized (`aggressive`) |
|---|---:|---:|---:|---:|
| **`cl100k_base` Tokens** | 5,079 | 17,248 (**3.40×**) | 14,948 (**-13.33%**) | 14,917 (**-13.51%**) |
| **`o200k_base` Tokens** | 5,006 | 8,297 (**1.66×**) | 7,219 (**-12.99%**) | 7,209 (**-13.11%**) |
| **UTF-8 Bytes** | 23,325 B | 40,921 B (**1.75×**) | 38,252 B (**-6.52%**) | 38,051 B (**-7.01%**) |
| **`cl100k_base` Tokens / Word** | 1.52 | 4.86 | — | — |
| **`o200k_base` Tokens / Word** | 1.50 | 2.34 | — | — |
| **Docs Fitting in 128K (`cl100k` / `o200k`)** | 1,512 / 1,534 | 445 / 925 | **513 / 1,063** | **514 / 1,065** |

### B. Per-Vertical Empirical Breakdown (10 Paired Docs Each)

| Enterprise Vertical | `cl100k` Tax | `o200k` Tax | Safe Cut (`cl100k`) | Safe Cut (`o200k`) | Agg Cut (`cl100k`) | Agg Cut (`o200k`) |
|---|---:|---:|---:|---:|---:|---:|
| **Financial Disclosures** (Tadawul / DFM / EGX30) | **3.38×** | **1.55×** | -14.20% | -8.70% | -14.29% | -8.89% |
| **Regulatory Compliance** (SDAIA PDPL / DIFC / QDPPL) | **3.75×** | **1.76×** | -8.08% | -11.91% | -8.16% | -11.91% |
| **Commercial Contracts** (MSA / SLA / NDA / Procurement) | **4.10×** | **1.97×** | -21.61% | -24.93% | **-21.71%** | **-25.07%** |
| **Customer Support** (Gulf & Egyptian WhatsApp/CRM) | **3.23×** | **1.61×** | -11.24% | -10.38% | -11.80% | -10.69% |
| **Healthcare Claims** (NPHIES / DHA / Clinical Notes) | **2.82×** | **1.52×** | -12.50% | -10.62% | -12.70% | -10.68% |
| **ERP RAG Chunks** (SAP / ZATCA / HR Policies) | **3.38×** | **1.64×** | -10.77% | -10.88% | -10.85% | -10.88% |

### C. Structured ERP & ReAct Tool JSON Payload Benchmark (10 Payloads)

| Serialization Format | `cl100k_base` Tokens | vs. EN Compact | `o200k_base` Tokens | vs. EN Compact |
|---|---:|---:|---:|---:|
| English Compact JSON (ASCII keys) | 1,057 | 1.00× | 1,051 | 1.00× |
| Arabic Pretty UTF-8 JSON (Arabic keys) | 3,644 | **3.45×** | 2,300 | **2.19×** |
| Python Default `json.dumps` (`ensure_ascii=True`) | 8,891 | **8.41×** | 8,889 | **8.46×** |
| **`dumps_compact_json(..., mode="safe")`** | **1,640** | **1.55×** (**-54.99%** vs. UTF-8 / **-81.55%** vs. Escaped) | **1,248** | **1.19×** (**-45.74%** vs. UTF-8 / **-85.96%** vs. Escaped) |

### D. Multi-Turn Enterprise RAG/Agent Monthly Cost Savings (USD / SAR / AED / QAR / EGP)

Modeled on a transparent 4-turn enterprise workflow (`20` retrieved RAG chunks + `4` ReAct JSON tool observations input, `5` chunks output per workflow) at public API rates (`SAR = 3.75`, `AED = 3.6725`, `QAR = 3.64`, `EGP = 49.5`):

#### 100,000 Workflows / Month (GCC & MENA Enterprise Scale)

| API Tier | AR Raw / Mo | Optimized / Mo | Monthly Savings (USD) | Monthly Savings (SAR) | Monthly Savings (AED) | Monthly Savings (QAR) | Monthly Savings (EGP) | Cost Cut |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **GPT-4-Turbo** (`cl100k`, \$10/\$30) | \$11,519.05 | \$9,357.70 | **\$2,161.35** | SAR 8,105.06 | AED 7,937.56 | QAR 7,867.31 | EGP 106,986.83 | **-18.76%** |
| **Claude-Tier Proxy** (`cl100k`, \$3/\$15) | \$4,318.12 | \$3,553.17 | **\$764.95** | SAR 2,868.58 | AED 2,809.30 | QAR 2,784.44 | EGP 37,865.27 | **-17.71%** |
| **GPT-4o / 4.1** (`o200k`, \$2.50/\$10) | \$1,612.80 | \$1,326.30 | **\$286.50** | SAR 1,074.38 | AED 1,052.17 | QAR 1,042.86 | EGP 14,181.75 | **-17.76%** |
| **GPT-4o-mini** (`o200k`, \$0.15/\$0.60) | \$96.77 | \$79.58 | **\$17.19** | SAR 64.46 | AED 63.13 | QAR 62.57 | EGP 850.90 | **-17.76%** |

> If your Python backend currently leaves `json.dumps()` at its default `ensure_ascii=True`, switching to `dumps_compact_json()` increases monthly savings at 100K workflows/mo to **\$4,260.15/mo (-31.28%)** on GPT-4-Turbo and **\$945.40/mo (-41.62%)** on GPT-4o!

#### 10,000 Workflows / Month (Mid-Market Scale)

| API Tier | EN Baseline | AR Raw | Monthly Token Tax Waste | Monthly Savings (`aggressive`) | Annual Savings (SAR) |
|---|---:|---:|---:|---:|---:|
| **GPT-4-Turbo** (`cl100k`) | \$338.56 | \$1,151.91 | +\$813.35 | **\$216.14** | SAR 9,726.08 |
| **Claude-Tier Proxy** (`cl100k`) | \$126.96 | \$431.81 | +\$304.85 | **\$76.50** | SAR 3,442.30 |
| **GPT-4o / 4.1** (`o200k`) | \$93.94 | \$161.28 | +\$67.34 | **\$28.65** | SAR 1,289.25 |
| **GPT-4o-mini** (`o200k`) | \$5.64 | \$9.68 | +\$4.04 | **\$1.72** | SAR 77.36 |

---

## 3. Zero-Dependency Production Optimizer Quickstart

`src/arabic_token_tax/optimizer.py` uses **only the Python standard library** (`re`, `json`, `unicodedata`). Drop it straight into FastAPI, Django, AWS Lambda, Cloudflare Python Workers, or n8n Python Code nodes with zero external packages:

```python
from arabic_token_tax import (
    optimize_arabic_for_llm,
    dumps_compact_json,
    optimize_arabic_with_stats,
)

# 1. Clean financial filings, legal contracts, WhatsApp tickets & clinical notes
raw_ar = "\u200fالمـــادة ٧: يَضْمَنُ مُقَدِّمُ الخِدْمَةِ إتاحة بنسبة ٩٩٫٩٥٪ خلال ٧٢ ساعة."
clean_safe = optimize_arabic_for_llm(raw_ar, mode="safe")
# -> "المادة 7: يضمن مقدم الخدمة إتاحة بنسبة 99.95% خلال 72 ساعة."

clean_agg = optimize_arabic_for_llm(raw_ar, mode="aggressive")
# Normalizes Arabic punctuation (، ؛ ؟ «») to 1-byte ASCII & collapses elongations
# while preserving Hamza by default for o200k_base BPE merge efficiency!

# 2. Compress ERP / ReAct agent JSON tool payloads (-45.74% to -85.96% tokens!)
erp_payload = {
    "رقم_الفاتورة": "ZAT-٢٠٢٦-٨٨٤١٠",
    "اسم_المورد": "شركة الريـــاض للأتمتة",
    "المبلغ_الإجمالي": "١٣٨٬٠٠٠٫٠٠",
}
compact_json = dumps_compact_json(erp_payload, mode="safe")
# -> '{"invoice_id":"ZAT-2026-88410","vendor_name":"شركة الرياض للأتمتة","total_amount":"138,000.00"}'
```

### CLI Usage & Reproducing the Benchmark

```bash
# Install in editable mode (zero runtime deps for optimizer; add [dev] for tiktoken + pytest)
pip install -e ".[dev]"

# Reproduce exact tiktoken benchmark + regenerate all 3 SVG charts
python -m arabic_token_tax.benchmark --out-dir . --charts

# Pipe text or JSON through the zero-dependency CLI optimizer
echo "المـــادة ١٥ بنسبة ٢٥٪" | arabic-token-optimize --mode safe --stats
echo '{"رقم_الفاتورة":"٢٠٢٦"}' | arabic-token-optimize --json --stats

# Run the full 95-test pytest suite (monotonic token reduction on all 60 docs + invariants)
python -m pytest -v
```

---

## 4. Repository Architecture

```text
learnai-arabic-llm-token-tax-bench/
├── src/arabic_token_tax/
│   ├── optimizer.py          # Zero-dependency production Arabic text & JSON optimizer
│   ├── corpus.py             # 60 paired EN/AR enterprise docs (6 verticals) + 10 JSON payloads
│   ├── benchmark.py          # Real tiktoken (cl100k_base & o200k_base) engine + FinOps model
│   └── charts.py             # Pure-Python SVG chart generator
├── results/
│   ├── benchmark_2026.json   # Complete reproducible empirical JSON telemetry
│   └── summary.md            # Auto-generated Markdown benchmark report
├── charts/
│   ├── token_tax_by_vertical.svg
│   ├── optimizer_savings_breakdown.svg
│   └── gcc_monthly_cost_savings.svg
├── tests/                    # 95 pytest unit, monotonic-reduction, currency & brand tests
├── worker/                   # Live interactive Cloudflare Worker + OpenAPI 3.1 API
├── docs/                     # Static GitHub Pages interactive dashboard
├── CITATION.cff              # Machine-readable academic citation metadata
└── LICENSE                   # MIT License
```

---

## 5. Citation

If you reference this benchmark, corpus, or optimizer in research papers, architecture reviews, or FinOps reports, please cite:

```bibtex
@software{elghazaly2026arabictokentax,
  author       = {Elghazaly, Ibrahim},
  title        = {Arabic LLM Token Tax \& Enterprise Cost Benchmark 2026: Empirical cl100k\_base \& o200k\_base Measurements Across 60 Bilingual Enterprise Documents and a Zero-Dependency Production Optimizer},
  year         = {2026},
  version      = {1.0.0},
  publisher    = {Learn AI Academy},
  url          = {https://github.com/madonamero8-ship-it/learnai-arabic-llm-token-tax-bench},
  license      = {MIT}
}
```

---

## 6. Author & Attribution

**Eng. Ibrahim Elghazaly**
AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy
- Website: https://tantajobs.com
- Direct WhatsApp: `+20 109 803 0332`
- Community Benchmark Discussions: [Benchmark Qwen3, Llama-3, Gemini & Claude Tokenizers against our 60-Doc Corpus](https://github.com/madonamero8-ship-it/learnai-arabic-llm-token-tax-bench/discussions)
