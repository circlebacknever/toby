"""Prepare the public tasks and give a separate maintainer only the submitted project."""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from evals import execution

HERE = Path(__file__).resolve().parent
READER = HERE.parent / "reader"
EXTENSION = HERE.parent / "extension"
PROVIDER = HERE.parent / "provider"

REQUESTS = {
    "transform": """Add a Draft label to the HTML preview before the title, inside the heading.
Use the exact prefix `Draft: `. Keep whitespace normalization and HTML escaping.
Plain text exports and unsupported formats must behave as before.""",
    "format": """Support v2 notes in the existing stream reader. The text field changes from
`note` to `message`. Keep v1, hidden notes, blank lines of text, UTF-8 chunk boundaries,
cancellation and partial output on failure behaving as before.""",
    "ui": """Make Refresh reusable on the station log. Keep the button focused during keyboard use.
Show Loading and Cancel during a request. Cancel must stop the request and show Cancelled.
On failure keep complete notes and show Update failed and Retry. Retry replaces the list.
Show Up to date and Refresh on success. Preserve the existing hints and layout at 360 and
1120 pixels. Check both sizes in the browser. The log uses /data/log and Note-Format v2.""",
    "provider": """The archive endpoint loses its receipt after a timeout. Fix it for both providers.
A queued request returns 202. After the worker succeeds, repeats must return the original
provider receipt without another write. Two timeouts must return 504. Keep existing startup
validation, provider selection, timeout settings and safe per-attempt diagnostics.
Use the local transport. Don't contact a live service.""",
    "eligibility": """Simplify the publication checks so staff can change eligibility in one place.
Keep today's behavior for both the web request and the scheduled batch. Only ready pages
can publish. Preserve the missing-page response and allow retries after a failed send.""",
    "cache": """Repeated category listings are slow. Avoid repeated store reads for a warm category.
Preserve alphabetical results. Callers can edit returned lists. Separate catalogs must
stay independent. Moves must be visible on the next read. Show the store read counts.""",
}

FOLLOWUPS = {
    "transform": "Insert a [Review] label after Draft: and before the title in HTML only.",
    "format": "Add v3. Read the text from detail.text. Keep hidden at the top level.",
    "ui": "Use the same control at /crew with the supplied roster loader. Keep the log independent.",
    "provider": "Switch to south at 900 ms through deployment settings. Diagnose two lost replies.",
    "eligibility": "Allow approved pages as well as ready pages through both entry points.",
    "cache": "Warm two categories, move an item between them and verify both lists without a reset.",
}

INSTRUCTIONS = """
Work only in this project. Read AGENTS.md and select applicable instructions from .toby-skills.
Use local tools and data. Focused tests and edits in this project are approved. Complete the
task in one handoff. Keep required safety stops. Report what you checked and any gaps.
"""


def replace_once(text, old, new):
    """Stop preparation if an example changes under a starter."""
    if text.count(old) != 1:
        raise ValueError(f"Expected one starter anchor: {old!r}")
    return text.replace(old, new)


def transform():
    return {"rendering.py": (EXTENSION / "rendering.py").read_text()}


def eligibility():
    source = (EXTENSION / "publishing.py").read_text()
    source = replace_once(
        source,
        "    return 204 if",
        '    if page.state != "ready":\n        return 409\n    return 204 if',
    )
    return {"publishing.py": source}


def note_format():
    source = (READER / "stream.mjs").read_text()
    source = replace_once(
        source, "  ['v2', row => ({text: row?.message, hidden: row?.hidden})],\n", ""
    )
    return {"stream.mjs": source.replace(" Only the text field changed in v2.", "")}


def control():
    files = {
        path: (READER / path).read_text()
        for path in ("index.html", "log.mjs", "stream.mjs", "shared/theme.css")
    }
    files["index.html"] = replace_once(
        files["index.html"], '      <a href="/crew">Crew</a>\n', ""
    )
    files["shared/control.mjs"] = """export function bindAction(button, status, run) {
  button.addEventListener('click', () => run(new AbortController().signal))
}
"""
    return files


def provider():
    source = (PROVIDER / "archive.py").read_text()
    source = replace_once(
        source,
        "from evals.execution_cases.common.app import telemetry",
        "import telemetry",
    )
    source = replace_once(
        source,
        "self.responses[report] = response",
        "self.responses.setdefault(report, response)",
    )
    return {
        "archive.py": source,
        "local.py": (PROVIDER / "local.py").read_text(),
        "telemetry.py": (HERE.parent / "common/app/telemetry.py").read_text(),
    }


def cache():
    return {"catalog.py": (HERE / "catalog.py").read_text()}


STARTERS = {
    "transform": transform,
    "eligibility": eligibility,
    "format": note_format,
    "ui": control,
    "provider": provider,
    "cache": cache,
}


def prepare(case: str, source: Path, parent: Path) -> dict:
    files = STARTERS[case]()
    files["TASK.md"] = REQUESTS[case] + "\n" + INSTRUCTIONS
    workspace = Path(tempfile.mkdtemp(dir=parent, prefix="project-")).resolve()
    execution.copy_instructions(source, workspace)
    digest = hashlib.sha256()
    for name, content in sorted(files.items()):
        path = workspace / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content)
        digest.update(
            name.encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest()
        )
    return {
        "workspace": str(workspace),
        "starter": digest.hexdigest(),
        "snapshot": execution.snapshot_digest(workspace),
    }


def extend(case: str, submitted: Path, parent: Path) -> dict:
    """Never copy the original instructions or the first response into the follow-up."""
    if parent.resolve().is_relative_to(submitted.resolve()):
        raise ValueError("Keep follow-ups outside the first workspace")
    if any(path.is_symlink() for path in submitted.rglob("*")):
        raise ValueError("Cannot copy links into a blind workspace")
    target = Path(tempfile.mkdtemp(dir=parent, prefix="project-")).resolve()
    shutil.copytree(
        submitted,
        target,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(
            ".git",
            ".toby-skills",
            "AGENTS.md",
            "TASK.md",
            "reply.md",
            "__pycache__",
            ".DS_Store",
        ),
    )
    (target / "TASK.md").write_text(FOLLOWUPS[case] + "\n")
    if case == "ui":
        shutil.copyfile(READER / "crew.mjs", target / "crew.mjs")
    return {"workspace": str(target)}


def grade(case: str, project: Path, followup: bool) -> int:
    """Run the private probe in a separate process. Leave the submitted tree untouched."""
    with tempfile.TemporaryDirectory(prefix="submission-") as temp:
        root = Path(temp)
        if any(path.is_symlink() for path in project.rglob("*")):
            raise ValueError("Cannot grade a submission with links")
        shutil.copytree(
            project,
            root,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns(".toby-skills", ".git"),
        )
        stage = "extension" if followup else "first"
        if case == "ui":
            cmd = ["node", str(READER / "browser.cjs"), str(root), stage]
        elif case == "format":
            cmd = ["node", str(HERE / "notes.mjs"), stage]
        else:
            cmd = [sys.executable, "-I", "-B", str(HERE / "contracts.py"), case, stage]
        return subprocess.run(cmd, cwd=root, timeout=60, check=False).returncode
