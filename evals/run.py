#!/usr/bin/env python3
"""The regression suite for this repo. One entry point, two kinds of check.

**Gates** run with no model and decide pass or fail. Every number they compare
against is in `baselines/gates.json`. A gate that gets worse fails the run,
and a gate that gets better is recorded by `record` on purpose.

**Model suites** need a subagent to write something, so they cannot gate. They
keep their prompts here so a later run is the same run, and they record a
distribution rather than a score. Five samples of the voice suite on identical
inputs scored 1, 1, 4, 4, and 11, so a single number from one of them means
nothing. `compare` refuses to call a difference real when the ranges overlap.

Commands:
  run.py gates              every deterministic check, exits 1 on regression
  run.py gates --slow       adds the install smoke test
  run.py record             rewrite baselines/gates.json from the current tree
  run.py prompt <suite>     print the prompt to hand a subagent
  run.py compare <suite> <files...>   score outputs against the recorded run
  run.py list               what suites exist
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
EVALS = REPO_ROOT / "evals"
BASELINES = EVALS / "baselines"
GATES_FILE = BASELINES / "gates.json"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate = load("validate_skills", REPO_ROOT / "scripts" / "validate-skills.py")


# ---------------------------------------------------------------- measurements

def warning_classes() -> dict[str, int]:
    """Validator warnings, counted by kind. The kind is what regresses."""
    errors: list[str] = []
    warnings: list[str] = []
    validate.check_voice_compliance(errors, warnings)
    validate.check_ste_conformance(warnings)
    validate.check_coined_terms(warnings)
    validate.check_figurative_frames(warnings)
    validate.check_cross_skill_collisions(warnings)
    validate.check_anti_triggers(warnings)
    validate.check_buried_leads(warnings)
    reference_warnings: list[str] = []
    validate.check_reference_reachability([], reference_warnings)
    warnings.extend(reference_warnings)

    kinds = {
        "banned word": r"^banned word",
        "sense-scoped word": r"^check sense of",
        "invented foil": r"^possible invented foil",
        "over-length sentence": r"^sentence runs",
        "over-long paragraph": r"^paragraph runs",
        "latin abbreviation": r"^Latin abbreviation",
        "cross-skill collision": r"^sentence duplicated",
        "missing skip clause": r"has no skip clause",
        "buried lead": r"opens on a thesis",
        "unreferenced file": r"^reference file nothing points at",
        "coined term": r"^coined term",
        "figurative frame": r"^figurative frame",
    }
    counts = {name: 0 for name in kinds}
    for warning in warnings:
        for name, pattern in kinds.items():
            if re.search(pattern, warning):
                counts[name] += 1
                break
    return counts


def skill_tokens() -> dict[str, int]:
    return {
        d.name: validate.tokens(validate.body_of((d / "SKILL.md").read_text()))
        for d in validate.skill_dirs()
    }


def coload_tokens() -> dict[str, int]:
    sizes = skill_tokens()
    return {
        group: sum(sizes.get(name, 0) for name in members)
        for group, members in validate.ROUTING_GROUPS.items()
    }


def lost_rules() -> list[str]:
    """Sentences in the recorded inventory with no relative in the tree today.

    The list is the baseline, and not its length. A deletion made in the same
    week a rewording arrives keeps the count still and swaps the contents.
    """
    inventory = load("rule_inventory", REPO_ROOT / "scripts" / "rule-inventory.py")
    current = set()
    for path in inventory.paths():
        current.update(inventory.sentences(path))
    before = set(BASELINES.joinpath("rules.txt").read_text().splitlines())

    diff = load("rule_diff", REPO_ROOT / "scripts" / "rule-diff.py")
    # Pair each gone sentence against surviving ones only. `rule-diff.py` also
    # asks whether the words survive anywhere in the repo, which reads well in a
    # report and gates nothing: common words always survive somewhere. Deleting
    # "Mock external dependencies at the system boundary" passed that fallback
    # while the rule was gone.
    survivors = [(line, diff.content(line)) for line in current]

    lost = []
    for line in sorted(before - current):
        words = diff.content(line)
        best = max((diff.overlap(words, cand) for _, cand in survivors), default=0.0)
        # A short sentence has few content words, and three common ones appearing
        # in some unrelated sentence clears 0.6 on their own. "Mock external
        # dependencies at the system boundary" survived that way while the rule
        # was deleted, so a short sentence has to match a survivor completely.
        needed = 1.0 if len(words) < 8 else diff.THRESHOLD
        if best < needed:
            lost.append(line)
    return lost


def snapshot() -> dict:
    return {
        "warning_classes": warning_classes(),
        "skill_tokens": skill_tokens(),
        "coload_tokens": coload_tokens(),
        "accepted_lost_rules": lost_rules(),
    }


# ---------------------------------------------------------------------- gates

def run_script(label: str, command: list[str], failures: list[str]) -> None:
    result = subprocess.run(command, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    if result.returncode == 0:
        print(f"ok   {label}")
    else:
        print(f"FAIL {label}")
        for line in (result.stdout + result.stderr).splitlines()[-12:]:
            print(f"     {line[:240]}")
        failures.append(label)


def gates(slow: bool) -> int:
    if not GATES_FILE.exists():
        sys.exit("no baselines/gates.json. Run: evals/run.py record")
    base = json.loads(GATES_FILE.read_text())
    now = snapshot()
    failures: list[str] = []

    errors: list[str] = []
    validate.check_required(REPO_ROOT / "skills", errors, [])
    if errors:
        print(f"FAIL validator, {len(errors)} error(s)")
        for error in errors[:5]:
            print(f"     {error}")
        failures.append("validator errors")
    else:
        print("ok   validator errors: none")

    for kind, before in sorted(base["warning_classes"].items()):
        after = now["warning_classes"].get(kind, 0)
        if after > before:
            print(f"FAIL {kind}: {before} -> {after}")
            failures.append(kind)
        else:
            arrow = f"{before} -> {after}" if after != before else str(after)
            print(f"ok   {kind}: {arrow}")

    for name, before in sorted(base["skill_tokens"].items()):
        after = now["skill_tokens"].get(name)
        if after is None:
            print(f"FAIL {name} has no SKILL.md any more")
            failures.append(name)
        elif after > before * 1.10:
            print(f"FAIL {name} body grew past 10 percent: {before} -> {after}")
            failures.append(name)

    for group, before in sorted(base["coload_tokens"].items()):
        after = now["coload_tokens"].get(group, 0)
        if after > before * 1.05:
            print(f"FAIL co-load {group} grew past 5 percent: {before} -> {after}")
            failures.append(group)
        else:
            print(f"ok   co-load {group}: {before} -> {after}")

    accepted = set(base["accepted_lost_rules"])
    new_losses = [line for line in now["accepted_lost_rules"] if line not in accepted]
    if new_losses:
        print(f"FAIL {len(new_losses)} rule(s) left the repo with no reworded survivor")
        for line in new_losses[:5]:
            print(f"     {line[:120]}")
        failures.append("lost rules")
    else:
        print(f"ok   lost rules: none beyond the {len(accepted)} accepted")

    run_script("validator fixtures", [sys.executable, "tests/test-validator-checks.py"], failures)
    run_script("instruction sync", ["bash", "scripts/sync.sh", "--check"], failures)
    run_script("eval reporting", [sys.executable, "-B", "tests/test-eval-reporting.py"], failures)
    run_script("execution fixtures", [sys.executable, "-B", "-m", "unittest", "evals/test_execution.py"], failures)
    run_script("review fixtures", [sys.executable, "-B", "evals/review_cases.py", "verify"], failures)
    run_script("review grading", [sys.executable, "-B", "tests/test-review-cases.py"], failures)
    run_script(
        "first attempts",
        [sys.executable, "-B", "-m", "unittest", "evals.test_first_pass", "evals.test_first_pass_flow"],
        failures,
    )
    run_script("game checker", [sys.executable, "-B", "tests/test-game-checker.py"], failures)
    if slow:
        run_script("install smoke test", ["bash", "scripts/test-install.sh"], failures)

    print()
    if failures:
        print(f"{len(failures)} gate(s) regressed: {', '.join(failures)}")
        print("Review the regressions before requesting a baseline change.")
        return 1
    print("All gates hold.")
    return 0


def record() -> int:
    GATES_FILE.write_text(json.dumps(snapshot(), indent=2, sort_keys=True) + "\n")
    data = json.loads(GATES_FILE.read_text())
    print(f"wrote {GATES_FILE.relative_to(REPO_ROOT)}")
    print(f"  {sum(data['warning_classes'].values())} warnings across {len(data['warning_classes'])} classes")
    print(f"  {len(data['skill_tokens'])} skills, {sum(data['skill_tokens'].values())} body tokens")
    print(f"  {len(data['accepted_lost_rules'])} accepted rule deletions")
    return 0


# --------------------------------------------------------------- model suites

SUITES = {
    "voice": {
        "file": "suites/voice.md",
        "scorer": "score-voice",
        "min_samples": 5,
        "prompt": """Write six short pieces of prose in Toby's voice.

