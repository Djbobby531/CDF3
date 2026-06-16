# Prompt Optimization Comparison

A Python script that benchmarks a verbose prompt against a concise prompt on the same summarization task, measuring **token usage**, **latency**, and **estimated cost** using the Claude API.

## What it does

Two prompts are sent to `claude-opus-4-8`:

| Prompt | Style |
|--------|-------|
| **Verbose** | Wordy, over-explained request with unnecessary filler |
| **Optimized** | Direct, concise instruction — same task, fewer tokens |

The script then prints a side-by-side comparison and calculates savings.

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key_here
python prompt_optimizer.py
```

## Example output

```
============================================================
           PROMPT OPTIMIZATION COMPARISON
                  Model: claude-opus-4-8
============================================================

[VERBOSE]
  Prompt length : 712 chars
  Input tokens  : 318
  Output tokens : 97
  Latency       : 4.21s
  Est. cost     : $0.004025

[OPTIMIZED]
  Prompt length : 93 chars
  Input tokens  : 176
  Output tokens : 62
  Latency       : 2.87s
  Est. cost     : $0.002430

------------------------------------------------------------
           SAVINGS (verbose → optimized)
------------------------------------------------------------
  Input tokens saved : 142  (44.7%)
  Cost saved         : $0.001595  (39.6%)
  Latency saved      : 1.34s  (31.8%)
============================================================
```

## Key takeaway

Removing filler from prompts reduces token consumption and latency with **no loss in output quality**. At scale, these savings compound significantly.
