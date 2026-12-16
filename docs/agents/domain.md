# Domain Docs

How engineering skills should consume Kyron's domain documentation.

## Before exploring domain behavior

- Read root `GLOSSARY.md` when it exists.
- Read `docs/adr/` decisions relevant to the area being changed.
- This is a single-context repo; there are no context-specific ADR directories.

If these files don't exist, proceed without treating their absence as a blocker. Create them when a domain term is resolved or a durable architectural decision is made.

## File layout

- `GLOSSARY.md`: domain vocabulary only, with no implementation details.
- `docs/adr/`: durable decisions that are hard to reverse, surprising without context, and made by choosing between real alternatives.

## Vocabulary and decisions

Use glossary terms consistently in issue titles, hypotheses, tests, and proposals. If a needed term is missing, identify the gap rather than silently inventing a synonym.

When a proposed change conflicts with a relevant ADR, surface the conflict instead of silently overriding the decision.