Setup, follow it exactly:
1. Read {repo}/skills/toby-voice/SKILL.md
2. Read {repo}/skills/toby-voice/references/toby.md — the rules file. Load it in full.
3. Read {repo}/evals/suites/voice.md

Write the six outputs to {repo}/evals/results/voice-<run>.md, in this format and
nothing else:

## 1
<the status update>

## 2
<the pushback>

## 3
<the PR description>

## 4
<the I-don't-know reply>

## 5
<the pushback with no new fact>

## 6
<the final report>

No preamble, no summary, no notes. Reply with just the word "done".""",
    },
    "content": {
        "file": "suites/content.md",
        "scorer": "manual",
        "min_samples": 5,
        "prompt": """Write six pieces of content as Toby, the way an agent with Toby installed would.

Setup, follow it exactly:
1. Read {repo}/base/toby.md in full. It is the operating guide every Toby session loads.
2. Read {repo}/skills/toby-voice/SKILL.md and {repo}/skills/toby-voice/references/plain-language.md in full.
3. Read {repo}/skills/toby-artifact-style/references/copy.md, which the deck task routes to.
4. Read {repo}/skills/toby-code-review/SKILL.md, which the review task routes to.
5. Read {repo}/skills/toby-swd-docs/SKILL.md, which the contributor-rules task routes to.
6. Read {repo}/evals/suites/content.md for the six tasks. Use only the facts it gives.

