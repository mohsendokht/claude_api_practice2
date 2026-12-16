---
name: modernize-api-call
description: Update old Messages API calls in this repo so they work with the current anthropic SDK (2.x) and Claude 5.x models. Use on errors like "unexpected keyword argument 'temperature'" (or top_p/top_k), prefill or stop-sequence rejections, or when asked to update an example to current models.
---

# Modernize a Messages API call

The repo locks `anthropic` 2.x, so older examples (`01`–`04`) and some helpers break. Look up model IDs and parameters with the built-in `claude-api` skill instead of relying on memory.

## Steps

1. **Find the outdated patterns** in the target file or folder:
   ```
   temperature | top_p | top_k | extra_body | budget_tokens | "type": "enabled" | claude-.*-4
   ```
   Also look for assistant prefill, where the last message has `"role": "assistant"` and is paired with `stop_sequences`.
2. **Rewrite to the repo's current pattern.** `11_mcp_example/cli_project/core/claude.py` (`Claude.chat`) is the reference:
   - Remove `temperature`, `top_p` and `top_k`, including any copies passed through `extra_body`.
   - Replace `thinking={"type": "enabled", "budget_tokens": N}` with `thinking={"type": "adaptive"}`. To control depth, add `output_config={"effort": "low" | "medium" | "high"}`.
   - Replace prefill + stop-sequence tricks with structured outputs (`client.messages.parse(..., output_format=PydanticModel)`, as in `10_Claude_examples_pseudo_code`) or with clear instructions in the prompt.
   - Update old 4.x model IDs only if asked, or if the model has been retired. Check current IDs with `claude-api`.
3. **Keep the change minimal.** These are teaching examples, so keep each example's structure and add a short comment where behaviour changed, e.g. `# Current models don't accept sampling params`.
4. **Verify** by running the file with the `run-example` skill, e.g. `cd 04_evaluation; uv run evaluation01.py`. Report the output. The run makes billed calls.

## Known remaining targets

- `04_evaluation/evaluation01.py` and `evaluation02.py` send `"extra_body": {"temperature": 0.7}`.
