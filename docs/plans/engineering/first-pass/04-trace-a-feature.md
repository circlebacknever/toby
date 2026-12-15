# Trace a feature

C4 lets a fresh developer locate a change, predict its effects, and verify the result in the rendered application.

## Steps

- [x] Create `evals/execution_cases/reader/` and extend `evals/test_first_pass.py`. Include a streamed response, a reusable control on two screens, a format change, cancellation, and a malformed chunk.
- [x] Register the check in `evals/first_pass.py` and document the expected layouts and trial questions in `evals/suites/first-pass.md`.
- [x] Edit `skills/toby-swd-clarity/SKILL.md` and its `references/comments.md`. Trace the normal path, rejection, and first write in the body. Simplify nested conditions and misleading names. Explain the mechanism or consequence behind a surprising choice. Remove stale comments and references to authority that leave the reason unclear.
- [x] Edit `skills/toby-refactor/SKILL.md` and `skills/toby-swd-warning-signs/SKILL.md`. Accept evidence that a fresh reader predicts the result correctly even if line count rises. Remove helpers that force a reader to jump between files to reconstruct one operation.
- [x] Edit `skills/toby-swd-modules/references/web.md` and `mobile.md` there. Separate reusable primitives and design tokens from feature orchestration. Keep the format definition near its parser. Show how an existing library handles partial data before recommending a custom parser.
- [x] Edit `skills/toby-swd-docs/SKILL.md`, `skills/toby-explain/SKILL.md`, and `skills/toby-voice/SKILL.md`. Explain how to make the next change and what could break. Keep each plan line useful to an implementer or later reader.
- [x] Edit `skills/toby-swd-e2e/SKILL.md` and `skills/toby-artifact-style/references/components.md`. Exercise the screen during its slice, including keyboard use, loading, failure, retry, and cancellation. Compare rendered states with the supplied reference.

## Verification

I ran `python3 -B evals/first_pass.py check reader` with Node.js 24 and the installed Playwright and Chromium. The [stream checks](../../../../evals/execution_cases/reader/reader.test.mjs) and the [offline browser check](../../../../evals/execution_cases/reader/browser.cjs) passed.

- The first run wrote a second record after cancellation. The [parser](../../../../evals/execution_cases/reader/stream.mjs) now checks before each write. The tests split the input at every byte, including inside `é`. Both formats work with the same consumer. A bad record leaves the first note intact and stops further writes.
- The first [control](../../../../evals/execution_cases/reader/shared/control.mjs) imported the log screen and failed in isolation. Crew now loads the control without the log or parser. The test also tries the broken import.
- The loading screen told the user to refresh while the button said Cancel. At 360 px, some row numbers wrapped and shifted the text. I reproduced both problems with failing assertions. Both checks now pass at 360 px and 1120 px.
- I used Tab, Enter, and Space to check visible focus, cancellation, failure after one note, and retry without duplicates. The run saved five states per width in `evals/results/first-pass/reader/`. The [trial guide](../../../../evals/suites/first-pass.md) lists the expected layouts.

Both versions of the write function produced the same trace. The [proposed trial procedure](07-compare-first-attempts.md) asks a fresh reader to predict the writes and failure state without seeing the author's explanation. That comparison still needs trial approval.

Stop after Trace a feature and wait for confirmation.
