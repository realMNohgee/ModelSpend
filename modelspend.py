#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════╗
║  💰  MODELSPEND  v1.0                                ║
║  LLM Cost Tracker & Budget Forecaster               ║
╚══════════════════════════════════════════════════════╝

Track spend across OpenAI, Anthropic, DeepSeek, Grok, and more.
Budget alerts. ASCII bar charts. CSV import/export.
Zero dependencies. Pure Python stdlib.
"""

import sys
import os
import json
import csv
import time
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

# ── Styling (financial dashboard aesthetic) ───────────────────
RST  = "\033[0m"
BLD  = "\033[1m"
DIM  = "\033[2m"
GRN  = "\033[32m"
RED  = "\033[31m"
YLW  = "\033[33m"
CYN  = "\033[36m"
WHT  = "\033[97m"
MAG  = "\033[35m"

# ── Provider pricing (per 1M tokens, USD) ────────────────────
PRICING = {
    "gpt-4o":           {"input": 2.50,  "output": 10.00},
    "gpt-4o-mini":      {"input": 0.15,  "output": 0.60},
    "gpt-4-turbo":      {"input": 10.00, "output": 30.00},
    "claude-sonnet-4":  {"input": 3.00,  "output": 15.00},
    "claude-haiku-3.5": {"input": 0.80,  "output": 4.00},
    "claude-opus-4":    {"input": 15.00, "output": 75.00},
    "deepseek-v3":      {"input": 0.27,  "output": 1.10},
    "deepseek-r1":      {"input": 0.55,  "output": 2.19},
    "grok-3":           {"input": 5.00,  "output": 15.00},
    "grok-3-mini":      {"input": 0.50,  "output": 2.00},
    "gemini-2.5-pro":   {"input": 1.25,  "output": 5.00},
    "gemini-2.5-flash": {"input": 0.15,  "output": 0.60},
    "llama-4":          {"input": 0.30,  "output": 0.60},
}

DATA_FILE = Path.home() / ".modelspend.json"

# ── Data helpers ──────────────────────────────────────────────
def load_data():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text())
    return {"usage": [], "budget": {}, "alerts": []}

def save_data(data):
    DATA_FILE.write_text(json.dumps(data, indent=2))

def log_usage(model, input_tokens, output_tokens, cost=None, note=""):
    """Record a usage entry."""
    data = load_data()
    
    pricing = PRICING.get(model, {"input": 0, "output": 0})
    calc_cost = (input_tokens / 1_000_000) * pricing["input"] + \
                (output_tokens / 1_000_000) * pricing["output"]
    
    entry = {
        "date": datetime.now().isoformat(),
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost": round(cost if cost is not None else calc_cost, 6),
        "note": note
    }
    
    data["usage"].append(entry)
    save_data(data)
    return entry

# ── Display helpers ───────────────────────────────────────────
def fmt_money(amount):
    if amount < 0.01:
        return f"${amount:.4f}"
    elif amount < 1:
        return f"${amount:.2f}"
    elif amount < 1000:
        return f"${amount:.2f}"
    else:
        return f"${amount:,.2f}"

def bar_chart(value, max_value, width=30):
    """ASCII bar chart."""
    if max_value == 0:
        return "▏" + " " * (width - 1)
    filled = int((value / max_value) * width)
    if filled == 0 and value > 0:
        filled = 1
    bar = "█" * filled + " " * (width - filled)
    pct = f"{(value/max_value)*100:.0f}%" if max_value > 0 else "0%"
    return f"{CYN}▏{RST}{bar} {pct}"


def horizontal_rule(char="─", color=DIM):
    print(f"{color}{char * 60}{RST}")


# ── Commands ─────────────────────────────────────────────────
def cmd_log():
    """Log a usage entry."""
    print(f"\n  {WHT}Log LLM Usage{RST}\n")
    
    print(f"  {DIM}Available models:{RST}")
    models = list(PRICING.keys())
    for i, m in enumerate(models):
        print(f"  {DIM}{i+1:>2}.{RST} {m}")
    
    model = input(f"\n  {BLD}Model{RST}: ").strip()
    if model not in PRICING:
        # Try partial match
        matches = [m for m in PRICING if model.lower() in m.lower()]
        if len(matches) == 1:
            model = matches[0]
            print(f"  {DIM}→ matched: {model}{RST}")
        else:
            print(f"  {RED}Model not found. Using generic pricing.{RST}")
    
    input_tok = int(input(f"  {BLD}Input tokens{RST}: ").strip().replace(',', ''))
    output_tok = int(input(f"  {BLD}Output tokens{RST}: ").strip().replace(',', ''))
    note = input(f"  {BLD}Note{RST} {DIM}(optional){RST}: ").strip() or ""
    
    entry = log_usage(model, input_tok, output_tok, note=note)
    
    print(f"\n  {GRN}✓ Logged{RST} — {entry['model']}: {fmt_money(entry['cost'])}")
    cmd_dashboard()


def cmd_dashboard():
    """Show spending dashboard."""
    data = load_data()
    usage = data.get("usage", [])
    
    if not usage:
        print(f"\n  {DIM}No usage data yet. Log some with:{RST} modelspend log")
        return
    
    # Aggregate
    now = datetime.now()
    this_month = [u for u in usage if datetime.fromisoformat(u["date"]).month == now.month]
    
    total_all = sum(u["cost"] for u in usage)
    total_month = sum(u["cost"] for u in this_month)
    total_tokens = sum(u["input_tokens"] + u["output_tokens"] for u in this_month)
    
    by_model = defaultdict(float)
    by_day = defaultdict(float)
    for u in this_month:
        by_model[u["model"]] += u["cost"]
        day = datetime.fromisoformat(u["date"]).strftime("%m/%d")
        by_day[day] += u["cost"]
    
    # Header
    print(f"\n  {WHT}{BLD}╔══════════════════════════════════════════════════╗{RST}")
    print(f"  {WHT}{BLD}║{RST}  💰  MODELSPEND DASHBOARD{' ' * 25}{WHT}{BLD}║{RST}")
    print(f"  {WHT}{BLD}╚══════════════════════════════════════════════════╝{RST}")
    print()
    
    # Top-line stats
    budget = data.get("budget", {}).get("monthly", None)
    budget_color = ""
    if budget:
        pct = (total_month / budget) * 100
        budget_color = GRN if pct < 80 else (YLW if pct < 100 else RED)
    
    print(f"  {BLD}This Month{RST}")
    print(f"  {CYN}├─ Total spent:{RST}     {fmt_money(total_month)}")
    if budget:
        print(f"  {CYN}├─ Monthly budget:{RST}   {fmt_money(budget)} {DIM}({pct:.0f}% used){RST}")
    print(f"  {CYN}├─ Total tokens:{RST}     {total_tokens:,.0f}")
    print(f"  {CYN}└─ All-time:{RST}         {fmt_money(total_all)}")
    print()
    
    # By model breakdown
    print(f"  {BLD}Spend by Model{RST}")
    max_model = max(by_model.values()) if by_model else 1
    for model in sorted(by_model, key=by_model.get, reverse=True):
        cost = by_model[model]
        bar = bar_chart(cost, max_model, 25)
        print(f"  {DIM}{model:<25}{RST} {fmt_money(cost):>8}  {bar}")
    print()
    
    # Daily spend
    if len(by_day) > 1:
        print(f"  {BLD}Daily Spend (this month){RST}")
        max_day = max(by_day.values())
        for day in sorted(by_day.keys())[-14:]:
            cost = by_day[day]
            bar = bar_chart(cost, max_day, 20)
            print(f"  {DIM}{day}{RST}  {fmt_money(cost):>8}  {bar}")
        print()
    
    # Budget alert
    if budget and total_month >= budget * 0.9:
        pct = (total_month / budget) * 100
        color = YLW if pct < 100 else RED
        print(f"  {color}{BLD}⚠ BUDGET ALERT: {pct:.0f}% of monthly budget used!{RST}")
        print()


def cmd_import():
    """Import from CSV."""
    filepath = input(f"  {BLD}CSV file path{RST}: ").strip()
    path = Path(filepath).expanduser()
    
    if not path.exists():
        print(f"  {RED}File not found.{RST}")
        return
    
    imported = 0
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            model = row.get("model", row.get("Model", ""))
            input_tok = int(float(row.get("input_tokens", row.get("Input", 0))))
            output_tok = int(float(row.get("output_tokens", row.get("Output", 0))))
            cost_str = row.get("cost", row.get("Cost", ""))
            cost = float(cost_str) if cost_str else None
            note = row.get("note", row.get("Note", ""))
            
            if model:
                log_usage(model, input_tok, output_tok, cost, note)
                imported += 1
    
    print(f"\n  {GRN}✓ Imported {imported} entries{RST}")
    cmd_dashboard()


def cmd_budget():
    """Set monthly budget."""
    data = load_data()
    
    current = data.get("budget", {}).get("monthly")
    print(f"\n  {BLD}Monthly Budget{RST}")
    if current:
        print(f"  {DIM}Current: {fmt_money(current)}{RST}")
    
    amount = input(f"  {BLD}Set monthly budget (USD){RST}: ").strip()
    if amount:
        data["budget"]["monthly"] = float(amount)
        save_data(data)
        print(f"  {GRN}✓ Budget set to {fmt_money(float(amount))}/month{RST}")
    
    cmd_dashboard()


def cmd_export():
    """Export to CSV."""
    data = load_data()
    usage = data.get("usage", [])
    
    if not usage:
        print(f"  {DIM}No data to export.{RST}")
        return
    
    path = Path(f"modelspend-export-{datetime.now().strftime('%Y%m%d')}.csv")
    
    with open(path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["date", "model", "input_tokens", "output_tokens", "cost", "note"])
        writer.writeheader()
        writer.writerows(usage)
    
    print(f"  {GRN}✓ Exported {len(usage)} entries to {path}{RST}")


def cmd_forecast():
    """Forecast monthly spend."""
    data = load_data()
    usage = data.get("usage", [])
    
    if not usage:
        print(f"  {DIM}No usage data yet.{RST}")
        return
    
    now = datetime.now()
    days_in_month = 30  # rough
    day_of_month = now.day
    days_remaining = days_in_month - day_of_month
    
    this_month = [u for u in usage if datetime.fromisoformat(u["date"]).month == now.month]
    total_month = sum(u["cost"] for u in this_month)
    
    if day_of_month > 0:
        daily_avg = total_month / day_of_month
    else:
        daily_avg = 0
    
    projected = total_month + (daily_avg * days_remaining)
    
    print(f"\n  {WHT}{BLD}╔══════════════════════════════════════════════════╗{RST}")
    print(f"  {WHT}{BLD}║{RST}  📊  SPEND FORECAST{' ' * 28}{WHT}{BLD}║{RST}")
    print(f"  {WHT}{BLD}╚══════════════════════════════════════════════════╝{RST}")
    print()
    print(f"  {CYN}├─ Spent so far:{RST}     {fmt_money(total_month)}")
    print(f"  {CYN}├─ Daily average:{RST}    {fmt_money(daily_avg)}")
    print(f"  {CYN}├─ Days remaining:{RST}   {days_remaining}")
    print(f"  {CYN}├─ Projected total:{RST}  {fmt_money(projected)}")
    
    budget = data.get("budget", {}).get("monthly")
    if budget:
        diff = projected - budget
        color = GRN if diff <= 0 else (YLW if diff < budget * 0.2 else RED)
        print(f"  {CYN}└─ vs Budget:{RST}        {color}{fmt_money(diff)}{RST}")


def cmd_models():
    """Show pricing reference."""
    print(f"\n  {WHT}{BLD}Model Pricing Reference (per 1M tokens){RST}\n")
    print(f"  {'Model':<25} {'Input':>10} {'Output':>10}")
    print(f"  {DIM}{'─'*25} {'─'*10} {'─'*10}{RST}")
    
    for model in sorted(PRICING.keys()):
        p = PRICING[model]
        print(f"  {model:<25} {fmt_money(p['input']):>10} {fmt_money(p['output']):>10}")


def print_banner():
    print(f"""
{WHT}╔══════════════════════════════════════════════════════╗
║{RST}  💰  {BLD}MODELSPEND{RST}  {DIM}v1.0 — LLM Cost Tracker{WHT}                    ║
║{RST}  {DIM}Track. Budget. Forecast. Zero dependencies.{WHT}             ║
╚══════════════════════════════════════════════════════╝{RST}
""")


def print_help():
    print(f"""
{WHT}USAGE{RST}
  modelspend {DIM}<command> [options]{RST}

