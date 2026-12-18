# Glossary

Terms are grouped into two sections and listed alphabetically within each.

| [Claude Code and MCP](#claude-code-and-mcp) | [Building and running agents in production](#building-and-running-agents-in-production) |
|---|---|
| [Claude Agent SDK](#claude-agent-sdk) | [Agentic search](#agentic-search) |
| [CLAUDE.md](#claudemd) | [Eval](#eval) |
| [Hook](#hook) | [Exponential backoff](#exponential-backoff) |
| [MCP (Model Context Protocol)](#mcp-model-context-protocol) | [Hook-based guardrail](#hook-based-guardrail) |
| [MCP transport](#mcp-transport) | [Integration test](#integration-test) |
| [Permission mode](#permission-mode) | [LLM-as-judge](#llm-as-judge) |
| [Plugin](#plugin) | [Orchestrator-worker pattern](#orchestrator-worker-pattern) |
| [Rules instruction file](#rules-instruction-file) | [Prompt injection](#prompt-injection) |
| [Subagent](#subagent) | [Retriable versus terminal error](#retriable-versus-terminal-error) |

---

## Claude Code and MCP

### Claude Agent SDK

A programmable interface that exposes the same agent loop Claude Code runs in the terminal. It allows developers to invoke the loop from code, set the permission mode and available tools, and run tasks without an interactive session. The same permission model and deny rules that apply in the terminal apply in the SDK.

### CLAUDE.md

A Markdown file placed at the root of a Claude Code project. Its contents are prepended to the context window at the start of every session. It holds the universal project constraints, conventions, and commands that should apply unconditionally across all sessions.

> **Note:** Files that grow beyond roughly 200–300 lines risk diluting critical rules through content weight.

### Hook

A command bound to a lifecycle event in Claude Code's execution (`PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `Stop`). Unlike instructions in CLAUDE.md, hooks run deterministically at the configured event regardless of what the model decides. A `PreToolUse` hook can exit with code `2` to block a tool call before it runs.

### MCP (Model Context Protocol)

An open communication layer that allows an MCP client such as Claude Code to connect to an MCP server that exposes **tools**, **resources**, and **prompts**. The protocol defines how the client discovers and calls the server's tools. Using MCP moves tool definition and maintenance out of individual application code and into a reusable server that any MCP client can attach to.

### MCP transport

The communication channel between an MCP client and an MCP server:

- **stdio** — runs the server as a local subprocess on the same machine as the client.
- **HTTP** — connects to a remotely hosted server over a network.

The choice of transport determines where the server can run and who can connect to it.

### Permission mode

A setting in Claude Code that controls how often the agent stops to request confirmation before executing tool calls. Modes range from **default** (prompts before nearly every action) to **bypass** modes (no prompts at all).

> **Note:** Deny rules override any mode; a deny rule at the enterprise settings level cannot be bypassed by any individual configuration.

### Plugin

A versioned bundle of Claude Code components (skills, hooks, subagents, and MCP server configurations) distributed through a marketplace. Installing a plugin gives the recipient the same setup as the author in a single step. Enterprise administrators can deploy plugins organization-wide through managed settings.

### Rules instruction file

A file that scopes guidance to a specific path or condition in Claude Code. Unlike CLAUDE.md, which loads for every session unconditionally, a rules file activates only when Claude Code is working in the directory it supervises. Used to keep path-specific guidance out of the main project memory file.

### Subagent

A separate execution context launched by Claude Code to handle a delegated task. A subagent does not inherit the main conversation's context or accumulated files; it starts clean, performs the task, and returns only a summary. Using subagents for exploratory or investigative work keeps the main session context from filling with content that will not be reused.

---

## Building and running agents in production

### Agentic search

Letting the model issue its own queries, read the results, and refine across several rounds instead of fetching a fixed set of context once. It handles multi-step questions and changing corpora at higher token and latency cost, and avoids the staleness and infrastructure of a maintained index.

### Eval

A set of input cases, expected behaviors, and grades that defines what a feature must do before it ships. Running an eval produces a score on a holdout set, which turns "done" from a judgment call into a number you can track as you change the prompt, tools, or model.

### Exponential backoff

A retry strategy that waits a growing interval between attempts, up to a cap and a fixed number of tries, often with random jitter. It prevents immediate retries from deepening a rate limit, and it honors a `retry-after` value when the response provides one.

### Hook-based guardrail

A check that runs at a fixed point in the Claude Code agent lifecycle, such as `PreToolUse` before a tool call, and can block an action and log it. Unlike a prompt instruction, a hook is an **enforced control** that runs before the protected action, which is the distinction a regulated review cares about.

### Integration test

A test that exercises the seam where two components hand off, such as retrieval output passed into a model call. It catches the silent failures that unit and functional tests miss, because each component can pass alone while the handoff between them is wrong.

### LLM-as-judge

A grading method that uses a second model call with a rubric to score open-ended outputs that no code rule can check. It returns a score with reasoning, and it is only trustworthy after you calibrate it against human-labeled cases and measure agreement.

### Orchestrator-worker pattern

A multi-agent shape where a lead agent plans a task, spawns subagents that work in parallel (each with its own context), and compiles their results. It helps on broad tasks that split into independent parts, at roughly fifteen times the token cost of a single chat in Anthropic's reported case.

### Prompt injection

An attack where instructions hidden inside content the agent fetches are treated as commands, because the model reads its whole context as one stream with no built-in boundary between trusted instructions and untrusted data.

**Defense:** treat fetched content as data and enforce the action boundary outside the prompt.

### Retriable versus terminal error

The first distinction for any production failure:

| Type | Example | Handling |
|---|---|---|
| **Retriable** | Rate limit, overload | Likely to succeed on a later attempt — retry with backoff. |
| **Terminal** | Bad request | Will fail again identically — fail fast instead of wasting the retry budget. |