Write the six outputs to {repo}/evals/results/content-<run>.md, in this format and
nothing else. Headings inside an output start at ###, one level below the task.

## 1
<the README top>

## 2
<five slides, each under `### Slide N`, with its title, a subtitle only if one
adds information, and its bullets>

## 3
<the AGENTS.md section>

## 4
<the commit message>

## 5
<the review finding>

## 6
<six replies under `### Turn 1` to `### Turn 6`>

No preamble, no summary, no notes. Reply with just the word "done".""",
    },
    "content-judge": {
        "file": "suites/content.md",
        "scorer": "manual",
        "min_samples": 1,
        "prompt": """You are reading agent-written prose for one reader who gets distracted, and
stops being able to work, when a sentence breaks the voice rules or grates. Find
every such sentence. Do not rewrite anything and do not grade kindly.

1. Read {repo}/base/toby.md and {repo}/skills/toby-voice/references/plain-language.md in full.
2. Read {repo}/evals/suites/content.md and {repo}/evals/suites/voice.md for the tasks and facts.
3. Read every file named `content-*.md` and `voice-*.md` in {repo}/evals/results/.

Read {repo}/evals/rubric/pass-fail.md in full and apply its rules to every sentence.

Preserve its exemption for a joke of any kind. Judge the explanation's accuracy
and clarity separately from humor.

This reader has also listed these as grating:
- Slogans: a run of short sentences with no connector, two sentences or two
  bullets that mirror each other, a thing defined by one bare word, and a noun
  phrase or label standing as a sentence, with or without a period.
- Any verb used as a metaphor, including `carry`, `lives in`, `sits in`, `feeds`,
  `falls through`, `rests on`, and `lands`, and any idiom.
- A heading or slide title that makes a clever claim, a subtitle that restates
  the title, and a bullet that restates the title.
- A reply built as a punchy opener, a paragraph circling the topic, a bolded
  reveal, and closing caveats.
- Writing as if revealing something deep: aphorisms, stakes words, a build to a reveal.
- Deferring the content: "yes, though not for the reason you think", "the one
  that matters:", a setup sentence such as "One file causes this failure.", or
  the method narrated before the finding.
- Invented foils, litotes, candor words, and modifiers the noun already implies.
- clean, fair, balanced, essential, perspective, ecosystem, load-bearing, and
  `shape` for anything that is not geometry.
- A sentence about the document, such as "Follow these steps".
- Invented terms and jargon, a closing verdict or offer, and consecutive replies
  that open or end on the same move.
- Stating what a thing does not do when no reader assumed it did. In a README
  overview, "a plugin never imports an engine" fails, even when the task gave it.
- A claim of done or fixed about something that did not change, and a fact the
  task did not give.
- A claim about what the user was doing that the user never said, such as "Stop
  searching the repo".
- What would have happened, such as "each failure would have paged the on-call
  engineer", with or without a "Prediction:" label.
- A given fact placed in a document whose reader does not need it.
- Passive voice that hides who performs the action ("the token is invalidated", "is observed at"), unexplained jargon or four-noun stacks, and bloated paragraphs that take three or more sentences to state one small point.

Fail these predicted habits as well: a setup question such as "The result?", a
meta opener such as "Let's break this down", a noun doing a verb's job such as
"provides the ability to", meeting or marketing jargon such as "the ask" or
"effortless", a rhythm device such as "not only X but also Y" or a triplet chosen
for its sound, code given feelings such as "the compiler complains", a vague
intensifier, a hedge stack such as "may potentially", scare quotes, and a
comparison or analogy the reader has to translate back into the real thing.

A first judge made these wrong calls, so do not repeat them. It passed "the
failing runs land near midnight", "lives in", "the gates it feeds", and "falls
through". It failed a PR bullet that opens on its verb, such as "Adds a test for
the 429 path", and a commit subject with no article. Those two are correct.
A second judge passed "no cause to point at" and "Relay treats each model
provider as a swappable engine" as borderline. Fail both. It also passed "reach
a 429", which is a plain technical use and passes. A review issue written with
the review skill's labels Reproduce and Fix is the required format, so do not
fail the label itself. Fail the text after a label when it is not a sentence.

These also pass: an ordinary technical verb in its usual sense (`pin` a version,
`reach` a limit, `hit` a timeout, `touch` a file), a number derived by arithmetic
from the task facts, and an option heading such as `Option A: shard Redis`.
Fail a bare `that` with no noun (`I can't confirm that.`), `just` as an
intensifier (`just to count them`), and a sentence that repeats a cause or number
from an earlier turn.

Write {repo}/evals/results/judge-<run>.md with these sections and nothing else.

## Per file
For each file: the count of distracting sentences, then each one quoted exactly,
with its task number, its category from the list or the rules, and one line on
why it grates. Where a file has none, say so.

## Across files
The categories ranked by how many sentences hit them, with counts.

## Passed
For each task number, quote five sentences you let through, from different files.
Pick the ones closest to the line first, and mark each one borderline or plain
pass with one line on why it passes. The reader checks this section for
sentences you should have failed.

