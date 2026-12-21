# Prompt: signal audit (second pass)

Run as a separate call that sees **only** the claim and the quote, not the first pass's reasoning.

```
For each row below, decide whether the quoted sentence, on its own, supports the claim.

{rows: signal_id | claim | quote | url}

Answer per row:
- SUPPORTED: the quote clearly states it
- PARTLY: the quote suggests it but leaves out a key part (say which)
- NOT SUPPORTED: the quote does not say this (say why)
Do not use outside knowledge. Be strict: a plan or "coming soon" is not a launch.
```

Only SUPPORTED rows go to the human review queue as candidates. PARTLY rows go with a warning. A person still opens every source.
