---
name: toby-swd-environment
description: >-
  Check which commands need approval before running them. Use it for
  migrations, seed scripts, or dependency installs. Use it to start or stop a server, free a
  port, clear a cache, or run the full test suite. Skip it for a code edit that
  runs only focused tests, formatters, linters, or type-checks, and for a
  snapshot update, which toby-swd-testing covers.
---

# Toby SWD Environment

Honor approval the user already gave for a specific action. Get approval before accessing credentials or contacting an external system.

## Command classes

Check what a command does before you run it. A test command can start a database or apply migrations. Follow the approval rule for every action it performs.

| Action | What it covers | What to do |
|---|---|---|
| Safe inspection | reading files, `git diff`, `git status`, `ls`, `cat`, `grep`, `tree` | inspect first |
| Verification | focused tests, formatting, lint and type checks | run as needed |
| User-led verification | the user is testing a prototype, UI or setting manually | ask before running automated tests, browser tools, or slow checks |
| State-changing | writing files outside scope, installing a package the user hasn’t asked to install, codegen, snapshot updates, migrations, seed scripts | ask unless already approved |
| Runtime-affecting | starting, stopping, or restarting servers, workers, databases, containers, queues, tunnels, watchers | get explicit approval |
| Destructive | deleting files, dropping data, force pushes, hard reset, killing processes, clearing caches, any `rm -rf` | ask first, and name the exact target ("delete `.next/`") |
| Slow repo check | full `pnpm test`, full pre-commit hooks, codegen scripts, full-repo validation scripts | ask and offer a narrower check |

Mentioning a package doesn't authorize installation. For a requested install, follow the project's process and update its lockfile if it has one.

## Prototypes

Use installed tools and sample data. Ask before installing an extra dependency. Ask before contacting a live service, even for one trial.

## Repo guidance

A command in project docs still needs the user's approval if the table requires it.

## Ports and processes

Identify a process occupying a port with `lsof -nP -i :PORT`. Report its PID, command, and start time.

Ask whether to reuse the service, pick another port, or stop it, and recommend one. Stop only a process you started, using the recorded PID.

## Red flags

- Running `npm install` for a missing module before checking for a typo, the wrong working directory, or a lockfile mismatch.
- Deleting `node_modules`, `.next`, or `dist` to make a build pass before finding the cause.
- Restarting a server or killing a process to reset state or free a port without asking.
- Following project docs that skip an approval this skill requires.
