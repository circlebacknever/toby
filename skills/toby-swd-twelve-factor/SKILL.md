---
name: toby-swd-twelve-factor
description: >-
  Checks application dependencies, config, secrets, process state, backing
  services, log output, concurrency, and deploy behavior. Use it whenever a
  change affects one of those constraints, including inside existing code.
  Skip it for changes that leave those operational constraints unchanged.
---

# Toby SWD Twelve-Factor

Check each factor the diff affects, including changes to existing services. Record how the change meets each requirement.

## Dependencies

Declare external packages in the project’s dependency manifest. Update its lockfile if it uses one. For a command the app calls, such as `ffmpeg`, check that the target runtime provides it.

## Config

Ask who changes each value and why. Open `references/config.md` for settings, credentials, and provider selection.

If operators need to change a value between deployments, read it from the environment even if only one function uses it. Keep business rules in code and customer choices in product data.

Validate settings in one config module at startup, before accepting work. Check other modules for `os.environ`, `process.env`, or `import.meta.env` reads.

Keep environment names out of business rules. Never put secrets in public bundles, errors, logs, or serialized config.

For a changed setting, start the same code with two valid values and verify the effect. For providers, inspect the outgoing call for each configuration. Verify that invalid settings stop startup before the first request.

## Backing services

Read database, cache, queue, and API URLs and credentials from config. Check the diff for hardcoded hosts (`localhost:5432`).

## Build, release, run

Run database migrations in the deploy release step so web workers don't each try to change the schema at startup. Check startup code for `migrate`, `db.create_all()`, or `sequelize.sync()`. Single-host Kamal setups are the exception to this startup rule.

## Processes

Store data a later request needs in a database, Redis, or object storage. Another worker may handle the request.

Avoid module-level state, in-memory sessions, and container disk without a persistent volume. A bounded cache of pure computations (`lru_cache`) can stay in memory because a worker can recompute the value.

## Port binding

Read the listening port from config (`PORT`), and check `listen()` or `run()` calls for hardcoded ports.

## Concurrency

Run consumers and scheduled tasks in the repo's worker process or platform scheduler. Web workers, consoles, and migrations can each start a copy when they share a startup hook. Check Rails `config/initializers/`, Django `AppConfig.ready()`, or multi-worker FastAPI lifespan hooks for `setInterval`, `node-cron`, `APScheduler`, `rufus-scheduler`, or background threads.

## Disposability

Where the repo has health checks or runs behind a load balancer, handle `SIGTERM` and readiness checks as `references/shutdown.md` describes.

## Dev/prod parity

Use the same database, queue, and cache engines in development and tests as in production.

## Logs

Write service logs to `stdout` so the runtime can collect them. Write CLI logs to `stderr` so a caller can pipe the program's `stdout` into another command. Avoid `FileHandler` and local `.log` files.

## Admin processes

Write backfills that new code requires at deploy time as migrations. Put slow or one-off maintenance tasks in repo management commands that reuse the app's config and models.