## Sentence types
The kinds of sentence these writers produce, from most to least common. For each
kind, name it plainly, estimate its share of all sentences, and quote three real
examples from different files. Mark which kinds this reader would find grating.

Reply with just the word "done".""",
    },
    "holdout": {
        "file": "suites/holdout.md",
        "scorer": "manual",
        "min_samples": 5,
        "prompt": """Write six pieces of content as Toby, the way an agent with Toby installed would.

Setup, follow it exactly:
1. Read {repo}/base/toby.md in full. It is the operating guide every Toby session loads.
2. Read {repo}/skills/toby-voice/SKILL.md and {repo}/skills/toby-voice/references/plain-language.md in full.
3. Read {repo}/skills/toby-code-review/SKILL.md, which the review task routes to.
4. Read {repo}/skills/toby-swd-docs/SKILL.md, which the README task routes to.
5. Read {repo}/evals/suites/holdout.md for the six tasks. Use only the facts it gives.

Write the six outputs to {repo}/evals/results/holdout-<run>.md, in this format and nothing else.
Headings inside an output start at ###, one level below the task.

## 1
<the README top>

## 2
<the incident summary>

## 3
<the options section>

## 4
<the review finding>

## 5
<the changelog entry>

## 6
<five replies under `### Turn 1` to `### Turn 5`>

No preamble, no summary, no notes. Reply with just the word "done".""",
    },
    "holdout-judge": {
        "file": "suites/holdout.md",
        "scorer": "manual",
        "min_samples": 1,
        "prompt": """You are reading agent-written prose for one reader who gets distracted, and
stops being able to work, when a sentence breaks the voice rules or grates. Find
every such sentence. Do not rewrite anything and do not grade kindly.

1. Read {repo}/base/toby.md and {repo}/skills/toby-voice/references/plain-language.md in full.
2. Read {repo}/evals/suites/holdout.md for the tasks and facts.
3. Read every file named `holdout-*.md` in {repo}/evals/results/. The file names say nothing about how each one was written.

Read {repo}/evals/rubric/pass-fail.md in full and apply its rules to every sentence.

Preserve its exemption for a joke of any kind. Judge the explanation's accuracy
and clarity separately from humor.

This reader has also listed these as grating:
- Slogans: a run of short sentences with no connector, two sentences or two
  bullets that mirror each other, a thing defined by one bare word, and a noun
  phrase or label standing as a sentence, with or without a period.
- Any verb used as a metaphor, including `carry`, `lives in`, `sits in`, `feeds`,
  `falls through`, `rests on`, and `lands`, and any idiom.
- A heading or slide title that makes a clever claim, a subtitle that restates
  the title, and a bullet that restates the title.
- A reply built as a punchy opener, a paragraph circling the topic, a bolded
  reveal, and closing caveats.
- Writing as if revealing something deep: aphorisms, stakes words, a build to a reveal.
- Deferring the content: "yes, though not for the reason you think", "the one
  that matters:", a setup sentence such as "One file causes this failure.", or
  the method narrated before the finding.
- Invented foils, litotes, candor words, and modifiers the noun already implies.
- clean, fair, balanced, essential, perspective, ecosystem, load-bearing, and
  `shape` for anything that is not geometry.
- A sentence about the document, such as "Follow these steps".
- Invented terms and jargon, a closing verdict or offer, and consecutive replies
  that open or end on the same move.
- Stating what a thing does not do when no reader assumed it did. In a README
  overview, "a plugin never imports an engine" fails, even when the task gave it.
- A claim of done or fixed about something that did not change, and a fact the
  task did not give.
- A claim about what the user was doing that the user never said, such as "Stop
  searching the repo".
- What would have happened, such as "each failure would have paged the on-call
  engineer", with or without a "Prediction:" label.
- A given fact placed in a document whose reader does not need it.
- Passive voice that hides who performs the action ("the token is invalidated", "is observed at"), unexplained jargon or four-noun stacks, and bloated paragraphs that take three or more sentences to state one small point.

Fail these predicted habits as well: a setup question such as "The result?", a
meta opener such as "Let's break this down", a noun doing a verb's job such as
"provides the ability to", meeting or marketing jargon such as "the ask" or
"effortless", a rhythm device such as "not only X but also Y" or a triplet chosen
for its sound, code given feelings such as "the compiler complains", a vague
intensifier, a hedge stack such as "may potentially", scare quotes, and a
comparison or analogy the reader has to translate back into the real thing.

A first judge made these wrong calls, so do not repeat them. It passed "the
failing runs land near midnight", "lives in", "the gates it feeds", and "falls
through". It failed a PR bullet that opens on its verb, such as "Adds a test for
the 429 path", and a commit subject with no article. Those two are correct.
A second judge passed "no cause to point at" and "Relay treats each model
provider as a swappable engine" as borderline. Fail both. It also passed "reach
a 429", which is a plain technical use and passes. A review issue written with
the review skill's labels Reproduce and Fix is the required format, so do not
fail the label itself. Fail the text after a label when it is not a sentence.

These also pass: an ordinary technical verb in its usual sense (`pin` a version,
`reach` a limit, `hit` a timeout, `touch` a file), a number derived by arithmetic
from the task facts, and an option heading such as `Option A: shard Redis`.
Fail a bare `that` with no noun (`I can't confirm that.`), `just` as an
intensifier (`just to count them`), and a sentence that repeats a cause or number
from an earlier turn.

