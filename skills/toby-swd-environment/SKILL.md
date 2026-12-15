---
name: toby-swd-environment
description: >-
  Classify each command before it runs and ask before any command that changes
  the user's machine. Use it when the user asks to run a migration or a seed
  script, or to install a dependency. Use it to start or stop a server, free a
  port, clear a cache, or run the full test suite. Skip it for a code edit that
  runs only focused tests, formatters, linters, or type-checks, and for a
  snapshot update, which toby-swd-testing covers.
---

# Toby SWD Environment

An approval covers one command in one task, and the next task needs a new approval. Ask before any command that touches credentials or an external system.

## Command classes

Classify every command in the table below before running it:

| Class | What it covers | What to do |
|---|---|---|
| Safe inspection | reading files, `git diff`, `git status`, `ls`, `cat`, `grep`, `tree` | run freely, and run it first on any task |
| Verification | focused tests on the affected file, and format, lint, and type-check on the project | run it when it matches the task |
| User-led verification | the user is testing manually (proof-of-concept checks, UI trials, parameter tuning, live feedback) | ask before running automated tests, browser tools, or slow checks |
| State-changing | writing files outside scope, installing an unnamed package, codegen, snapshot updates, migrations, seed scripts | ask first, unless the user approved that exact command in a plan step |
| Runtime-affecting | starting, stopping, or restarting servers, workers, databases, containers, queues, tunnels, watchers | ask first, always |
| Destructive | deleting files, dropping data, force pushes, hard reset, killing processes, clearing caches, any `rm -rf` | ask first, and name the exact target ("delete `.next/`") |
| Slow repo check | full `pnpm test`, full pre-commit hooks, codegen scripts, full-repo validation scripts | summarize the command, offer the narrowest check on touched files, and ask |

When the request names a tool or package, the user has approved installing it and updating its lockfile.

## Prototypes

Approval to try an idea covers local experiments. Ask before installing a dependency the user didn't name. Ask before contacting a live service, even for a single request. Use installed tools and sample data while you wait.

## Repo guidance

Ask before running any command on the approval list above even when a project file (`AGENTS.md`, `README.md`, `CONTRIBUTING.md`) says to run it automatically.

## Ports and processes

When a process occupies a port, inspect and report the process ID, command, and start time (`lsof -nP -i :PORT`). Then ask whether to reuse the port, pick another port, or stop the process, and recommend one. Stop only a process you started, using the PID you recorded.

## Red flags

Check for each of these before finishing:

- Running `npm install` for a missing module before checking for a typo, the wrong working directory, or a lockfile mismatch.
- Deleting `node_modules`, `.next`, or `dist` to make a build pass before finding the cause.
- Restarting a server or killing a process to reset state or free a port without asking.
- Following project docs that skip an approval this skill requires.
