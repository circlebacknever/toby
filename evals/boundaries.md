# Skill boundaries

This table lists one row per skill. The fourth column states which skill takes priority when two skills share a topic, and the fifth column lists what each description's skip clause covers.

| Skill | Exclusive scope | Shared topics | Priority rule | Skip clause covers |
|---|---|---|---|---|
| `toby-swd-strategy` | design before changing responsibilities, contracts, dependencies, or invariants | refactors, API changes, special cases | strategy compares designs after the applicable module and contract checks | prose and formatting with unchanged design properties |
| `toby-swd-modules` | placement, responsibilities, hidden knowledge, caller coordination | deep modules, general-purpose interfaces, special cases | modules checks the boundary even inside an existing function | implementation details with unchanged responsibilities and caller burden |
| `toby-swd-interfaces` | callable contracts, side effects, errors, ordering, and lifetime | deep modules, general-purpose interfaces, caching contracts | interfaces checks caller obligations, including unchanged signatures | field additions with unchanged caller obligations and guarantees |
| `toby-swd-errors` | error paths, retries, validation | special cases | errors decides whether an error path is needed, while interfaces designs its signature | throwaway parameter loops, error paths the types already rule out |
| `toby-optimize` | measured performance, whether a cache or batch is worth its cost | caching, batching | optimize decides whether the cache is worth adding, while interfaces designs its signature | throwaway parameter loops, new behavior that includes a cache |
| `toby-swd-clarity` | names, comments, docstrings, hard-to-follow control flow | exported contracts | clarity covers the wording, while interfaces covers the contract | module docs, contract design |
| `toby-swd-testing` | test files, assertions, snapshots, regression tests | tests that follow a code change | testing loads when tests or snapshots change | a rename, a formatting pass, a throwaway spike, or a change that also edits production code |
| `toby-swd-docs` | `AGENTS.md` and `README.md` in the user's modules | public API changes | docs loads when the module's documented structure or API changes | code comments and docstrings |
| `toby-swd-environment` | commands, processes, ports, installs, migrations | nothing | environment loads before any state-changing, runtime, or slow command | a code edit that runs only focused tests, formatters, linters, or type-checks, and a snapshot update |
| `toby-swd-experiment` | spikes, parameter sweeps, throwaway debug code, proof of concept | retries, timeouts, tests, design | the word `throwaway` takes priority over every other noun in the prompt | work the user intends to keep, starting or stopping a server alone |
| `toby-build` | sizing, criteria, design, implementation, and verified diagnostics | features, endpoints, screens | build handles changed behavior and opens the applicable method skills | wrong output, slow code, behavior-preserving refactors, throwaways, and one-file text or formatting edits |
| `toby-bug-fix` | reproduction, bounded investigation, causal repair, regression and diagnostic checks | failure paths, design, tests | bug-fix repairs the cause and required diagnostic gaps, including across files | explanation-only questions, flaky tests, and performance work |
| `toby-swd-observability` | emitted diagnostic context and operational signals | failures, writes, retries, external calls | observability verifies actual output for affected operational paths | temporary debug output alone |
| `toby-swd-twelve-factor` | dependencies, config, process state, service connections, deploys, and log destinations | existing processes, concurrency, startup, shutdown | apply each affected constraint to both new and existing behavior | changes that leave those constraints unchanged |
| `toby-code-review` | findings on a diff or plan | "review my changes" | code-review loads when the user asks for review findings without edits | a request to change the code, or a question about how code works |
| `toby-refactor` | behavior-preserving cleanup | "review my changes" | refactor loads only when the user asks to change code while keeping behavior the same | a request for findings without edits, or a behavior change |
| `toby-swd-architecture` | structure and dependency setup | module design | check the design before and after edits | explanations without edits |
| `toby-swd-campfire` | cleanup required by a change | refactoring | simplify the affected code first | standalone refactors |
| `toby-swd-e2e` | tests through real entry points | testing | follow an input through a route, screen, job or command | unit tests |
| `toby-swd-extensibility` | adding cases and implementations | rules and branches | check what changes for the next case | unrelated local guards |
| `toby-swd-flags` | release controls | configuration | check rollout and removal | ordinary settings |
| `toby-swd-hardening` | operational failures | retries and persistence | check the changed path under failure | throwaway code |
| `toby-swd-plan` | written plans | strategic changes | use for a plan file | status updates |
| `toby-swd-warning-signs` | design problems | reviews and refactors | identify a concrete consequence | bug repairs |
| `toby-artifact-style` | visual design | explanations | a requested diagram or deck needs this skill | prose and games |
| `toby-explain` | questions without edits | placement | use modules for a placement question too | requests for fixes or visuals |
| `toby-voice` | prose | documents and reviews | use alongside the subject skill | names and comments in code |
| `toby-plain` | plain rewrites | prose | requires its command | ordinary rewrites |
| `toby-learning` | guided practice | explanations | requires its command | direct questions |
| `toby-flurry` | guided brainstorming | exploring options | requires its command | ordinary brainstorming |
| `toby-game` | single-file games | interactive visuals | requires its command | ordinary game requests |

## Routing priority

Match the requested work against each description. A single request can need several skills. For example, a module README needs both `toby-swd-docs` and `toby-voice`. An optional SDK parameter needs both `toby-build` and `toby-swd-interfaces`.

The [routing probe](../scripts/trigger-probe.py) reads host metadata. A command-only skill still needs an explicit command when the host lists it. During a prototype, use the environment rules before any install or live call. When the user selects a result to keep, switch to `toby-build`.
