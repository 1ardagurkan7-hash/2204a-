# The 6 levers in detail

## Contents
1. Symptom → lever table
2. Specificity
3. Context
4. Examples
5. Constraints
6. Output format
7. Role/persona
8. Complementary techniques

---

## 1. Symptom → lever table

Use this table to go from "what the user observes" to "what needs to change".

| Observed symptom | Probable root lever | Typical move |
|---|---|---|
| Different format every time, wall of text, broken JSON | Output format | Define the exact structure; give an example output |
| Vague, generic, "textbook" answer | Specificity | Turn the goal into a measurable instruction |
| Correct answer but for the wrong audience | Context | Add audience, purpose, and use of the output |
| Wrong tone or technical level | Role + context | Specific role + description of the reader |
| Too long / too short | Constraints (+ format) | Explicit limit and its reason |
| Invents data, cites false sources | Context + constraints | Provide the source; ask to quote before answering; allow "I don't know" |
| Doesn't follow a specific pattern or style | Examples | 3–5 varied examples in delimited blocks |
| Copies accidental traits from the examples | Examples | Diversify the examples; explain what is essential |
| Mixes instructions with the document | Context (structure) | Delimit data and instructions separately |
| Suggests instead of acting (or acts without permission) | Specificity | Explicit action verb, or a clear rule for when to act |
| Does more than asked, over-engineers | Constraints | Bound the scope and explain why simplicity matters |
| Ignores a specific instruction | Specificity / conflict | Look for contradictions; explain the why; move it to a prominent place |
| Fails at multi-step reasoning | Complementary techniques | Thinking/CoT, split into steps, self-verification |
| Works on one model and not another | All (robustness) | Make the implicit explicit; see `other_models.md` |

If there are several symptoms, handle the one that blocks use first (usually the format) and then the rest.

---

## 2. Specificity

**What it is:** how precise the task definition is. It is usually the highest-impact lever.

**How to adjust it:**
- Replace vague verbs ("talk about", "analyze", "improve") with concrete deliverables ("list the 3 main risks with their probability").
- Define what "good" is: an explicit success criterion.
- If you want more than the minimum, ask for it. Current models do exactly what they are asked; they do not infer that you wanted "something complete and ambitious". E.g.: "Create an analytics dashboard. Include as many relevant features as possible and go beyond the basics."
- Use numbered steps when order or completeness matters.

**Before:** "Review this code."
**After:** "Review this code looking for (1) correctness errors, (2) performance problems, and (3) security risks. For each finding give the line and a proposed fix. Maximum 5 findings, ordered by severity."

---

## 3. Context

**What it is:** the background information the model needs to make good decisions: who will read this, what it will be used for, what real-world constraints exist, and why each instruction matters.

**How to adjust it:**
- State the audience and use: "for a CFO with no technical background who will decide whether to renew the contract".
- Explain the why of important instructions; the model generalizes from the reason.
- Provide the source data instead of hoping the model remembers it (reduces hallucinations).
- With long documents: data on top, task at the end, each document labeled with its source.

**Before:** "Write a report on sales."
**After:** "Write a report on third-quarter sales (data below) for the management committee, who will read it in 5 minutes before deciding whether to expand the sales team. That is why trends and their cause matter more than product-level detail."

---

## 4. Examples

**What it is:** input/output pairs that show the pattern. It is one of the most reliable ways to fix format, tone, and structure.

**How to adjust it:**
- 3–5 examples are usually ideal; 1 is better than none for fixing format.
- **Relevant:** similar to the real case.
- **Varied:** cover edge cases and vary length, topic, and secondary structure. If all the examples start the same way or have the same length, the model will copy those accidental traits.
- **Delimited:** inside `<example>`/`<examples>` (Claude) or clearly marked blocks, so they are not confused with instructions.
- If a trait of the example is not essential, say so: "the examples show the format; the content will be different".

---

## 5. Constraints

**What it is:** limits on the response space: length, scope, sources, tone, allowed actions.

**How to adjust it:**
- Phrase them preferably in positive terms ("answer in ≤150 words", "base every claim on the provided documents").
- Use explicit prohibitions for real risks: inventing figures, irreversible actions, revealing sensitive data. Pair them with what to do instead ("if the data is not in the documents, say it does not appear").
- Give the reason for non-obvious limits.
- Don't pile them up: each extra constraint competes with the others. If there are more than ~7, check whether some are unnecessary or can be merged.

---

## 6. Output format

**What it is:** the exact shape of the response. It is the most common failure and the quickest to fix.

**How to adjust it:**
- Specify the structure: "JSON with fields `title` (string), `summary` (string, ≤50 words), `tags` (array of strings)"; "three paragraphs: problem, cause, recommendation".
- If code will process the output, say so, and ask for only the object/structure with no extra text.
- Show an example output when the structure is complex.
- Make the prompt's style match the desired output's (prose prompt → prose output).
- For Claude, XML format markers help: "write the answer inside `<answer>`".

---

## 7. Role/persona

**What it is:** the point of view and level of expertise of whoever answers. It normally goes in the system prompt.

**How to adjust it:**
- A specific, useful role: "You are an employment lawyer who advises small businesses in Spain" instead of "you are an expert".
- "You are a helpful assistant" adds nothing; either make it concrete or remove it.
- The role works best combined with context about the user and the situation.
- A role does not replace clear instructions: it defines the approach, not the task.

---

## 8. Complementary techniques

- **Prompt chaining:** split complex tasks into steps (draft → review against criteria → final version). Useful when you want to inspect or control intermediate stages.
- **Step-by-step reasoning:** for multi-step logic. On models with built-in thinking, adjust effort instead of asking for it in text (see `claude.md`). On the rest, ask it to reason before answering and isolate the final answer in an extractable block.
- **Self-verification:** "Before finishing, check your answer against [criteria]". Catches errors in math and code. Avoid it on models that already over-verify.
- **Quote before answering:** with long documents, ask it to extract the relevant quotes first and answer from them. Reduces hallucinations.
- **Self-consistency:** generate several answers and pick the most frequent, for doubtful facts or calculations (requires several calls).
- **Templates:** for repeated tasks, a prompt with variables (`{{topic}}`, `{{audience}}`) guarantees consistency. Mark the variables unambiguously.
- **Token management:** remove pleasantries and repetition; with very long documents process by sections; group related queries with clear separators.
