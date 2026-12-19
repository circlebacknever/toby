---
name: toby-plain
description: >-
  Rewrite the previous reply or a file in plain English.
  Trigger only when the user explicitly invokes the `/toby-plain` command.
  Use toby-explain for questions about how something works and toby-voice
  for general help with wording.
disable-model-invocation: true
argument-hint: "[optional file path or note]"
---

# Toby Plain

Rewrite the text the user points to. If they don't specify any text, rewrite your previous reply. Reply in chat unless the user asks you to edit a file.

Lead with what the reader sees. If the cause needs explanation, follow one example in the order it happens.

- Keep one point per paragraph. Use a second sentence when it helps explain the cause or consequence.
- Say who does what. For example, `The server cancels the token.`
- Replace jargon with everyday words. Explain any technical term the reader needs to recognize or type.
- Keep the original facts, numbers, warnings, limits and open questions. Cut sentences that repeat a point.

See `../toby-voice/references/plain-language-examples.md` for sample rewrites.
