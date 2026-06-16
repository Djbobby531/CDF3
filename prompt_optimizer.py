"""
Prompt Optimization Comparison Tool

Compares verbose vs. concise prompts on the same task, measuring:
  - Input / output token counts
  - Inference latency
  - Estimated cost
"""

import os
import time
import anthropic

MODEL = "claude-opus-4-8"
COST_INPUT_PER_1M = 5.00   # USD per 1M input tokens
COST_OUTPUT_PER_1M = 25.00  # USD per 1M output tokens

ARTICLE = """
The Amazon rainforest, often referred to as the "lungs of the Earth," spans over 5.5 million
square kilometres across nine countries in South America. It produces roughly 20% of the
world's oxygen and is home to an estimated 10% of all species on Earth. However, deforestation
driven by agriculture, logging, and cattle ranching has destroyed around 17% of the original
forest over the last 50 years. Scientists warn that if deforestation reaches 20-25%, the
ecosystem could tip into a permanent dry savanna state—a process called dieback—with
catastrophic consequences for global climate regulation and biodiversity.
"""

PROMPTS = {
    "verbose": f"""
Hello! I was hoping you could help me out today. I have this article that I need summarized.
It would be really great if you could read through it carefully and then write a summary for me.
Please make sure the summary captures all the important points and key ideas from the article.
I'd appreciate it if you could do this in a thorough and comprehensive manner. The summary
should be clear, easy to understand, and cover the main themes. If possible, please also make
sure not to leave out any crucial details that might be important for the reader to know.
Here is the article that I would like you to summarize for me:

{ARTICLE}

Please provide your summary now. Thank you so much for your help with this!
""",
    "optimized": f"Summarize the following article in 2-3 sentences:\n\n{ARTICLE}",
}


def run_prompt(client: anthropic.Anthropic, label: str, prompt: str) -> dict:
    start = time.perf_counter()
    response = client.messages.create(
        model=MODEL,
        max_tokens=512,
        thinking={"type": "adaptive"},
        messages=[{"role": "user", "content": prompt}],
    )
    latency = time.perf_counter() - start

    input_tokens = response.usage.input_tokens
    output_tokens = response.usage.output_tokens
    cost = (input_tokens / 1_000_000 * COST_INPUT_PER_1M) + (
        output_tokens / 1_000_000 * COST_OUTPUT_PER_1M
    )

    # Extract text content (skip thinking blocks)
    output_text = " ".join(
        block.text for block in response.content if hasattr(block, "text")
    )

    return {
        "label": label,
        "prompt_chars": len(prompt),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_s": latency,
        "cost_usd": cost,
        "output": output_text.strip(),
    }


def print_results(results: list[dict]) -> None:
    width = 60
    print("\n" + "=" * width)
    print("PROMPT OPTIMIZATION COMPARISON".center(width))
    print(f"Model: {MODEL}".center(width))
    print("=" * width)

    for r in results:
        print(f"\n[{r['label'].upper()}]")
        print(f"  Prompt length : {r['prompt_chars']:,} chars")
        print(f"  Input tokens  : {r['input_tokens']:,}")
        print(f"  Output tokens : {r['output_tokens']:,}")
        print(f"  Latency       : {r['latency_s']:.2f}s")
        print(f"  Est. cost     : ${r['cost_usd']:.6f}")
        print(f"  Output        : {r['output'][:200]}{'...' if len(r['output']) > 200 else ''}")

    print("\n" + "-" * width)
    print("SAVINGS (verbose → optimized)".center(width))
    print("-" * width)

    v, o = results[0], results[1]
    tok_saved = v["input_tokens"] - o["input_tokens"]
    cost_saved = v["cost_usd"] - o["cost_usd"]
    lat_saved = v["latency_s"] - o["latency_s"]

    print(f"  Input tokens saved : {tok_saved:,}  ({tok_saved / v['input_tokens'] * 100:.1f}%)")
    print(f"  Cost saved         : ${cost_saved:.6f}  ({cost_saved / v['cost_usd'] * 100:.1f}%)")
    print(f"  Latency saved      : {lat_saved:.2f}s  ({lat_saved / v['latency_s'] * 100:.1f}%)")
    print("=" * width + "\n")


def main() -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError("ANTHROPIC_API_KEY environment variable is not set.")

    client = anthropic.Anthropic(api_key=api_key)
    results = []

    for label, prompt in PROMPTS.items():
        print(f"Running {label} prompt...")
        result = run_prompt(client, label, prompt)
        results.append(result)

    print_results(results)


if __name__ == "__main__":
    main()