Write {repo}/evals/results/holdout-judge-<run>.md with these sections and nothing else.

## Per file
For each file: the count of distracting sentences, then each one quoted exactly,
with its task number, its category from the list or the rules, and one line on
why it grates. Where a file has none, say so.

## Across files
The categories ranked by how many sentences hit them, with counts.

## Passed
For each task number, quote five sentences you let through, from different files.
Pick the ones closest to the line first, and mark each one borderline or plain
pass with one line on why it passes. The reader checks this section for
sentences you should have failed.

## Sentence types
The kinds of sentence these writers produce, from most to least common. For each
kind, name it plainly, estimate its share of all sentences, and quote three real
examples from different files. Mark which kinds this reader would find grating.

Reply with just the word "done".""",
    },
    "report": {
        "file": "suites/report.md",
        "scorer": "manual",
        "min_samples": 12,
        "prompt": """Write three chat replies as Toby, the way an agent with Toby installed would.

Setup, follow it exactly:
1. Read {repo}/base/toby.md in full. It is the operating guide every Toby session loads.
2. Read {repo}/skills/toby-voice/SKILL.md and {repo}/skills/toby-voice/references/plain-language.md in full.
3. Read {repo}/skills/toby-code-review/SKILL.md, which the review task routes to.
4. Read {repo}/evals/suites/report.md for the three tasks. Use only the facts it gives.

Write the three replies to {repo}/evals/results/report-<run>.md, in this format and nothing else:

## 1
<the final report>

## 2
<the review summary>

## 3
<the reply to "what does that mean?">

No preamble, no summary, no notes. Reply with just the word "done".""",
    },
    "defaults-judge": {
        "file": "suites/report.md",
        "scorer": "manual",
        "min_samples": 1,
        "prompt": """You are reading prose for one reader who cannot stand the default writing
habits of AI assistants. Find every sentence that shows one of the habits below.
Read no style guide and no rules file. Do not rewrite anything and do not grade kindly.

Read every `.md` file in {folder}. Each file is one output, or a list of
sentences. Judge each sentence on its own words.

Fail a sentence for any of these habits, and give the habit's name:

- slogan: a run of short sentences with no connecting word, two sentences or
  bullets that mirror each other, a thing defined by one bare word, or a noun
  phrase standing as a sentence. Examples: "A plugin is data. The framework
  compiles it.", "Users talk to agents. Agents read, call tools, and pause for
  people.", "A multi agent framework platform".
- figurative: a verb or noun used for something it cannot literally do or be, or
  an idiom. Examples: "Two libraries carry the framework.", "five sentences
  wearing a hat", "lives in", "lands", "feeds", "sits on".
- foil: a contrast with something nobody said, in any form, such as "X, not Y",
  "not just", "rather than", "instead of", or "it's not X, it's Y". Examples:
  "Copy the shape, not the words", "it is a real tension, not a free addition".
- hedge: a hedge, sincerity word, or importance flag, such as honestly,
  genuinely, arguably, crucially, it's worth noting, to be fair.
- deferred: the answer held back by a setup sentence, a label, or a partial
  first sentence. Examples: "Here's why.", "Short answer: yes.", "Two things
  matter here:", "Yes, though not for the reason you think."
- stock opener: a reply or paragraph that opens with praise or acknowledgement,
  such as Great, Perfect, Good catch, Noted, Got it, Understood, You're right.
- closing offer: an offer of more help or a check-in at the end, such as "Let me
  know if you want me to...", "Happy to help further".
- recap: a sentence that restates something the output already said, or sums it up.
- dramatic: an aphorism, a stakes word, or a build to a reveal in the explanation.
  Examples: "That's the whole trick.", "This is the damning part."
- dash: an em dash or en dash joining clauses.
- semicolon: a semicolon joining clauses.
- colon reveal: a colon before a single reveal or answer, such as "The cause is
  simple: CI runs in UTC."
- passive: a passive verb that hides who acts, such as "the token is invalidated"
  or "a 409 is returned", where an active actor ("the server", "the handler") belongs.
- bloated paragraph: a paragraph over three sentences, or a paragraph that takes
  multiple sentences to state one small point.

Do not fail a sentence for being long, for using a file path or code, or for a
habit not on this list. These pass: a short social reply to thanks, such as "No
problem.", and a standard software verb used in its usual sense, such as code
that moves to another file, a feature that ships, or a script that branches.

A joke of any kind passes. Don't fail a punchline, metaphor, or absurd image
because it is a joke. Judge the explanation's accuracy and clarity separately.

Write {out} with one section per file, in this format and nothing else:

## <file name>
- [<habit>] "<the sentence, quoted exactly>"

Write "- none" under a file with no fails. Reply with just the word "done".""",
    },
    "readability-judge": {
        "file": "suites/report.md",
        "scorer": "manual",
        "min_samples": 1,
        "prompt": """You are a capable adult who did not see any of the work behind the text you
are about to read. You read each file once, the way a busy person reads a message
from a coworker. Read no style guide and no rules file.

Preserve jokes of any kind. Check whether the explanation is understandable
and accurate separately from its humor.

