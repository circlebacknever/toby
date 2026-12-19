# Skills and configuration

Check how the change affects which instructions an agent follows. Include `AGENTS.md`, skills, agent settings and hooks that run commands on agent events.

- If two instructions conflict on the same task, quote both at `path:line`. Explain what the agent can't do as written.
- If a description changes when a skill loads, give a request that now triggers the wrong skill or misses a needed one.
- When instructions move, compare both versions with `scripts/rule-inventory.py` or the project's equivalent. Check whether another file still covers each removed rule. If the task requires the rule or another instruction still relies on it, cite its old location and show what breaks.
