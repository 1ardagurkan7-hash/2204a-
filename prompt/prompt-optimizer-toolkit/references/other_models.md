# Other models, local models, and multi-model prompts

The 6 levers work on all models; what changes is how much explicitness each one needs. General rule: the smaller or more quantized the model, the more explicit, simple, and prescriptive the prompt must be.

## Cloud model families

- **GPT (OpenAI):** responds well to explicit JSON formats and to system prompts with markdown headings (`## Role`, `## Task`, `## Output format`). It tends to over-explain without limits: add a maximum length and "return only the object, no explanation" where appropriate.
- **Gemini (Google):** strong with very long documents. Clear section headings (`## Document`, `## Task`) improve the consistency of structured output.
- **Mistral and similar:** less tolerant of implicit tasks. Explicit role and more prescriptive instructions.
- **Claude:** see `claude.md`.

These traits change with every version; treat them as starting points to confirm by testing.

## Local models (Ollama, LM Studio, quantized)

Quantized (4-bit, 8-bit) and small (≈3B–14B) models are more sensitive to ambiguity and follow multiple instructions less well.

- **Simplify:** one task per prompt; chain prompts if there are several.
- **Ultra-explicit format:** "Exactly 2 sentences. Sentence 1: the problem. Sentence 2: what has already been tried. No other text."
- **Filler prohibitions:** small models add preambles even when you ask for JSON. "Return only the JSON array. No introduction or comments."
- **Few simultaneous constraints:** prioritize the 3–4 that matter.
- **Short context:** respect the window (often 4k–8k tokens). Trim or split the document and say so in the prompt; the model will not warn you if it is truncated.
- **Low temperature** (0.1–0.3) for structured or consistent outputs. Remind the user of this as a setting outside the prompt.
- **Examples:** especially useful; one or two exact output examples are usually worth more than paragraphs of explanation.

## Prompts that must work across several models

- Use delimiters that all of them understand (markdown headings or simple XML tags; both generally work well).
- Make everything implicit explicit: audience, format, length, what to do if information is missing.
- Avoid depending on exclusive features (prefill, thinking parameters, proprietary JSON modes) inside the prompt text; mention them as optional per-model settings.
- Recommend testing on at least two models. If they diverge, create per-model variants only for the observed differences.