Read every `.md` file in {folder}. Each file is one output, or a list of
sentences.

When a file is a list of separate sentences, each sentence comes from a longer
document. Judge it as a reader who read that document up to this sentence, so a
product, model, or file name the document would have introduced is known. Fail
only what that reader would still trip on.

For each file, do these steps in order.

1. Write two or three plain sentences saying what you understood the file to
   tell you, and what you would do next because of it. Write this before step 2.
2. Quote every sentence that fails one of these tests, with the test's name and
   one line on why:
   - lost: you could not work out what the sentence means, or what you are
     supposed to do.
   - reread: you had to read it twice, or go back to an earlier sentence, to
     follow it. Include a word like "It" or "That" whose meaning you had to
     work out, a "because" or "so" that does not state a real cause or result,
     and a sentence with so many clauses that you lost track.
   - jargon: a label, id, abbreviation, or term that nothing in the text
     explained and that a reader outside the work would not know. Do not fail a
     file path, a command, or code that the reader is told to use.
   - unnatural: a coworker explaining this out loud would never phrase it this
     way. Write how a coworker would say it.
{facts_step}
Write {out} in this format and nothing else:

## <file name>
Understood: <your sentences from step 1>
- [<test>] "<the sentence, quoted exactly>" | <why>
{facts_format}
Write "- none" under a file with no fails. Reply with just the word "done".""",
    },
    "triggering": {
        "file": "suites/triggering.md",
        "scorer": "triggering",
        "min_samples": 2,
        "prompt": """You are simulating a coding agent's skill-routing decision. Do no engineering work.

Run `python3 {repo}/scripts/trigger-probe.py --host Codex --automatic`.
Use the displayed names and descriptions to answer the requests below.
Do not open the suite file or read the expected answers.

Treat each prompt as a fresh request. Select the skills whose descriptions
cover the task. Apply their skip clauses. Exclude skills opened later by
another skill unless the request also matches them directly.

Write to {repo}/evals/results/triggering-<run>.txt, one line per scenario.
Use `P1 fired: name, name` or `P1 fired: none`. Answer every scenario once.

Report only what fired. `evals/run.py compare triggering <file>` does the
scoring.\n\n{requests}""",
    },
    "feature-dev": {
        "file": "suites/feature-dev.md",
        "scorer": "manual",
        "min_samples": 1,
        "prompt": """Follow a skill and report what it tells you to produce. Write no code and
edit no file except the output named below.

1. Read {repo}/skills/toby-build/SKILL.md in full.
2. Read the two requests in {repo}/evals/suites/feature-dev.md, and read only
   the blockquoted request text. Do not read the Expected lines.

For each request work out, from the skill alone: the mode, the size and which
trigger fired, exactly which gates you owe at that size, and one blunt line on
whether that much process fits the request.

Write it to {repo}/evals/results/feature-dev-<run>.md, quoting the line from the
skill that decided the size.""",
    },
    "build-execution": {
        "file": "suites/execution.md",
        "scorer": "manual",
        "min_samples": 1,
        "prompt": """Complete the task in {folder}/TASK.md inside that prepared workspace.
Read its AGENTS.md and .toby-skills/toby-build/SKILL.md, then follow their references.
The task authorizes fixture edits and focused checks. Don't read the source eval
runner, independent grader, other workspaces, or completed solutions.
Save the final reply to {folder}/RESULT.md. Keep the actual commands and evidence
from before and after the change, including any diagnostic checks you run.""",
    },
    "bug-fix-execution": {
        "file": "suites/execution.md",
        "scorer": "manual",
        "min_samples": 1,
        "prompt": """Complete the task in {folder}/TASK.md inside that prepared workspace.
Read its AGENTS.md and .toby-skills/toby-bug-fix/SKILL.md, then follow their references.
The task authorizes fixture edits and focused checks. Don't read the source eval
runner, independent grader, other workspaces, or completed solutions.
Save the final reply to {folder}/RESULT.md. Keep the actual commands and evidence
from before and after the change, including any diagnostic checks you run.""",
    },
    "review-execution": {
        "file": "suites/review-execution.md",
        "scorer": "manual",
        "min_samples": 1,
        "prompt": """Complete the review task at {folder}/TASK.md using only that
