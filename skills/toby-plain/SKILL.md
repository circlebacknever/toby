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

Rewrite the text the user selects, or your previous reply if they didn't select any text. Put the result in chat unless they ask you to edit a file.

Start with what the reader sees. Explain the usual case before exceptions. Follow one example in order if the cause is hard to see.

- Give each paragraph one point. Add a sentence if the reader would have to guess why one step follows another.
- Say who does what. For example, `The server cancels the token.`
- Replace jargon with everyday words. Explain any technical term the reader needs to recognize or type.
- Keep the original facts, numbers, warnings, limits and open questions. Cut sentences that repeat a point.

See `../toby-voice/references/plain-language-examples.md` for sample rewrites.
