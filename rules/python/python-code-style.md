---
name: python-code-style
description: Python code style — linting, formatting, naming conventions, and documentation standards
trigger: model_decision
paths:
  - "**/*.py"
---

# Python Code Style & Documentation

Consistent code style and clear documentation make codebases maintainable and collaborative. This rule covers modern Python tooling, naming conventions, type annotations, and documentation standards.

**Apply when:** writing, reviewing, or refactoring Python code.

**This file is the base, not the last word.** Every value here — line length,
the `select` list, the target version — is a default. A repository's own
`pyproject.toml` overrides it, and a repo that sets `line-length = 120` is not
violating this guide; it is exercising the override. Read the repo's config
before writing a line, and never "fix" it to match this file.

## 1. Automated Tooling

### 1.1 Ruff — All-in-One Linter & Formatter

Use **ruff** as the single tool for linting and formatting. It replaces
`flake8`, `isort`, and `black` with superior performance.

```toml
# pyproject.toml
[tool.ruff]
line-length = 100
target-version = "py310"  # Adjust to the project's minimum supported Python version

[tool.ruff.lint]
select = [
    "E",    # pycodestyle errors
    "W",    # pycodestyle warnings
    "F",    # pyflakes
    "I",    # isort (import sorting)
    "B",    # flake8-bugbear
    "C4",   # flake8-comprehensions
    "UP",   # pyupgrade
    "SIM",  # flake8-simplify
    "RUF",  # ruff-specific rules
    "D",    # pydocstyle (enforces docstring conventions)
]
ignore = ["E501"]  # Line length handled by formatter

[tool.ruff.lint.pydocstyle]
convention = "google"  # Enforce Google-style docstrings

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```

```bash
# Usage
ruff check --fix .   # Lint and auto-fix
ruff format .        # Format code
```

### 1.2 Type Checking — mypy or pyright

Enable **strict** type checking for production code, and relax it for tests
only:

```toml
# pyproject.toml
[tool.mypy]
python_version = "3.10"  # Adjust to the project's minimum supported Python version
strict = true

[[tool.mypy.overrides]]
module = "tests.*"
disallow_untyped_defs = false
```

`pyright` is the faster alternative and needs two lines — `pythonVersion` and
`typeCheckingMode = "strict"` under `[tool.pyright]`. Pick one; running both
buys disagreement, not coverage.

## 2. Naming Conventions

Use **descriptive** names — clarity always beats brevity. Follow PEP 8 casing,
with one choice of this guide's own: acronyms stay uppercase in class names —
`HTTPClientFactory`, not `HttpClientFactory`.

### 2.1 Internal Names (Leading Underscore)

A single leading underscore marks a name internal — to a module, or protected
within a class. It applies at *both* levels. Four rules follow from it:

- **Single underscore, never dunder.** Google discourages `__name` on instance
  variables and methods: name mangling "impacts readability and testability,
  and isn't *really* private".
- **Module-level internals are legitimate**, not a smell — mutable module state
  (locks, caches, registries) needs the underscore most, because outside
  mutation breaks its invariants.
- **Unit tests may read them.** Google: "it is okay for unit tests to access
  protected constants from the modules under test." Never add a constructor
  parameter or an injection seam purely so a test can avoid touching `_name`.
- **`_` and `__all__` do different jobs.** `__all__` controls
  `from module import *`; the underscore signals intent to readers and linters,
  and does not stop a direct `from module import _name`. Use both.

### 2.2 Names Must State What the Thing Does

PEP 8 casing is mechanics. It says nothing about whether a name is any good. One test decides that:

> **Will I still know what this means in two months, without the conversation
> that produced it?**

A name that only works while the design discussion is fresh has failed. Three
failures show up again and again:

- **Jargon from the discussion.** `due`, `outcome`, `payload` made sense in the
  meeting. `ready`, `platform_result`, `request_body` still make sense alone.