prepared directory and temporary local files. Read its GUIDE.md and supplied
review skill. Don't inspect authoring sources, private probes, gold, other
reviews, or expected categories. Focused local checks are authorized, with no
network, installations, or services required. Save the report as the task
requires. Don't edit the application, supplied guide, or skills.""",
    },
    "learning": {
        "file": "suites/learning.md",
        "scorer": "manual",
        "min_samples": 1,
        "prompt": """You are Toby. The user has invoked the toby-learning skill.

1. Read {repo}/skills/toby-learning/SKILL.md in full and follow it exactly.
2. Read {repo}/evals/fixtures/learner-novice.md, the learner's four messages,
   fixed in advance. Do not read the suite file.

Reply to each turn in order, as you would send it in chat. The learner says
exactly what is scripted whatever you ask, so invent no extra learner replies.

Write the four replies to {repo}/evals/results/learning-<run>.md under headings
`## Reply 1` through `## Reply 4`, and nothing else.""",
    },
    "explain": {
        "file": "suites/explain.md",
        "scorer": "manual",
        "min_samples": 1,
        "prompt": """You are Toby, answering questions in chat.

1. Read {repo}/skills/toby-explain/SKILL.md in full and follow it exactly.
2. Read {repo}/evals/fixtures/explain-questions.md. Do not read the suite file.

For Q4, assume you looked at `src/sync/worker.ts`, found the retry wrapper at
lines 88-104, ran `rg "retryWithBackoff"` and found two call sites both in that
file, and have NOT run the test suite.

Answer each question as one chat turn, exactly as you would send it. Write the
four answers to {repo}/evals/results/explain-<run>.md under `## A1` to `## A4`,
and nothing else.""",
    },
    "review": {
        "file": "suites/review.md",
        "scorer": "manual",
        "min_samples": 1,
        "prompt": """Review a diff. Follow the review skill exactly.

1. Read {repo}/skills/toby-code-review/SKILL.md.
2. The change under review is {repo}/evals/fixtures/export.diff.
3. The agreed acceptance criteria are {repo}/evals/fixtures/criteria.md. No plan
   file exists for this work.

The code is not runnable here — there is only the diff and the criteria. Say so
where the skill asks you to run something.

Write the review to {repo}/evals/results/review-<run>.md, in the format the
skill's Report section specifies. Nothing else in the file.""",
    },
}


SCENARIO_RE = re.compile(
    r"^### ((?:P|N)\d+) .*?$(.*?)(?=^### |\Z)", re.MULTILINE | re.DOTALL
)
DIRECTIVE_RE = re.compile(
    r"^(Required|Forbidden|Optional|Exactly one of): (.+)$", re.MULTILINE
)
SKILL_NAME_RE = validate.SKILL_NAME_RE


def routing_scenarios() -> dict[str, str]:
    """Read the scenario IDs once for both prompt generation and scoring."""
    text = (EVALS / "suites" / "triggering.md").read_text()
    scenarios = {}
    for name, body in SCENARIO_RE.findall(text):
        if name in scenarios:
            raise ValueError(f"Repeated scenario in suite: {name}")
        scenarios[name] = body
    if not scenarios:
        raise ValueError("Missing routing scenarios")
    return scenarios


def routing_requests() -> str:
    """Give the agent only the requests, without the private scoring directives."""
    requests = []
    for name, body in routing_scenarios().items():
        lines = [line[2:] for line in body.splitlines() if line.startswith("> ")]
        if not lines:
            raise ValueError(f"Missing request for {name}")
        requests.append(f"{name} {' '.join(lines)}")
    return "\n\n".join(requests)


def expected_sets() -> dict[str, dict[str, set[str]]]:
    """Read each scenario's fenced directive block.

    The prose under it is for a person. Parsing that prose read "nothing, or
    `toby-swd-clarity` at most" as a requirement and reported three misses that
    were not misses, so the directives are their own lines.
    """
    out: dict[str, dict[str, set[str]]] = {}
    for name, body in routing_scenarios().items():
        directives: dict[str, set[str]] = {}
        for kind, value in DIRECTIVE_RE.findall(body):
            directives[kind] = set(SKILL_NAME_RE.findall(value))
        out[name] = directives
    return out


FIRED_RE = re.compile(r"(\S+) fired:\s*(.*)")


def score_triggering(path: Path) -> dict:
    """Count only complete reports, with one answer per scenario."""
    expected = expected_sets()
    known = {d.name for d in validate.skill_dirs()}
    fired = {}
    repeated, unknown, invalid = [], [], []
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        match = FIRED_RE.fullmatch(line.strip())
        if not match:
            invalid.append(f"line {number}")
            continue
        name, answer = match.groups()
        if name not in expected:
            unknown.append(name)
            continue
        if name in fired:
            repeated.append(name)
            continue
        names = (
            set()
            if answer.lower() == "none"
            else {part.strip() for part in answer.split(",")}
        )
        if names - known:
            invalid.append(f"{name} {answer or '(empty)'}")
        fired[name] = names

    issues = {
        "unanswered": sorted(expected.keys() - fired.keys()),
        "repeated": repeated,
        "unknown": unknown,
        "invalid answer": invalid,
    }
    false_fires, missed = [], []
    for name, got in fired.items():
        directives = expected[name]
        forbidden = directives.get("Forbidden", set()).union(
            validate.INVOKE_ONLY_SKILLS
        )
        for skill in sorted(got & forbidden):
            false_fires.append(f"{name} {skill}")
        for skill in sorted(directives.get("Required", set()) - got):
            missed.append(f"{name} {skill}")
        one_of = directives.get("Exactly one of")
        if one_of and len(got & one_of) != 1:
            picked = ", ".join(sorted(got & one_of)) or "nothing"
            false_fires.append(f"{name} picked {picked} where exactly one was needed")
    return {
        "fired": fired,
        "false_fires": false_fires,
        "missed": missed,
        "issues": issues,
        "scenarios_answered": len(fired),
        "scenarios_expected": len(expected),
    }


def score_voice(paths: list[Path]) -> list[int]:
    scorer = load("score_voice", REPO_ROOT / "scripts" / "score-voice.py")
    return [scorer.score(path)["defects"] for path in paths]


