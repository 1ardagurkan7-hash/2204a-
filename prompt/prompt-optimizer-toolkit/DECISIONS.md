# Decision log - prompt-optimizer

| ID | Date | Decision | Justification | Verified |
|---|---|---|---|---|
| D-01 | 2026-11-26 | Content taken from a supplied `prompt-optimizer.skill` archive with no rules added | Source authored elsewhere; this repo only adapts it | Yes: archive was identical to the already-synced copy; scanned for risky patterns (curl, eval, sudo, credentials, override instructions) and found none |
| D-02 | 2026-11-26 | Translated from Spanish to English, including the frontmatter `description` | User request | Yes: no Spanish file names or stale references remain |
| D-03 | 2026-11-26 | Files renamed: `palancas.md` → `levers.md`, `ejemplos.md` → `examples.md`, `otros_modelos.md` → `other_models.md`, `plantilla_prompt.md` → `prompt_template.md` | File names are part of the content and should be English too | Yes: `grep` for the old names returns nothing |
| D-04 | 2026-11-26 | Example variables and JSON schema keys translated (`{{restaurant_name}}`, `issuer_tax_id`, `taxable_base`, `vat`) | Examples are illustrative; English keys stay consistent with the English prompt | n/a |
| D-05 | 2026-11-26 | Claim in `references/claude.md` that `budget_tokens` is deprecated and errors on recent models kept as supplied | Not part of the translation task | No: not checked against Anthropic's documentation |

## Open verification
- Trigger reliability of the `description` not measured.
- `budget_tokens` and `prefill` statements in `references/claude.md` unverified against current documentation.
