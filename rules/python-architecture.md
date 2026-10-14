---
name: python-architecture
description: Python program layout — entry points, layering, pluggable backends, configuration and secrets, where state lives, concurrency and background work
trigger: model_decision
paths:
  - "**/*.py"
---

# Python Architecture — How a Program Is Laid Out

Micro-level code style lives in [python-code-style.md](python-code-style.md).
This file covers what that guide cannot: where things live, how the program is
entered, how its parts find one another, what may cross a boundary, where state
sits, and how work runs in the background.

The dividing line: **code style governs a unit you can read on one screen.
Architecture governs the decisions that span files and outlive a refactor.**

**Apply when:** laying out a Python program, or designing background tasks,
concurrency and task orchestration (FastAPI, workers, CLIs).

## 1. Entry Points

**A program has one entry point**, and what that means depends on its shape:

| Shape | The entry point is | Variation comes from |
| --- | --- | --- |
| Batch job, CLI, scheduled task | one runnable module (`main.py`) | command-line flags |
| Long-running service | the app object a server runs | environment variables |

Either way, every other module is a library with no `if __name__ == "__main__":`
block. The reason is drift: the moment a second runnable script exists, the path
production takes and the path a human takes while debugging are different code,
and they diverge quietly until the one nobody exercises breaks. A separate
script that publishes, or migrates, or exports "the same way" is a second
implementation that nothing routinely runs — and it is the one that has already
broken by the time you need it.

A genuinely different program — a benchmark harness, a one-off migration — is
allowed its own entry point. The test is whether it duplicates logic the main
path already owns.

**Variations are arguments, not scripts.** The kinds recur regardless of what
the program does:

| Variation | Why it must be the same code path |
| --- | --- |
| Run without side effects | A dry run down a different path proves nothing |
| Work on a subset instead of everything due | Manual re-runs and backfills get the production logic |
| Read different settings | Environments differ in config, not in code |
| Say more about what it is doing | Debugging is the same run, watched harder |

The cost is worth naming: you cannot run one stage alone. When that bites often
enough, add a flag that stops after that stage — not a second entry point.

## 2. Layering

**A transport module knows nothing about meaning.** Split every integration in
two:

```text
clients/wiki.py     auth, paging, retries, error envelopes
wiki_articles.py    a page becomes the records the rest of the program acts on
```

Name each module for its layer as well as its subject: both files above are
about the wiki, and two `wiki.py` files in one project are indistinguishable in
an editor's file switcher. A module inside a layer package such as `clients/` is
named for the service it speaks to and nothing else.

The client knows how to talk but not what it is carrying; the domain module
knows what the content means but not what an HTTP header is. That is what makes
a vendor replaceable: a backend speaking an entirely different protocol needs a
new client module and nothing else — provided no domain knowledge leaked down
and no transport detail leaked up.

Two signals the boundary has been breached:

- A client module contains a field name from the business domain.
- A domain module builds a URL, sets a header, or reads a status code.