{WHT}COMMANDS{RST}
  {CYN}log{RST}         Log a usage entry (tokens → cost)
  {CYN}dashboard{RST}    Spending dashboard (default)
  {CYN}budget{RST}       Set monthly budget
  {CYN}forecast{RST}     Project month-end spend
  {CYN}import{RST}       Import from CSV
  {CYN}export{RST}       Export to CSV
  {CYN}models{RST}       Show pricing reference
  {CYN}reset{RST}        Clear all data

{WHT}EXAMPLES{RST}
  {DIM}# Log 5K input + 2K output tokens on GPT-4o:{RST}
  modelspend log

  {DIM}# Set a $50 monthly budget:{RST}
  modelspend budget

  {DIM}# See your dashboard:{RST}
  modelspend dashboard

{WHT}DATA{RST}
  Usage stored in {DIM}~/.modelspend.json{RST}
  Never phones home. All local.
""")


def main():
    if len(sys.argv) < 2:
        print_banner()
        cmd_dashboard()
        return
    
    cmd = sys.argv[1].lower()
    
    if cmd in ('-h', '--help', 'help'):
        print_banner()
        print_help()
    elif cmd == 'log':
        print_banner()
        cmd_log()
    elif cmd == 'dashboard':
        print_banner()
        cmd_dashboard()
    elif cmd == 'budget':
        print_banner()
        cmd_budget()
    elif cmd == 'forecast':
        print_banner()
        cmd_forecast()
    elif cmd == 'import':
        print_banner()
        cmd_import()
    elif cmd == 'export':
        print_banner()
        cmd_export()
    elif cmd == 'models':
        print_banner()
        cmd_models()
    elif cmd == 'reset':
        if input(f"  {RED}Delete all data? [y/N]:{RST} ").strip().lower() == 'y':
            DATA_FILE.unlink(missing_ok=True)
            print(f"  {GRN}✓ Data reset.{RST}")
    else:
        print(f"{RED}Unknown command: {cmd}{RST}")
        print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
