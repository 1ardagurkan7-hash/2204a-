---
name: prompt-optimizer-toolkit
description: Creates, optimizes, diagnoses, and fixes prompts and system prompts for any AI model (Claude, GPT, Gemini, Mistral, local models) using a 6-lever method and prompt engineering best practices. Use it whenever the user wants to turn an idea into a prompt, improve or rewrite an existing prompt, understand why a prompt gives poor results, write instructions for an agent, chatbot, custom GPT, or assistant, or says things like "improve this prompt", "write me a prompt for...", "optimize my instructions", "the model ignores me", "my agent misbehaves" — even if they don't use the word "prompt" (e.g. "write the instructions for my bot").
---

# Prompt Optimizer

This skill turns ideas into solid prompts and weak prompts into reliable ones. It treats the prompt as an engineering artifact: it is designed, diagnosed, changed in a controlled way, and verified.

## Working modes

Identify the mode first, because the process changes:

- **CREATE**: the user brings an idea, a goal, or a vague description ("I want a prompt that summarizes contracts"). Go to "CREATE mode".
- **OPTIMIZE**: the user brings an existing prompt and wants to improve it, with no specific failure. Go to "OPTIMIZE / FIX mode".
- **FIX**: the user brings a prompt and a symptom ("it invents data", "it ignores the format", "it is too long"). Go to "OPTIMIZE / FIX mode", starting from the symptom.

If it is unclear, assume OPTIMIZE when a prompt is pasted and CREATE when there is none.

## The mental model: 6 levers

Every prompt can be broken down into six independent variables. When a prompt fails, the failure can almost always be traced to one or more badly tuned levers:

1. **Specificity**: how exact the task is ("summarize" → "list 3 key findings, ≤20 words each").
2. **Context**: what information the model works with: audience, purpose, background, and the *why* behind each instruction.
3. **Examples**: input/output pairs that show the desired pattern (few-shot).
4. **Constraints**: limits on scope, length, tone, and allowed sources.
5. **Output format**: the exact structure of the response (prose, JSON, table, sections).
6. **Role/persona**: the point of view and level of expertise the model answers from.

For the detail of each lever, the symptom → lever table, and before/after examples, read `references/levers.md`.

## Principles that always apply

These principles hold in every mode and for every model. Each has a reason; understanding it lets you apply the principle with judgment in cases not listed here.

1. **The colleague test.** A prompt must be followable by a competent colleague with no prior context. If that person would be missing information, so is the model. The model is brilliant but new: it does not know your norms or your situation.
2. **Explain the why.** "The text will be read aloud, so avoid ellipses" works better than "NEVER use ellipses", because the model generalizes from the reason and applies it to cases you did not list.
3. **Say what to do, not only what to avoid.** "Write in prose paragraphs" guides better than "don't use markdown". Prohibitions leave the response space open; positive instructions steer it. Reserve prohibitions for real risks (inventing data, destructive actions) and pair them with the alternative.
4. **Calm tone, no shouting.** Current models follow normal instructions well. CAPS, "CRITICAL", "YOU MUST ALWAYS" provoke overreaction (overusing a tool, rigidity). Use them only if testing shows an instruction is being ignored.
5. **Separate content types.** Instructions, context, documents, examples, and variable input go in distinct blocks (XML tags for Claude; markdown headings or clear delimiters for other models). This way the model does not confuse data with orders.
6. **Long documents on top, question at the end.** With long inputs (>~20k tokens), place the data first and the task/query last.
7. **Trim filler, not information.** Remove pleasantries and redundancy ("could you, if it's no trouble...?") because they cost tokens and dilute focus. Never trim useful context: missing context costs more than the tokens you save.
8. **Ask for action if you want action.** "Can you suggest changes?" produces suggestions; "Change this function to..." produces changes. Be explicit about whether the model should act or only recommend.
9. **Minimum sufficient.** Do not pile up 15 constraints and 5 roles. Too many simultaneous instructions compete with each other. Start with what is necessary and add only what fixes an observed or foreseeable failure.
10. **The prompt's style is contagious.** A prompt full of bullets and bold text tends to produce responses full of bullets and bold text. Write the prompt in the style you want to receive.

## CREATE mode (from idea to prompt)

1. **Extract what you already know.** Review the conversation and the user's idea: task, audience, use (one-off chat, an agent's system prompt, a pipeline step), target model, expected format, language.
2. **Ask only what is essential.** If something is missing that would significantly change the design (for example, who will read the output or whether code will process it), ask at most 1–3 concrete questions. If you can make a reasonable assumption, make it and state it in the notes instead of asking.
3. **Walk through the 6 levers** and decide which ones this task needs. Not all apply every time: a creative task may not need JSON output; an extraction task does.
4. **Draft with the template** in `assets/prompt_template.md` as a starting point, adapting it. Remove empty sections: a template filled with "N/A" is noise.
5. **Apply the model-specific layer** if the target model is known (see "Model adaptation").
6. **Self-review** with the final checklist before delivering.

