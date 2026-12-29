# Base prompt template

A starting point, not a form. Remove the sections that add nothing to the specific task and adapt the delimiters to the target model (XML tags for Claude; markdown headings work well in almost any model).

Recommended order: role → context → long documents/data → instructions → format → examples → input/final question. With long documents, the question always goes last.

```
[ROLE — one or two sentences, specific]
You are <specific role> who <for whom / in what situation>.

<context>
[Who will use the output, for what, and why it matters. Necessary background.]
</context>

<documents>
[Long data or documents, each with its source. Omit if there are none.]
</documents>

<instructions>
[The task, specific and with a success criterion.
Numbered steps if order matters.
Each important instruction with its why.
What to do if information is missing or there is ambiguity.]
</instructions>

<output_format>
[Exact structure of the response: sections, length, JSON with fields and types, etc.
Phrased in positive terms.]
</output_format>

<examples>
<example>
[Example input → expected output. 1 to fix the format; 3–5 varied to fix the style/pattern.]
</example>
</examples>

<input>
{{variable_input}}
</input>
```

## Minimal version (simple tasks)

For one-off tasks the full structure is not needed. This is enough:

```
[Specific task] for [audience/purpose], because [reason].
[Format and length].
[One key constraint, if any].
```

Example: "Summarize the article below in 3 bullets of at most 20 words for a CFO who will decide whether to renew with this vendor; focus on the risks, not the methodology."