- **Abbreviation that saves nothing.** `cfg`, `res`, `tmp_lst`, `q`. The reader
  pays for every one of them; the writer saved four keystrokes once.
- **Placeholder names that shipped.** `utils.py`, `helpers.py`, `common.py`,
  `data`, `process()`. These describe nothing and attract everything, which is
  why they grow without limit. A module named for what it produces —
  `report.py`, `invoice_rows.py` — has an obvious answer to "does this
  belong here?"

```python
# Bad — needs the conversation to decode
due = [k for k in slots if now > slots[k]]
outcome = run(k, cfg)

# Good — reads alone
ready = [name for name in slots if now > slots[name]]
platform_result = run_platform(platform_name, config)
```

## 3. Imports

Group imports in three blocks, separated by a blank line, in this order:

1. **Standard library**
2. **Third-party packages**
3. **Local / project imports**

Within that:

- **Omit empty blocks**: If a block has no imports, do not leave blank lines or headers for it.
- **No headers**: Do not use comments like `# 1. Standard library` to label blocks; the grouping should be clear from the content and blank line separation.
- Always use **absolute imports** (avoid relative imports like `from ..utils`).
- Let `ruff` handle import ordering (`I` rule enabled). It does two separate
  jobs, and they carry different weight — see
  [Grouping vs ordering](#31-grouping-vs-ordering).
- Define `__all__` in modules that serve as public APIs to explicitly control
  exported names. This improves clarity and prevents internal symbols from
  leaking.

### 3.1 Grouping vs Ordering

`ruff`'s `I` rule does two things, and only one of them is non-negotiable:

- **Grouping into three blocks is the rule.** It carries meaning: a reader sees
  at a glance whether a dependency is the standard library, someone else's
  package, or ours. Never turn this off.
- **Alphabetical order inside a block is the default**, because it removes a
  decision and prevents diffs that say nothing. In almost every file it is
  strictly better than any order a human would pick.

The exception is a file where **the order is itself information** — a registry
or an `__init__.py` whose imports mirror a sequence that matters elsewhere
(execution order, publishing order, a documented precedence). Alphabetising
those erases the information.

When that happens, open the escape hatch **for that one file**:

```toml
[tool.ruff.lint.per-file-ignores]
# The registry lists platforms in publishing order; alphabetising loses that.
"myproject/platforms/__init__.py" = ["I001"]
```

Do not drop `I` from the project's `select` list to win one file. That trades a
single deliberate exception for every other file silently drifting, and the
next person has no way to tell which files had a reason.

For first-party detection to work at all, `src` must point at the import root
when it is not the repository root:

```toml
[tool.ruff]
src = ["skills/my-skill"]
```

Without it every local import is classified as third-party and the three blocks
collapse into two.

## 4. Type Annotations

Modern Python code **must** annotate every parameter and return type of all
public APIs.

- Use `X | None` instead of `Optional[X]`, and `X | Y` instead of `Union[X, Y]`.
- Import abstract types such as `Callable` and `Sequence` from
  `collections.abc`, not `typing`.
- Use built-in generics — `list[str]`, `dict[str, Any]` — not `List` or `Dict`.
- When the project's target version supports it (3.11+), annotate a method that
  returns its own class with `-> Self` (`typing.Self`).
- When the project's target version supports it (3.12+), use the `type`
  statement for complex aliases; otherwise `TypeAlias`.

## 5. Docstrings — Google Style

Write docstrings for **all public** classes, methods, and functions, in Google
style.

**`Raises:` follows the caller, not the visibility.** Write it on every function
whose caller has to handle the error, a private helper included. A private
`_parse_row()` that raises `ValueError` for its caller to translate into a
domain error is exactly where the next reader needs to be told; a public
function that raises nothing needs no section. The section names the condition,
not the message:

```python
def _dimensions(image: bytes) -> tuple[int, int]:
    """(width, height) of a PNG or JPEG.

    Raises:
        UploadError: The image is neither, or its size cannot be found.
    """
```

### 5.1 Module Docstrings — Say What the Module Does *Not* Know

Every module gets a docstring, and the useful ones do something a function
docstring never has to: they draw the module's boundary by naming what is
deliberately outside it.

```python
"""HTTP client for one wiki site.

Read-only: list a page's children, fetch a page with its attachments, and turn
an attachment download into the signed media URL it redirects to. Knows auth,
pagination and error envelopes; knows nothing about what the pages say.
"""
```

That last clause is the load-bearing one. "Knows nothing about what the pages
say" is a commitment: the next person tempted to parse a heading in this file
has been told, at the top of the file, that it belongs elsewhere. A docstring
listing only what the module does cannot stop that.

Write the negative half wherever a module sits in a layer:

- A transport client — "knows nothing about what it is fetching."
- A parser — "the only module here that knows the page layout."
- Shared domain logic — "only the shape a record takes is left to the backend."

Layering that lives solely in a directory tree is a convention people drift out
of. Layering restated at the top of each file is one a reader is reminded of
every time they open it.

## 6. Comments

### 6.1 When to Comment

Google's Python Style Guide fixes who you are writing for:

> Assume the person reading the code knows Python (though not what you're
> trying to do) better than you do.

That reader does not need the language explained. They need the intent. Three
rules follow:

- **Explain why, not what.** A comment that restates the line above it is
  noise.
- **Comment the tricky parts.** If you are going to have to explain it at the
  next code review, comment it now. This is a test of what you have actually
  had to explain — not a guess about what a reader might already know. If you
  caught yourself explaining it in review, in chat, or to yourself while
  writing it, that is the signal.
- Add `TODO`, `FIXME`, `HACK` markers with context.

There is **no line limit**. Write the shortest comment that still passes the
code-review test. Length is never the problem — a comment that answers a
question nobody asks is noise at one line, and a comment that saves a reader
ten minutes earns its five.

Design rationale still belongs in a spec document, not in a comment. The test
separates them cleanly: a reviewer asks "why is this line like this?", never
"what was the product reasoning behind this feature?"

Write every comment and docstring in **fluent English**, including domain terms
that exist in another language in the product. Translate the idea by rewriting
the sentence, not word by word. Non-English text belongs only in LLM prompt
bodies and user-facing strings, where the wording itself is the product.

### 6.2 Inline Comments

Use sparingly, separated by at least **two spaces** from code.

```python
timeout = 30  # Seconds; upstream SLA guarantees < 10s response
```

### 6.3 Section Headers

For longer scripts or example files, a single-line comment is sufficient to
separate logical sections. Follow the **Google style** — keep it minimal.

Order a module by kind: constants, then classes, then the helper functions,
then `main()`, then the `if __name__ == "__main__":` guard, which runs at import
time and must come after everything it calls. A module without `main()` stops
after its helpers. Data types and exceptions that a class's signatures name go
before that class, and a table that refers to functions, such as a dispatch
dict, goes right after the last of them.

```python
# Constants
MAX_RETRY_ATTEMPTS = 3
DEFAULT_TIMEOUT_SECONDS = 30


# Classes
class WikiClient:
    ...


# Helpers
def build_url(base: str, path: str) -> str:
    ...


# Main
def main() -> None:
    ...


if __name__ == "__main__":
    main()
```

A section header follows four rules:

- Use a single `# Section Name` line — no box decorations (`---`, `===`, `###`).
- The header is a **label** — place it directly above the code it describes,
  with **no blank line** between the header and the first definition.
- Two blank lines go **before** the section header (PEP 8 top-level separation).
- Prefer splitting into separate modules over adding many section headers.

### 6.4 Step Comments Inside a Function

A function that does several things in sequence reads as a list of steps when
the steps are visible. Separate each step with **one blank line** and head it
with a **one-line comment** saying what the step achieves — and why, when that
is not obvious:

```python
def fetch(url: str, *, token: str) -> dict:
    """Send one GET request and return the JSON body."""
    request = Request(f"{url}?{urlencode({'access_token': token})}")

    # HTTPError must come before OSError: it is a subclass, and its body
    # carries the vendor's error.
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            raw = response.read()
    except HTTPError as exc:
        raw = exc.read()

    # A body that is not an object is a failure too, not an empty result.
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise VendorError("Response is not a JSON object")
    return data
```

The rules that keep these from turning into noise:

- **Only where there are steps.** A function under about ten lines, or one that
  does a single thing, gets none. The docstring already says what it does.
- **A step comment is a heading, not a narration.** "Retry a cut-off body; the
  last error is the one reported" earns its line. "Loop over the attempts"
  restates the `for` and does not — the rule in
  [When to Comment](#61-when-to-comment) still applies.
- **The comment sits directly above its step**, with no blank line between them,
  as with a [section header](#63-section-headers). The blank line goes before
  the comment, and is what makes the step boundary visible.
- **An `except` whose order or reason is not obvious gets its comment** — a
  subclass that must be caught first, an error type the library raises where
  you would not expect it. That is the line a reviewer asks about.
- **Too many steps is a signal.** When a function needs five or more headings,
  the steps probably want to be functions of their own.

## 7. Error Handling

Exceptions, error types per integration boundary, credentials in messages and
exception chaining are covered in
[python-architecture.md](python-architecture.md#4-error-boundaries).

## 8. Classes, Functions, and Data

A module is already a namespace and a singleton, so anything a class does,
module-level functions plus module-level state can also do. Python will not
decide this for you — which makes it a design decision worth making
deliberately rather than by habit.

### 8.1 Class or Function?

The question to ask is not "will there be two of these?" but:

> **Is this a concept I can name, or a step in a procedure?**

A class when it is a thing a reader can point at — it has a noun for a name, a
set of state it carries around, and invariants that state must keep. A function
when it is one step of a flow and keeps nothing afterwards.

```python
# A concept: the connection details are carried, not re-passed
class WikiClient:
    def __init__(self, base: str, email: str, token: str) -> None: ...
    def page(self, page_id: str) -> Page: ...
    def children(self, page_id: str) -> list[dict]: ...


# A step: nothing survives the call
def page_location(url: str) -> tuple[str, str]:
    """(site base, page id) from a wiki page URL."""
```

Three things a class buys that the singleton argument misses:

- **It is one place to point at.** "How do we export to S3?" is answered
  by opening one class and reading four method names. Spread across a module's
  twenty functions, the same answer requires working out which are the public
  entry points and which are internal steps — a distinction a class draws with
  indentation.
- **It fixes the shape of the next one.** Adding a second backend means
  implementing the same methods, not inventing a new set of functions. That
  shape is what makes a registry (`{name: Class}`) possible at all; a module of
  loose functions offers a pile, not a template.
- **The blast radius is visible.** Changing a method can only affect that class.
  Changing a module-level function that shares module state with its neighbours
  means reading the whole file before you can say it is safe.

**"There will only ever be one instance" is not an argument against a class.**
It is the most common objection and it is the weakest: the reasons above are
about reading and extending the code, not about instantiating it twice. A
config object, a client for the one API a service talks to, a store backed by
the one state file — all are classes, and none will ever have a second
instance.

The real guard against wrapping everything in classes is narrower:

> **A class with one method and no state is a function wearing a costume.**

If `__init__` stores nothing that a later call reads, write a function.

**A helper that never touches `self` stays out of the class.** Reading image
dimensions from bytes is not behaviour of a publishing client; it is a pure
function that happens to be used by one. Leave it at module level with a
leading underscore, where its independence is the point.

### 8.2 Constants Belong to Their Owner

Choose where a constant lives by its meaning, public interface, and inheritance
requirements. Follow the repository's existing conventions; the number of
classes currently using a value does not determine its location.

- **Class-level defaults or extension points**: a class attribute is useful
  when the value belongs to the class's interface or subclasses should be able
  to override it. Use `ClassVar` to make that intent explicit to type checkers.
- **Module implementation details or shared constants**: keep them at module
  level, using a leading underscore for internal names. This is also valid when
  only one class currently uses them.
- **Per-instance configuration**: values that differ between clients, accounts,
  or requests belong on the instance or in an explicit configuration object.

For a class-level default:

```python
from typing import ClassVar


class ApiClient:
    """An API client with a default timeout subclasses may override."""

    DEFAULT_TIMEOUT_SECONDS: ClassVar[int] = 30
```

`ClassVar` marks a class variable and `Final` a no-reassignment intent, but
neither freezes a mutable value's contents, so prefer immutable values for
shared constants. Build a dictionary that carries account- or request-specific
data, such as headers, per instance.

#### Group Module Constants by Purpose

When a module has several constants, put the ones that serve one purpose
together, separate the groups with a blank line, and give each group **one
comment** saying why the values are what they are. A reader then learns the
reason once per group instead of guessing it per line, and the values that must
change together sit together:

```python
TIMEOUT_SECONDS = 60

# A job usually finishes within seconds; 24 checks 5s apart allow about two minutes.
POLL_ATTEMPTS = 24
POLL_INTERVAL_SECONDS = 5

# Creating a job makes the vendor download the input during the request, and
# that download sometimes fails with a transient timeout.
CREATE_ATTEMPTS = 3
CREATE_RETRY_SECONDS = 10
```

A constant whose name already says everything, like `TIMEOUT_SECONDS` above,
stands alone without a comment. When a group comment states the values' effect
(`24 checks 5s apart allow about two minutes`), write the arithmetic out, so
the comment visibly goes stale when a number changes.

### 8.3 Data: `dataclass` or Pydantic

Once a class is the answer, one split remains, and the line is **trust**, not
complexity:

| It is… | Use |
| --- | --- |
| Data this program built, with no behaviour | `@dataclass(frozen=True, slots=True)` |
| Data that arrived from outside — a request body, a config file, an env var | `pydantic.BaseModel` |
| Behaviour carrying state | a plain class |

Pydantic validates at the moment data arrives and nowhere else. Past that
boundary it is trusted, so everything downstream is a `dataclass` or a plain
object — a model threaded through the whole program re-validates the same data
on every hop and buys nothing for it.

```python
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Coordinate:
    """An immutable geographic coordinate.

    frozen=True makes it thread-safe and hashable; slots=True lowers the memory
    footprint and speeds up attribute access.
    """

    latitude: float
    longitude: float
```

Prefer `frozen=True` unless something genuinely mutates the instance, and
`slots=True` unless the class needs `__dict__`.

```python
# Pydantic — at the boundary, with the constraints in the field
from pydantic import BaseModel, Field


class CreateUserRequest(BaseModel):
    """Request model for the user creation endpoint."""

    email: str = Field(..., description="User email address")
    name: str = Field(..., min_length=1, max_length=100)
    age: int = Field(..., ge=0, le=150)
```

For a file a human edits, apply the strict model settings in
[python-architecture.md](python-architecture.md#5-configuration-and-secrets),
which also says what belongs in such a file in the first place.

### 8.4 One Pass, One Function

When two functions read the same input and repeat the same work to produce two
answers, write one function that returns both — a tuple for two values, a small
dataclass for three or more. Two functions over one pass read the files twice,
and the two copies of the loop drift apart.

```python
# Bad — the detail files are read twice, by two loops that must agree
def detail_rows(raw_dir: Path) -> list[str]: ...
def included_counts(raw_dir: Path) -> dict[str, int]: ...

# Good — one read, both answers
def detail_rows(raw_dir: Path) -> tuple[list[str], dict[str, int]]: ...
```

Signs a second function should be a second return value:

- Its body calls the first, or copies the first one's loop.
- Every caller calls both, on the same input.
- It exists only to return one field of what the first already computed.

Keep them apart when most callers need only one answer and the other is costly
to compute, or when the two answers change for different reasons.