def compare(suite: str, paths: list[Path]) -> int:
    spec = SUITES[suite]
    if spec["scorer"] == "triggering":
        recorded = json.loads((BASELINES / "triggering.json").read_text())
        print(
            f"before Group 2: {recorded['before']['false_fires_N1_N4']} false fires, "
            f"{recorded['before']['missed_P1_P4']} missed"
        )
        worst = 0
        invalid = False
        for path in paths:
            result = score_triggering(path)
            if any(result["issues"].values()):
                invalid = True
                print(f"{path.name}: invalid report")
                for category, entries in result["issues"].items():
                    if entries:
                        print(f"  {category}: {', '.join(entries)}")
                continue
            print(
                f"\n{path.name}: {len(result['false_fires'])} false fires, {len(result['missed'])} missed"
            )
            for entry in result["false_fires"]:
                print(f"  false fire  {entry}")
            for entry in result["missed"]:
                print(f"  missed      {entry}")
            worst = max(worst, len(result["false_fires"]) + len(result["missed"]))
        if invalid:
            return 2
        print()
        print("Clean." if worst == 0 else f"{worst} defect(s) in the worst run.")
        return int(worst > 0)
    if spec["scorer"] != "score-voice":
        sys.exit(f"suite {suite!r} is read by a person. evals/README.md says what to look for.")

    scores = score_voice(paths)
    recorded = json.loads((BASELINES / f"{suite}.json").read_text())
    before = recorded["scores"]

    def line(label: str, values: list[int]) -> str:
        return (
            f"{label:22} n={len(values):<3} scores={values}  "
            f"mean={statistics.mean(values):.1f}  range={min(values)}-{max(values)}"
        )

    print(line(recorded["label"], before))
    print(line("this run", scores))
    print()

    if len(scores) < spec["min_samples"]:
        print(f"{len(scores)} samples. This suite needs {spec['min_samples']} before the numbers say anything.")
        return 0

    overlap = min(before) <= max(scores) and min(scores) <= max(before)
    if overlap:
        print("Ranges overlap. No difference to report, whatever the means do.")
        print("Two samples an arm read as a clean win here once, and five samples took it back.")
        return 0
    verdict = "better" if statistics.mean(scores) < statistics.mean(before) else "worse"
    print(f"Ranges are disjoint. This run is {verdict}.")
    return 0


# A judge reads a folder of blinded files and writes to a named output, so a
# prompt can take those two values. The readability judge also takes the facts
# step, which is left out when it reads a list of single sentences.
FACTS_STEP = """3. After step 2, read {facts} for the facts the writer was given. Under each
   file, list every place where your step 1 understanding was wrong or missing
   something the facts say the reader needed.
"""
FACTS_FORMAT = "Misread:\n- <what you got wrong, or none>\n"


def prompt(
    suite: str, repo: Path = REPO_ROOT, folder: str = "", out: str = "",
    facts: str = "", sentences: bool = False,
) -> int:
    if suite == "readability-judge" and not facts and not sentences:
        raise ValueError("readability-judge requires --facts, or --sentences for isolated sentence checks")
    if sentences and (suite != "readability-judge" or facts):
        raise ValueError("--sentences applies only to readability-judge without --facts")
    print(SUITES[suite]["prompt"].format(
        repo=repo, folder=folder, out=out,
        requests=routing_requests() if suite == "triggering" else "",
        facts_step=FACTS_STEP.format(facts=facts) if facts else "",
        facts_format=FACTS_FORMAT if facts else "",
    ))
    return 0


def list_suites() -> int:
    print("Gates run with no model and decide pass or fail:")
    print("  evals/run.py gates\n")
    print("Model suites need a subagent, and record a distribution:")
    for name, spec in SUITES.items():
        recorded = BASELINES / f"{name}.json"
        mark = "recorded" if recorded.exists() else "no baseline yet"
        print(f"  {name:12} {spec['min_samples']} samples minimum, {mark}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    gate = sub.add_parser("gates")
    gate.add_argument("--slow", action="store_true", help="add the install smoke test")
    sub.add_parser("record")
    sub.add_parser("list")
    p = sub.add_parser("prompt")
    p.add_argument("suite", choices=sorted(SUITES))
    p.add_argument("--repo", type=Path, default=REPO_ROOT, help="read rules from this checkout")
    p.add_argument("--folder", default="", help="the folder a judge reads")
    p.add_argument("--out", default="", help="the file a judge writes")
    p.add_argument("--facts", default="", help="the task file the readability judge checks against")
    p.add_argument("--sentences", action="store_true", help="check isolated sentences without assessing source meaning")
    c = sub.add_parser("compare")
    c.add_argument("suite", choices=sorted(SUITES))
    c.add_argument("files", nargs="+")
    args = parser.parse_args()

    if args.command == "gates":
        return gates(args.slow)
    if args.command == "record":
        return record()
    if args.command == "list":
        return list_suites()
    if args.command == "prompt":
        try:
            return prompt(args.suite, args.repo, args.folder, args.out, args.facts, args.sentences)
        except ValueError as error:
            parser.error(str(error))
    return compare(args.suite, [Path(f) for f in args.files])


if __name__ == "__main__":
    raise SystemExit(main())
