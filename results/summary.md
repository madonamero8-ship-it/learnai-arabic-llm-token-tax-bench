# Arabic LLM Token Tax & Enterprise Cost Benchmark 2026 — Empirical Summary

- **Tokenizer Engine:** Official OpenAI `tiktoken` v`0.14.0` (`cl100k_base` & `o200k_base`)
- **Corpus:** `60` semantically aligned EN/AR enterprise pairs across `6` GCC/MENA verticals + `10` structured ERP/ReAct JSON payloads
- **Author:** Eng. Ibrahim Elghazaly (`AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy | https://tantajobs.com`)

## 1. Headline Empirical Findings (All 60 Paired Documents)

| Metric | English Baseline | Arabic Raw | Arabic Optimized (`safe`) | Arabic Optimized (`aggressive`) |
|---|---:|---:|---:|---:|
| **`cl100k_base` Total Tokens** | 5,079 | 17,248 (**3.40x**) | 14,948 (**-13.33%**) | 14,917 (**-13.51%**) |
| **`o200k_base` Total Tokens** | 5,006 | 8,297 (**1.66x**) | 7,219 (**-12.99%**) | 7,209 (**-13.11%**) |
| **UTF-8 Byte Volume** | 23,325 B | 40,921 B (**1.75x**) | 38,252 B (**-6.52%**) | 38,051 B (**-7.01%**) |
| **`cl100k_base` Tokens / Word** | 1.52 | 4.86 | — | — |
| **`o200k_base` Tokens / Word** | 1.50 | 2.34 | — | — |

### Empirical Discovery: The `o200k_base` Alef-Hamza Normalization Trap
- Forcing Alef-Hamza stripping (`أ/إ/آ -> ا`) slightly helps legacy `cl100k_base` (`-14.16%` vs `-13.51%`), **but HURTS `o200k_base`** (`-12.27%` vs `-13.11%`, adding `+70` tokens!) because `o200k_base` already learned multi-character BPE merges for correctly hamza-spelled Arabic words (`إلى`, `أن`, `أو`). Our optimizer therefore sets `normalize_alef=False` by default.

## 2. Breakdown Across All 6 Enterprise Verticals

| Enterprise Vertical | `cl100k` Tax | `o200k` Tax | Safe Savings (`cl100k`) | Safe Savings (`o200k`) | Agg Savings (`cl100k`) | Agg Savings (`o200k`) |
|---|---:|---:|---:|---:|---:|---:|
| Financial Disclosures (Tadawul / DFM / EGX30) | **3.38x** | **1.55x** | -14.20% | -8.70% | -14.29% | -8.89% |
| Regulatory Compliance (SDAIA PDPL / DIFC / QDPPL) | **3.75x** | **1.76x** | -8.08% | -11.91% | -8.16% | -11.91% |
| Commercial Contracts (MSA / SLA / NDA / Procurement) | **4.10x** | **1.97x** | -21.61% | -24.93% | -21.71% | -25.07% |
| Customer Support (Gulf & Egyptian WhatsApp/CRM) | **3.23x** | **1.61x** | -11.24% | -10.38% | -11.80% | -10.69% |
| Healthcare Claims (NPHIES / DHA / Clinical Notes) | **2.82x** | **1.52x** | -12.50% | -10.62% | -12.70% | -10.68% |
| ERP RAG Chunks & ReAct JSON Payloads (SAP / ZATCA) | **3.38x** | **1.64x** | -10.77% | -10.88% | -10.85% | -10.88% |

## 3. Structured ERP / ReAct Agent JSON Payload Benchmark (10 Payloads)

| JSON Serialization Format | `cl100k_base` Tokens | vs. EN Compact | `o200k_base` Tokens | vs. EN Compact |
|---|---:|---:|---:|---:|
| English Compact JSON (ASCII keys) | 1,057 | 1.00x | 1,051 | 1.00x |
| Arabic Pretty UTF-8 JSON (Arabic keys) | 3,644 | **3.45x** | 2,300 | **2.19x** |
| Python Default `json.dumps` (`ensure_ascii=True`) | 8,891 | **8.41x** | 8,889 | **8.46x** |
| **`dumps_compact_json(..., mode='safe')`** | **1,640** | **1.55x** (-54.99% vs UTF-8 / -81.55% vs Escaped) | **1,248** | **1.19x** (-45.74% vs UTF-8 / -85.96% vs Escaped) |

## 4. Multi-Turn Enterprise RAG/Agent Monthly Cost & Savings (USD / SAR / AED / QAR / EGP)

### 100,000 Workflows / Month (GCC / MENA Enterprise Scale — Combined Text + JSON Optimization)

| API Tier | AR Raw Monthly (USD) | Optimized Monthly (USD) | Monthly Savings (USD) | Monthly Savings (SAR) | Monthly Savings (AED) | Monthly Savings (QAR) | Monthly Savings (EGP) | Cost Cut |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-4-Turbo / Legacy 100K Tier (cl100k_base) | \$11,519.05 | \$9,357.70 | **\$2,161.35** | SAR 8,105.06 | AED 7,937.56 | QAR 7,867.31 | EGP 106,986.83 | **-18.76%** |
| Frontier Reasoning / Claude-Tier Proxy (cl100k_base) | \$4,318.12 | \$3,553.17 | **\$764.95** | SAR 2,868.58 | AED 2,809.30 | QAR 2,784.44 | EGP 37,865.27 | **-17.71%** |
| GPT-4o / GPT-4.1 Tier (o200k_base) | \$1,612.80 | \$1,326.30 | **\$286.50** | SAR 1,074.38 | AED 1,052.17 | QAR 1,042.86 | EGP 14,181.75 | **-17.76%** |
| GPT-4o-mini High-Volume Tier (o200k_base) | \$96.77 | \$79.58 | **\$17.19** | SAR 64.46 | AED 63.13 | QAR 62.57 | EGP 850.90 | **-17.76%** |

### 10,000 Workflows / Month (Mid-Market Enterprise Scale)

| API Tier | EN Baseline (USD) | AR Raw (USD) | Monthly Token Tax Waste (USD) | Monthly Savings (`aggressive`, USD) | Annual Savings (SAR) |
|---|---:|---:|---:|---:|---:|
| GPT-4-Turbo / Legacy 100K Tier (cl100k_base) | \$338.56 | \$1,151.91 | +\$813.35 | **\$216.14** | SAR 9,726.08 |
| Frontier Reasoning / Claude-Tier Proxy (cl100k_base) | \$126.96 | \$431.81 | +\$304.85 | **\$76.50** | SAR 3,442.30 |
| GPT-4o / GPT-4.1 Tier (o200k_base) | \$93.94 | \$161.28 | +\$67.34 | **\$28.65** | SAR 1,289.25 |
| GPT-4o-mini High-Volume Tier (o200k_base) | \$5.64 | \$9.68 | +\$4.04 | **\$1.72** | SAR 77.36 |