## OPTIMIZE / FIX mode (from prompt to better prompt)

1. **Diagnose first, rewrite after.** Read the original prompt and assess each lever: is it good, weak, missing, or overloaded? If the user gave a symptom, map it to its root lever with the table in `references/levers.md`.
2. **Detect antipatterns**: contradictory instructions, caps/threats, prohibitions without an alternative, data mixed with instructions, the question buried before a long document, vague request for action, too many constraints, examples that are all alike (the model copies their accidental traits), a generic role ("you are a helpful assistant") that adds nothing.
3. **Prioritize changes** by impact. Usual order when there is no clear symptom: output format → specificity → context/why → constraints → examples → role. If there is a symptom, attack its lever first.
4. **Respect what works.** Keep the intent, tone, and pieces of the original that are already good. Optimizing is not rewriting for its own sake; every change must have a reason.
5. **Deliver the improved prompt** together with the change log (see "Delivery format").
6. **Propose the test plan.** The improvement is not proven until tested with real inputs. Say how to verify it (see "Verification").

### On changing "one lever at a time"

There are two distinct situations:

- **When the user will iterate and measure** (a prompt in production, a pipeline, an agent already deployed): recommend applying the changes one by one, in priority order, and testing between each. If several variables change at once and the result improves or worsens, you cannot know which one was the cause. In this case deliver the improvements as a numbered sequence of versions or of separately applicable changes.
- **When the user wants the best prompt now** (one-off use, first version): deliver a consolidated version with all the improvements, but keep the change log so they can revert any of them if something gets worse.

If you don't know which case applies, deliver the consolidated version and mention in one line that, if it will be used in production, it is best to validate the changes one at a time.

## Model adaptation

The levers and principles are universal. Each model family has nuances:

- **Claude**: XML tags, examples in `<example>`, format control in positive terms, calm tone, explicit action, control of over-enthusiasm and verification, adaptive thinking and `effort` instead of asking to "think step by step". Read `references/claude.md` when the target is Claude or a Claude-based agent.
- **Other models and local models**: GPT, Gemini, Mistral, quantized models via Ollama/LM Studio. Read `references/other_models.md` when the target is another model, a small local model, or the prompt must work across several models.
- **Unknown or several**: write a model-agnostic prompt (clear delimiters, explicit format, direct instructions) and recommend testing it on at least two models. A prompt that only works on one model is fragile.

## Delivery format

Use this structure unless the user or the calling agent asks for another. If you are a subagent inside a pipeline and are asked only for the prompt, return only the prompt.

```
## Diagnosis              (OPTIMIZE/FIX only)
A short table or list: lever → status (✅ good / ⚠️ weak / ❌ missing / 🔻 overloaded) → specific problem.

## Optimized prompt       (or "Prompt" in CREATE mode)
The complete prompt, ready to copy, inside a code block.

## Changes and why
Each relevant change with its reason in one line. This lets the user learn and revert.

## Assumptions            (if you assumed anything)
What you took for granted and the user should confirm.

## How to test it
3–5 representative test inputs (including at least one edge case) and what should happen with each.
```

Keep the explanation sections brief. The prompt is the protagonist.

## Verification

A prompt is considered sufficiently optimized when:

1. It produces correct output on 4–5 representative inputs, not just one.
2. It is consistent when run several times on the same input (the structure does not change).
3. It meets the requested format without manual post-processing.
4. It works on at least two models if it will be used on more than one.

If you can run the prompt (for example, with access to an API or to subagents), test it yourself with the test inputs before delivering and report the results. If not, deliver the test plan for the user to run. Most tasks reach acceptable quality in 2–4 iterations; if it still fails after trying all the levers, the problem is probably a capability or information gap in the model (consider RAG, chaining prompts, another model, or fine-tuning), and you should tell the user.

## Final checklist

Before delivering, review the resulting prompt:

- [ ] Would it pass the colleague test with no context?
- [ ] Are the task and the success criterion explicit?
- [ ] Do the important instructions explain their why?
- [ ] Is the output format defined (and does the prompt's style reinforce it)?
- [ ] Are the instructions positive, with prohibitions only where there is real risk?
- [ ] No shouted caps or unnecessary threats?
- [ ] Are data, examples, and instructions separated with delimiters?
- [ ] Are the examples (if any) relevant and varied?
- [ ] No contradictory or redundant instructions?
- [ ] Is it in the right language? (by default, the language in which the prompt will be used; if unknown, the user's)
- [ ] Is it as short as possible without losing necessary information?

For complete examples of both modes, read `references/examples.md`.
