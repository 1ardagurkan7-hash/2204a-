# Claude-specific layer

Based on Anthropic's official prompting best-practices guide. Apply this when the prompt will run on Claude or a Claude-based agent. Models change between versions: if you know the exact model, recommend that the user also check the model-specific prompting page in Anthropic's documentation.

## Structure

- **XML tags** to separate content types: `<instructions>`, `<context>`, `<documents>`, `<examples>`, `<input>`. Descriptive, consistent names; nest when there is hierarchy (`<documents><document index="1"><source>…</source><document_content>…</document_content></document></documents>`).
- **Examples** inside `<example>`, several inside `<examples>`. 3–5, relevant and varied.
- **Role** in the system prompt; a single sentence already focuses the behavior.
- **Long context:** documents first, query last (it can noticeably improve quality on multi-document tasks). Ask the model to extract relevant quotes before answering.

## Output format

- Say what to do instead of what not to do: "Respond in flowing prose paragraphs" instead of "Do not use markdown".
- You can ask for the output to go inside a specific tag (`<answer>`), useful for extracting it with code.
- The prompt's style influences the output: less markdown in the prompt → less markdown in the response.
- If you don't want LaTeX in math, ask for it explicitly (recent models use it by default).
- **Do not use "prefill"** (starting the assistant's response yourself) on recent models: it is no longer supported on the last turn. Replace it with explicit format instructions or structured outputs.

## Tone of instructions

- Recent models follow instructions precisely and respond strongly to the system prompt. Aggressive language inherited from older models ("CRITICAL: you MUST use this tool") causes over-triggering. Replace it with "Use this tool when…".
- If an old prompt demanded exhaustiveness or aggressive tool use to fight "laziness", soften it: current models are more proactive and overreact.

## Action vs. suggestion

- Recent models interpret literally: "can you suggest changes?" → it suggests. "Change this function to…" → it acts.
- For an agent that is proactive by default, add a block such as:
  ```
  <default_to_action>
  By default, implement changes rather than only suggesting them. If the intent is unclear, infer the most useful action and proceed, using tools to discover missing details instead of guessing.
  </default_to_action>
  ```
- For a conservative agent, the opposite: inform and recommend, and act only when explicitly asked.

## Thinking and effort

- Current models use **adaptive thinking**: they decide how much to think based on complexity and the `effort` parameter. Instead of writing "think step by step", adjust `effort` in the API (higher = more reasoning; lower = less latency and cost).
- General instructions ("think thoroughly about this") often work better than a hand-written step-by-step plan.
- If it overthinks or hesitates too much: "Pick one approach and commit to it; do not revisit decisions unless new information contradicts them." Or lower `effort`.
- Without thinking enabled, you can ask it to reason before answering and isolate the final answer in `<answer>`. Some models refuse to write their reasoning in tags like `<thinking>`; for those, rely on native thinking.
- Self-verification ("before finishing, check your answer against…") helps on most models, but on some that already verify well it causes over-verification. If the target model is one that over-verifies, remove those instructions.
- `budget_tokens` is deprecated on recent models (it errors); use `effort` and `max_tokens`.

## Agents and tools

- **Parallelism:** ask for tool calls in parallel when there are no dependencies between them, and in sequence when one result feeds the next. Never guess parameters.
- **Autonomy and safety:** state which actions are free (local, reversible: editing files, running tests) and which require confirmation (deleting, force-push, publishing, sending messages, touching shared infrastructure). Ask it not to use destructive actions as a shortcut.
- **Over-enthusiasm / over-engineering:** if the model adds features, abstractions, or files that were not requested, limit the scope: "Make only the changes requested or clearly necessary. The right amount of complexity is the minimum needed for the current task."
- **Tests and hard-coded values:** ask for general solutions that work for all valid inputs, not just the tests, and to flag a test that looks wrong.
- **Hallucinations in code:** "Do not speculate about code you have not opened; read the relevant files before answering."
- **Temporary files:** if you don't want them, ask it to clean them up at the end.
- **Subagents:** if it delegates too much, say when to (parallel, independent tasks) and when not to (simple or sequential tasks).
- **Long tasks / multiple context windows:** warn that the context will be compacted so it doesn't stop early; ask it to save state in structured files (e.g. `tests.json`) and progress notes in free text; use git as a log.
- **Visible progress:** some models report little between tool calls. If the user needs visibility, ask for a brief summary after each block of work.
- **Research:** define the success criterion, ask it to cross-check sources and, for complex research, to keep competing hypotheses with confidence levels.

## Sensitive data and actions involving money

If the agent handles payments, account numbers, or records that others depend on, recommend including Anthropic's official block on payments and financial records (copied verbatim from the documentation) and requiring human approval for any tool that moves money.

## Model identity

If the application needs Claude to identify itself or use a specific model, state it explicitly in the system prompt (model name and exact API string).
