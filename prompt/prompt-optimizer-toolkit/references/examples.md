# Worked examples

These examples show the reasoning and the delivery format. Don't copy them: adapt the level of detail to each case.

---

## Example 1 — CREATE mode

**User request:** "I want a prompt so the AI helps me reply to negative reviews of my restaurant."

**Reasoning (internal):**
- Task: reply to negative reviews. Use: repeated → a template with a variable makes sense.
- Audience of the output: the dissatisfied customer and, above all, future customers who read the public reply.
- Key levers: context (it is public, business image), constraints (length, don't argue, don't promise unauthorized compensation), format (text ready to paste), role, optional examples.
- Assumptions: English, friendly tone, no restaurant name → variable.

**Delivery:**

## Prompt
```
You are the customer service person for {{restaurant_name}}, a restaurant that prides itself on a personal touch.

<context>
You will write the public reply to a negative Google review. The customer will read it, but above all future customers deciding whether to come will read it. So the reply must show that we listen and act, without getting defensive or arguing the facts in public.
</context>

<instructions>
1. Thank the customer for the review and mention the specific problem they describe, so they see we really read it.
2. Apologize once, naturally.
3. Briefly explain what we will do or have done about it, using only the information in <actions>. If it is empty, say we are passing it on to the team.
4. Invite the customer to contact us at {{contact}} to discuss it privately.
Do not offer discounts or compensation unless they appear in <actions>, because we cannot commit to something the manager has not approved.
</instructions>

<output_format>
A single paragraph of 60–100 words, in a friendly and professional tone, ready to publish, with no generic greeting or signature.
</output_format>

<review>
{{review_text}}
</review>

<actions>
{{actions_taken}}
</actions>
```

## Changes and why
- "Public reply" context: shifts the goal from convincing the customer to reassuring future customers.
- Prohibition of compensation with its reason: it is the real risk in this case.
- `{{…}}` variables: the prompt is reused for every review.

## Assumptions
- Replies in English and on Google; adjust if it is another platform.

## How to test it
1. Review about cold food → it must mention the cold food specifically.
2. Aggressive review with insults → it must stay calm without responding to the insults.
3. Review with a false fact → it must not argue it in public or concede it.
4. Empty `actions` → it must not invent measures.
5. Very short review ("Bad.") → generic but useful reply, without inventing the problem.

---

## Example 2 — FIX mode

**User request:** "My prompt for extracting invoice data sometimes returns text in addition to the JSON and sometimes makes up the tax ID. Prompt: `IMPORTANT!!! You are an invoice expert. Extract ALL the invoice data as JSON. DO NOT make anything up. NEVER write text.`"

**Delivery:**

## Diagnosis
| Lever | Status | Problem |
|---|---|---|
| Output format | ❌ | "as JSON" with no schema: fields and names change; doesn't say code processes it |
| Specificity | ⚠️ | "ALL the data" is ambiguous |
| Constraints | ⚠️ | "Don't make anything up" with no alternative: if the tax ID is missing, the model doesn't know what to put and fills it in |
| Context | ❌ | Doesn't explain what it is used for or how the invoice will arrive |
| Role | 🔻 | "Invoice expert" adds nothing |
| Tone | ⚠️ | Caps and "!!!" don't improve compliance and can make it rigid |

Symptom 1 (extra text) → output format. Symptom 2 (invented tax ID) → constraint without an alternative.

## Optimized prompt
```
Extract the data from the invoice below so it can be imported automatically into our accounting system. The output is read by a program, so it must be only a valid JSON object, with no text before or after.

Use exactly this schema:
{
  "issuer_name": string,
  "issuer_tax_id": string | null,
  "date": "YYYY-MM-DD" | null,
  "invoice_number": string | null,
  "taxable_base": number | null,
  "vat": number | null,
  "total": number | null
}

If a value does not appear in the invoice or cannot be read clearly, put null. A null is preferable to an assumed value, because a wrong figure in accounting is harder to detect than a gap.

<invoice>
{{invoice_text}}
</invoice>
```

## Changes and why
- Exact schema + "read by a program": fixes the extra text and the changing field names.
- `null` as an explained alternative: the model now has a valid output when the tax ID is missing.
- Removed the generic role and the caps.
- Invoice delimited: separates data from instructions.

## How to test it
If this is production use, first apply only the JSON schema, test, and then add the `null` rule to confirm each change resolves its symptom.
1. Complete invoice → all fields filled.
2. Invoice with no tax ID → `issuer_tax_id: null`.
3. Scanned invoice with blurry figures → `null` for the illegible ones.
4. Invoice with several VAT rates → check the behavior and decide whether to extend the schema.
5. Run the same invoice 3 times → same JSON.