State the boundary in each module's docstring, as
[python-code-style.md](python-code-style.md#51-module-docstrings--say-what-the-module-does-not-know)
describes. A layer that exists only as a directory name is one people drift out
of.

## 3. Pluggable Backends

When several implementations serve one purpose — ASR engines, translation
providers, storage drivers, publishing targets — give them a shared interface
and a registry that maps a name to a class:

```python
# exporters/__init__.py
EXPORTERS = {"s3": S3Exporter, "gcs": GcsExporter, "local": LocalExporter}
```

Adding one is then a new module plus one entry, and configuration selects
between them by name.

**Build it when the second implementation arrives, never for the first.** A
registry holding one entry is indirection with no payoff, and an interface
extracted from a single example is shaped by that example's accidents. Write the
first one concretely; when the second appears the interface is discovered rather
than guessed, because there are two to compare.

Two things the registry needs to stay maintainable:

- **A dict, not an `if`/`elif` chain.** Both work, but a chain has to be edited
  in its body for every addition, cannot be iterated to answer "what is
  available?", and tends to grow a parallel chain elsewhere for teardown or
  validation. A dict is data: one line to add, and every caller can read it.
- **A written interface** — an `abc.ABC` when implementations should inherit
  shared behaviour, a `typing.Protocol` when they only need to match a shape.
  Either costs a dozen lines and is what tells the fourth implementer what they
  missed. Without it the contract lives only in the existing classes, and the
  first sign it was broken is a runtime failure.

**Every implementation takes the same constructor arguments.** The registry is
only useful if one line builds any of them — `EXPORTERS[name](config)`. An
implementation reads its own settings from its own block of that config; it
never asks the caller for a value only it knows, such as its base URL. A
constructor that needs one more argument than its siblings pushes knowledge of
that implementation back into the caller, and the registry stops being the one
place a new implementation is added.

The obligation extends to error handling: every caller that catches these
implementations' failures must be updated when one is added. See
[One Error Type Per Integration Boundary](#one-error-type-per-integration-boundary).

## 4. Error Boundaries

### 4.1 Catch Specific Exceptions

Never use bare `except`, and never catch `Exception` unless you re-raise it.
Always catch the most specific exception type possible.

```python
# Good — specific exception
try:
    user = repository.get(user_id)
except UserNotFoundError:
    logger.warning("User %s not found", user_id)
    return None

# Bad — catches everything, hides bugs
try:
    user = repository.get(user_id)
except Exception:
    return None
```

### 4.2 Custom Exceptions

Define domain-specific exceptions to make error handling expressive and
decoupled from implementation details.

```python
class ServiceError(Exception):
    """Base exception for service layer errors."""


class UserNotFoundError(ServiceError):
    """Raised when a requested user does not exist."""

    def __init__(self, user_id: str) -> None:
        super().__init__(f"User not found: {user_id}")
        self.user_id = user_id
```

Three conventions make these exceptions usable rather than decorative.

#### One Error Type Per Integration Boundary

Each module that talks to something outside the process — an HTTP API, a
database, a queue — owns exactly one exception type. The caller then catches by
the boundary that failed, not by whichever library happened to raise:

```python
# clients/wiki.py
class WikiError(RuntimeError):
    """A wiki request failed or answered unexpectedly."""
```

Two vendors served by one client module share one type; a vendor with its own
client module gets its own. The test is which module a reader would open to fix
the failure.

The cost of ignoring this is concrete. The caller's `except` tuple is written
once and then goes stale in silence. Add a fourth integration, forget to add its
error type, and that one failure stops meaning "this integration is down" and
becomes an unhandled traceback that takes the whole run with it — discarding the
work the other three had already finished.

#### An Error Message Never Contains a Credential

Tokens, keys and passwords must not reach an exception message. Messages get
logged, printed to a terminal, pasted into chat and shipped to an error-tracking
service; a credential should never land in any of them. Say what failed and
where, never with what:

```python
# Good — the status is the information; the token is not
raise WikiError(f"Wiki read failed (HTTP {status})")

# Bad — leaks the credential into every log line downstream
raise WikiError(f"Wiki read failed for token {token}")
```

State the guarantee in the exception's own docstring, so the next person adding
a `raise` sees it before they write the message:

```python
class WikiError(RuntimeError):
    """A wiki request failed; the message never holds the token."""
```

This is a security rule wearing a style rule's clothes, so it outranks
convenience. It applies equally to a `repr()` of a request object, a dumped
header dict, and a URL carrying a signature in its query string.

#### `raise ... from None` When the Chain Adds Nothing

Python chains exceptions by default, which is right when the original matters.
When the caller is being handed a translated, domain-level failure, the
underlying `JSONDecodeError` is noise that buries the real message:

```python
try:
    data = json.loads(raw)
except ValueError:
    raise WikiError("Wiki did not return JSON") from None
```

Use `from exc` when the original carries something the reader needs, and
`from None` when the new message fully replaces it. Never leave the chain
implicit and unconsidered.

## 5. Configuration and Secrets

Split configuration by **whether it is secret**, not by how often it changes:

| Kind | Home | Committed? |
| --- | --- | --- |
| Credentials, and the ids paired with them | environment / a secret store | Never |
| Behaviour a deployment tunes | a committed config file or module | Yes |
| Protocol facts: status and error codes, file signatures | constants beside their code | Yes |

The pairing in row one matters. An account id is not itself secret, but it is
useless apart from the token it belongs to and harmful when separated: an id
from one account with a token from another fails in a way that looks exactly
like an expired credential.

**Secrets have exactly one source.** A lookup that falls back — read the config
file, otherwise the environment — means a credential *may* be committed, and
eventually one is:

```python
# Wrong: invites a key into a file that is in git
self.key = config.get("api_key") or os.getenv("API_KEY")

# Right: the config file cannot supply it at all
self.key = os.environ["API_KEY"]
```

The committed config is then free of secrets by construction rather than by
review.

**The committed config's format is a free choice.** YAML, TOML and a Python
module of nested dicts are all fine; Python wins when values are computed or
composed, data formats win when non-developers edit them. What matters is the
split above, not the file extension.

Two more consequences:

- **A config with no secrets needs no `.example` twin** — the real file is the
  example. Only the secret file needs one, listing names with empty values.
- **Validate where the config is read.** With Pydantic, `strict=True,
  extra="forbid", frozen=True`. `extra="forbid"` is the one that pays for
  itself: without it a misspelled key is dropped in silence and the setting the
  operator believed they changed never took effect.

### 5.1 Settings Shared by Pluggable Backends

**An endpoint is a deployment setting, not a constant.** A vendor's API root
looks fixed until the vendor ships a new version, or a test environment needs
the same code pointed elsewhere. Base URLs, versioned roots and auxiliary
endpoints (token renewal, public page links) belong in the committed config.

**When several backends share a kind of setting, every backend gets the same
home** — including the one whose value looks as if it could never change. One
rule that every backend follows beats a judgement per backend about which
values "might" vary: the judgement is made once, by one person, and goes stale
without anyone noticing, while the rule tells the next implementer exactly
where their values go.

**Group the config by backend, not by kind of setting.** Each backend gets one
block holding everything about it; what every backend shares sits in its own
block:

```yaml
exporters:          # which backends run
  - s3
  - gcs

s3:
  base_url: "https://s3.example.com/v2"
  token:
    refresh_url: "https://auth.example.com/refresh"
  part_size_mb: 64  # a setting only this backend has

gcs:
  base_url: "https://storage.example.com/v1"

retries:            # shared by every backend
  attempts: 3
```

The alternative — `base_urls: {s3: …, gcs: …}` beside `part_sizes: {s3: …}` —
scatters one backend over several blocks, and a backend-specific setting ends
up in a shared block where it does not belong. Keep a disabled backend's block
in place and remove it only from the list that enables it, so its settings are
still there when it is switched back on.

**A secret's variable name follows a convention; config never names it.** The
committed config describes how a credential is used — where to renew it — and
the secret itself lives in the environment under a name derived from the
backend: `S3_ACCESS_TOKEN`, `GCS_ACCESS_TOKEN`. Derive it in the one module that
reads it, and write the convention into the `.env.example`. Putting
`access_token: S3_ACCESS_TOKEN` in the config instead invites the next person to
paste the token itself into a committed file.

## 6. Where State Lives

**Prefer deriving state over storing it.** Before adding a table or a state
file, ask whether the answer is already held by the system that owns the truth.

A publisher needs no database of what it has sent if it can ask the destination
what is there. Deriving removes a category of failure outright: a crash mid-run
leaves nothing inconsistent, a repeat run is harmless, the record cannot drift
from reality, and work done by hand outside the program is counted
automatically.

It holds only when both are true:

- **The source is authoritative** — the same system the program writes to, not a
  cache or a copy.
- **Querying it is cheap enough for every run.** Two or three calls, yes.
  Hundreds, no — then cache, and treat the cache as a cache.

**When there is no external source, in-memory is the right answer, not a
compromise.** A live session's buffers and queue positions have no authority
outside the process; persisting them buys nothing, because a restart ends the
session anyway. Hold them in a manager object keyed by session and let them die
with it.

Between those two lies the case that needs a store: work that outlives the
request that created it but not the system that owns it — a job someone will
poll for. That is **R5** below.

## 7. Concurrency and Background Work

### 7.1 Pick the Work Shape First, Then the Tool

There is no "threads vs async" answer. Choose by the **shape of the work**, along
this spectrum from lightest to heaviest:

| # | Pattern | Representative tools | Fits work that is |
| --- | --- | --- | --- |
| 1 | Inline `await` | stdlib | sub-second; caller can wait |
| 2 | In-process fire-and-forget | `asyncio.create_task`, FastAPI `BackgroundTasks` | seconds; failure non-critical; need not survive restart |
| 3 | Async task queue | **Taskiq**, arq (maintenance-only) | one-shot but must be reliable: retries, pollable status, I/O-bound |
| 4 | General task queue | Celery, Dramatiq, RQ | huge scale, CPU-heavy, many workers (Celery has no native async) |
| 5 | Long-lived worker | `threading.Thread` subclass + `Queue` | a continuous stream with long-lived internal state |
| + | Workflow engine | Temporal | durable multi-step orchestration |

A batch job that finishes inline is on none of this spectrum: if the caller can
wait and nothing outlives the process, there is no background work to design.

Read the last column as the questions to answer before choosing: one-shot or
continuous, how long, must it survive a restart, CPU-bound or I/O-bound, must
workers scale apart from the web process, and are retries and status tracking
required.

### 7.2 Rules

- **R1 — Short async I/O → asyncio, not threads.** A request-scoped call that
  merely awaits network I/O (a vendor API, an LLM) belongs in
  `asyncio.create_task` (or `BackgroundTasks`). Wrapping it in a
  `threading.Thread` subclass adds a lifecycle it does not need and is slower.
- **R2 — Long-lived streaming worker → a worker class.** A component that owns a
  `while running:` loop and long-lived state (buffers, a model handle, queue
  positions) belongs in a named worker: `threading.Thread` subclass + `Queue`
  when the libraries are blocking (e.g. Whisper), or an `asyncio.Task` +
  `asyncio.Queue` when the pipeline is async-native.
- **R3 — Background work is a named unit, never an anonymous closure.** Give it a
  name and a home (a task function in a `tasks` module, a service method, or a
  worker class). Do not bury the job body in an inline closure inside a route
  handler.
- **R4 — Inject dependencies via `Depends`.** In FastAPI, do not hand-wire
  singletons (`store`, provider registries, config) inside the handler body.
  Resolve them through `Depends` so handlers stay pure HTTP glue.
- **R5 — Job state lives in a store, not process memory.** Persist status to a DB
  row or the broker, not an in-memory dict, so it is pollable, survives a
  restart, and can scale horizontally.
- **R6 — Cross-thread → event loop goes through the loop.** When a plain thread
  hands work to an asyncio loop in another thread, schedule it on that loop:
  `loop.call_soon_threadsafe(q.put_nowait, item)` into an `asyncio.Queue`, or
  `asyncio.run_coroutine_threadsafe(...)`. `asyncio.Queue` itself is not
  thread-safe, and a loop calling `get()` on a `queue.Queue` blocks the loop.
- **R7 — Need durability/retries/independent scaling → a task queue.** Reach for
  a real queue, not a hand-rolled one. Prefer **Taskiq** for async-first
  services: async-native, FastAPI integration, pluggable brokers — but pre-1.0,
  so pin its version. Keep arq only in existing deployments; it is
  maintenance-only and Redis-only. Celery for very large multi-broker fleets
  (no native async); Dramatiq as a simpler Celery.
- **R8 — Make retried work idempotent, assume at-least-once.** Any durable queue
  can deliver a task twice (crash between run and ack). Design the task so a
  repeat is harmless, and add a reaper for jobs stuck in `running`.

### 7.3 Anti-Patterns

- A registry, factory, or `SharedContext` object built for a single
  implementation — build the registry or interface when the second
  implementation arrives, as [Pluggable Backends](#3-pluggable-backends) says.

## 8. Mapping to This Org's Systems

- **Live captioning** (`ai-live-captioning-api`) → **Pattern 5**. A per-session
  pipeline of `Thread` subclasses (`PullerThread` → `TranscriberThread` →
  translation) wired by a `SessionManager`, communicating over `Queue`s.
  Continuous stream + blocking Whisper + per-session lifecycle → the correct fit;
  do not "modernise" it into async.
- **Eden image/scene generation** (`ai-eden-service`) → between **Pattern 2 and
  3**. One-shot, I/O-bound vendor calls, a few seconds each. Today it is
  `asyncio.create_task` + a DB job row (a hand-rolled Pattern 2.5: pollable but
  not durable — a restart orphans `running` jobs). Upgrade path if reliability
  matters is **Taskiq** (Redis already in the stack, and Taskiq has a Redis
  broker), not threads.
- **Tarot publishing** (`langlive-ai-streamer`, skill `lang-tarot-post`) →
  [Settings Shared by Pluggable Backends](#51-settings-shared-by-pluggable-backends).
  `platforms.PLATFORMS` maps `threads`, `instagram` and `langlive` to classes
  built as `Platform(config)`; each has its own `config.yaml` block with its
  `base_url`, and the two Meta platforms a `token:` block. Tokens live in
  `<PLATFORM>_ACCESS_TOKEN`, a name `tokens.py` derives; LangLive has no `token:`
  block because it logs in on every run.
