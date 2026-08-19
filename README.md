![CI](https://github.com/realMNohgee/ModelSpend/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![License](https://img.shields.io/badge/license-MIT-blue.svg)
<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-green?style=for-the-badge" alt="version">
  <img src="https://img.shields.io/badge/python-3.10+-blue?style=for-the-badge" alt="python">
  <img src="https://img.shields.io/badge/deps-zero-success?style=for-the-badge" alt="zero dependencies">
  <img src="https://img.shields.io/badge/license-MIT-yellow?style=for-the-badge" alt="license">
</p>

<h1 align="center">💰 ModelSpend</h1>
<h3 align="center">LLM Cost Tracker & Budget Forecaster</h3>

<p align="center">
  <i>Track every token. Set budgets. Forecast spending.<br>
  Know exactly how much you're burning on AI.</i>
</p>

---

## ✨ Know Your Burn Rate

You're using 5 different models across 3 providers. OpenAI bills you one way, Anthropic another, DeepSeek another. What are you actually spending?

ModelSpend gives you a clean dashboard with per-model breakdowns, daily spend charts, budget alerts, and end-of-month forecasts — all from your terminal.

## 📊 Dashboard

```
╔══════════════════════════════════════════════════╗
║  💰  MODELSPEND DASHBOARD                        ║
╚══════════════════════════════════════════════════╝

This Month
├─ Total spent:     $34.27
├─ Monthly budget:  $50.00 (69% used)
├─ Total tokens:    4,250,000
└─ All-time:        $127.83

Spend by Model
gpt-4o                      $18.50  ▏████████████████████░░░ 74%
claude-sonnet-4             $10.25  ▏███████████░░░░░░░░░░░ 41%
deepseek-v3                  $3.77  ▏████░░░░░░░░░░░░░░░░░ 15%
grok-3-mini                  $1.75  ▏██░░░░░░░░░░░░░░░░░░░ 7%

Daily Spend (this month)
07/14      $2.10  ▏███░░░░░░░░░░░
07/15      $5.75  ▏████████░░░░░░
07/16      $1.20  ▏██░░░░░░░░░░░░
```

## 🚀 Quick Start

```bash
# Log usage
python modelspend.py log

# See your dashboard
python modelspend.py dashboard

# Set a budget
python modelspend.py budget

# Forecast month-end spend
python modelspend.py forecast

# See pricing for all models
python modelspend.py models
```

## 📥 Import from CSV

Got usage data from another tool? Import it:

```csv
date,model,input_tokens,output_tokens,cost,note
2026-07-15,gpt-4o,5000,2000,,analysis task
2026-07-15,claude-sonnet-4,12000,8500,,code review
```

```bash
python modelspend.py import
```

## 📊 Features

- **Usage logging** — Manual or CSV import. Tokens auto-convert to cost.
- **Dashboard** — Per-model breakdowns, daily charts, all-time totals
- **Budget alerts** — Yellow at 80%, red at 100%
- **Forecasting** — Projects month-end spend based on daily run rate
- **16 models priced** — GPT-4o, Claude, DeepSeek, Grok, Gemini, Llama
- **CSV import/export** — Bring your own data, take it anywhere
- **100% local** — Data stored in `~/.modelspend.json`. Never phones home.

## 🔧 Requirements

- Python 3.10+
- Nothing else.

## 📄 License

MIT

---

<p align="center">
  <sub>Part of the <a href="https://hermtica.com">Hermtica</a> marketplace · $4.99</sub>
</p>
