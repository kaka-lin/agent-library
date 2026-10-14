---
name: api-doc-style
description: "API documentation authoring — a reference for an API you serve or a document of the third-party APIs you call: scope, section order, tables, notes, errors, and the HTML twin"
trigger: model_decision
paths:
  - "**/API_REFERENCE.md"
  - "**/API_REFERENCE.html"
  - "**/THIRD_PARTY_APIS.md"
  - "**/THIRD_PARTY_APIS.html"
---

# API Documentation Style & Conventions

An API document is read by someone composing or debugging a request, not by
someone browsing. Everything below serves that reader: fixed section order so
they can skim, tables for what the fields are, prose for why the constraints
exist, and errors they can act on.

**Apply when:** writing or editing a document that describes HTTP endpoints —
an API this codebase serves (`API_REFERENCE.md`) or the third-party APIs it calls
(`THIRD_PARTY_APIS.md`) — and any HTML twin.

This guide assumes [markdown-code-style.md](markdown-code-style.md) — 2-space
nested bullets, blank lines around blocks, fenced code with a language
identifier, anchors instead of section numbers. Only the API-specific rules are
here.

## 1. What the Document Covers

Two kinds of document follow these rules. They differ in who owns the API:

| Document | Describes | Typical name |
| --- | --- | --- |
| API reference | An API this codebase serves, for whoever calls it | `API_REFERENCE.md` |
| Third-party API document | The APIs this codebase calls, for whoever maintains the caller | `THIRD_PARTY_APIS.md` |

Do not call the second one an API reference: the name tells a reader the
codebase serves those endpoints. "Third-party" means outside this codebase, so a
service another team in the same company runs belongs here too.

**Either way, the document describes the API and nothing around it.** A reader
opens it to learn what an endpoint accepts and returns. How the program
schedules, retries and reacts belongs in its architecture document; what an
operator sets up belongs in the README. Keep out:

- **Config keys and environment variable names.** Write the value the API
  requires — the base URL, the permission scopes — not where this program
  stores it.
- **The caller's tuning**: retry counts, poll cadence, timeouts, page limits it
  stops at.
- **How the program handles an error**: what it stops, skips, retries or reports.
- **The program's own rules layered on the API**, such as "every post carries
  an image" when the API also accepts text. Written beside the API's rules, they
  read as the API's.

What does belong is the caller's side of each request, because it is what a
reader debugging the caller compares against: the parameter values it sends
(`Sends 100`) and which response fields it uses.

## 2. Section Skeleton

A domain gets one `##`; each endpoint under it gets one `###`. Inside an
endpoint the order is fixed:

1. ``### `METHOD /path` `` — the heading is the method and path in backticks and
    nothing else. No summary appended after a dash.
2. **One or two sentences** on what the endpoint does, and what it explicitly
    does *not* do. The negative half is what stops a reader assuming a side
    effect that isn't there.
3. **Request body example** in a ```` ```json ```` fence — every required
    field plus the optional ones a caller commonly sends, at real values, never
    placeholders (`"account_id": 1`, not `"account_id": <int>`); the Body table
    owns the full list. Where fields are mutually exclusive, show the source a
    real integrator sends.
4. `**Parameters**` table — only when the path or query carries parameters.
5. `**Body**` table — only when the request has a body.
6. Notes on the tables, as a bullet list directly under them.
7. ``**Response** `<status> <reason>` `` — status and reason phrase in the
    label, example, then how the result is obtained.
8. `**What the job produces:**` — only for an endpoint that creates or mutates
    something. What lands where, and what does not get overwritten.
9. `**Errors**` table, plus notes. A third-party API's errors go once per
    service instead, at the end of its domain.
10. `**Not implemented:**` — only when a real gap exists.

The domain's `##` opens with what is true for every endpoint below it, in this
order:

1. One sentence on what the service is for.
2. Connection facts as `Name: value` bullets — the literal base URL, and the
    API version when paths carry one.
3. Authentication: one line on the scheme, then bullets for what it requires —
    permission scopes, lifetime, how it is renewed.

Write the base URL itself, never the config key that holds it: the URL is a fact
of the API, and the reader should not need a second file to learn where a call
goes. When some endpoints sit outside the versioned root — token endpoints often
do — name them under the version bullet, keep their headings as plain paths, and
say in their description that the path carries no version.

A prerequisite that makes every call fail — separate billing, a provider
setting — goes here once rather than per endpoint.

## 3. Request Before Response

Order is params → response → errors. The reader arrives holding a request they
are trying to build, so they need the body first; the response matters after
they can send one.

## 4. The Parameters Table

Every path and query parameter gets a row under `**Parameters**`, ahead of the
Body table. A parameter mentioned only in prose (`Query: limit=100`) is one the reader has
to hunt for, and an undocumented path parameter leaves them guessing which id
goes where.

Five columns, in this order:

| Name | In | Type | Required | Description |
| --- | --- | --- | --- | --- |
| `account_id` | path | integer ≥ 1 | yes | The account whose orders are listed |
| `status` | query | `open` \| `closed` | no | Omitted lists both |
| `limit` | query | integer 1–100 | no | Omitted returns 20 |
| `cursor` | query | string | no | Taken from the previous page's `next` link |

Rules for each column:

- **In** — `path`, `query` or `header`. One table with this column, rather than
  a heading per location, keeps the whole request in one place. A heading per
  location also works, but pick one per document.
- **Required** — what the API demands, not what this caller happens to send. A
  path parameter is always `yes`. A parameter the caller always sends but the
  API treats as optional reads `no`.
- **Description** — the omitted-parameter default, as in the Body table. For a
  third-party API, add the value this caller sends (`Sends 100; omitted
  returns 20`).

The column rules of the Body table — constraints in Type, one short line per
cell, widest column last — apply here too.

Two kinds of parameter need a decision:

- **Sent on every call** — an auth token, a session header. Describe it once in
  the domain's `##` paragraph; a row in every table buries the parameters that
  differ.
- **Never built by hand** — a pagination cursor, the components of a link the
  API returned. Give it a row anyway, so the reader can see what the URL is made
  of, and say where its value comes from.

## 5. The Body Table

Four columns, in this order:

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| `account_id` | integer ≥ 1 | yes | Stamps the row this job creates |
| `source` | object | yes | Which stored order to ship |
| `source.kind` | `order` \| `return` | yes | Selects the ids below |
| `source.order_id` | string | for `order` | An order in the order collection |
| `shipping` | object | no | Omitted ships with the server defaults |
| `shipping.speed` | `economy` … `same_day` | no | Keep the checkout speed |

Rules for each column:

- **Name** — the dotted path, one row per leaf, and the parent object gets its
  own row too. This keeps a nested body in one table instead of a table per
  object, and the reader can see the whole shape without scrolling between
  tables.
- **Type** — carry the constraint, not just the JSON type: `integer ≥ 1`,
  `integer 15–120`, `` `order` \| `return` ``. A bare `integer` sends the reader
  looking for the range somewhere else.
- **Required** — `yes`, `no`, or the condition that makes it required
  (`` for `order` ``). A conditional field is not optional and must not read `no`.
- **Description** — **what happens when the field is omitted**, which is the
  default. `Keep the checkout speed` earns its cell; `Shipping speed` restates
  the Name column and earns nothing.

Two hard limits:

- **One short line per cell.** Anything needing a clause, a reason, or an
  example belongs in the notes list. A table whose cells wrap to three lines has
  stopped being a table.
- **Widest column last.** Put the long free-text column at the right edge so the
  narrow columns stay aligned.

## 6. Notes Below the Table

The table says *what*; the notes say *why*. Put the bullets directly under the
table, one per thing that genuinely needs a reason — not one per field. Give
them no lead-in label: a list right under a table or a response example is
plainly about it, and a label repeated on every endpoint is noise.

```markdown
- **`shipping.insured`** — a JSON boolean and nothing else, because insurance
  triggers a charge and a malformed body must never switch it on: `"true"`,
  `"yes"` and `1` are all rejected.
```

The reason is the point. A constraint stated without it reads as arbitrary, and
the next person to touch the endpoint relaxes it.

### 6.1 A Note Need Not Be a Field

Key each bullet by a bolded concept, which is usually a field name in code
formatting but does not have to be:

- **An absent parameter** — `**No url parameter**`, when its absence is a
  deliberate design decision a caller would otherwise ask about.
- **A rule spanning levels** — `**Unknown fields**`, when the same rule holds at
  the top level and inside every object.
- **A cross-reference** — ``**`shipping` on the return endpoints**``, when
  another endpoint accepts the same object with different semantics.

### 6.2 Enumerations Get Nested Bullets

A note that lists cases follows the Markdown rule's "Enumerations Become
Lists": nest a sub-bullet per case under a lead-in line, never a prose wall.

```markdown
- **`shipping.speed`** — omitted ships at the speed chosen at checkout; naming
  a value overrides it. Checkout offers `standard`, `express` or `overnight`,
  so relative to what the customer chose:
  - `economy`, `ground` — always slower than it
  - `standard`, `express`, `overnight` — the same tier or a step either way
  - `priority`, `same_day` — always faster than it
```

### 6.3 Never Restate an Error

Notes must not repeat a condition the error table owns. Point at it instead —
"The codes are in the error table below." Two statements of one rule drift apart.

## 7. The Response Section

Write ``**Response** `202 Accepted` `` — the status goes in the label so it is
read before the body. Then the body in a fence.

Carry the HTTP reason phrase (`200 OK`, `201 Created`, `202 Accepted`,
`302 Found`), not a `Status` prefix. The phrase states what the code means:
`202 Accepted` already tells the reader the work is not done yet.

For an asynchronous endpoint, say **why** it is asynchronous with a measured
number, then where to poll:

```markdown
Booking the carrier runs in the background — measured ~90 s on a typical
order — so the result arrives by polling [`GET /jobs/{job_id}`](#get-jobsjob_id).
```

A measured number is what tells the reader whether to poll or to show a
progress UI. "May take a while" tells them nothing.

Two things this section must get right:

- **A job failure is not an HTTP error.** Once the request is accepted, failures
  surface through the job's own error contract. Say so once here, link to the
  taxonomy, and keep those failures out of the Errors table.
- **Do not split Response into success and error subsections.** The Errors table
  already is the error half. Splitting it reads as two competing contracts and
  guarantees one of them goes stale.

### 7.1 Pagination

Explain a paged list where it is first returned: in the response notes of the
first list endpoint, not in a section of its own. The reader meets the `next`
link in that response example and needs the explanation beside it. Other list
endpoints say they page the same way and link back.

Walk through it call by call, as a nested list:

```markdown
- **`next` is the URL of the next page**, present only past `limit` rows. It
  repeats this request — same path, same ids — plus a `cursor`. With 250 rows:
  - Call 1: `/orders?limit=100` returns rows 1–100; `next` carries `cursor=A`
  - Call 2: the previous `next` returns rows 101–200; `next` carries `cursor=B`
  - Call 3: the previous `next` returns rows 201–250; no `next`, so the list is done
```

The sequence answers what a one-line "follows `next` until absent" does not:
why the link still carries the parent's id, and how the caller knows it is
done. When the example shows a `next` link that the real data would not
produce, say so, so the reader does not go looking for it.

## 8. The Errors Table

For an API you serve, three columns (`Status`, `` `code` ``, `When`), plus a
`#` gutter when check order matters.

```markdown
**Errors**, checked in this order:

| # | Status | `code` | When |
| --- | --- | --- | --- |
| 1 | 422 | `validation_error` | Body shape: no `source`, or an unknown top-level field |
| 2 | 404 | `order_not_found` | The order is missing, not this account's, or cancelled |
| 3 | 422 | `invalid_insured` | `shipping.insured` is not a JSON boolean |
| 4 | 409 | `address_required` | The order has no address the carrier accepts |
```

- **Rows follow the server's check order, not the status codes.** The order is
  load-bearing: a 404 must precede a 409 or the status code leaks whether an id
  exists. Sorting the table by status would document a contract the server does
  not honour.
- **Number the rows when the order matters.** Interleaved codes
  (422 → 404 → 422 → 409) look unsorted without it; numbered, they read as
  deliberate. State the order in the label — `**Errors**, checked in this order:`.
- **`When` states the condition, not the message.** The `message` field is prose
  the server may reword; the condition is the contract.
- **One row may carry several codes** when the condition is identical — a group
  of per-field range violations, for instance. Better than four near-identical
  rows.

Below the table, note only what the rows cannot express:

- **Codes deliberately merged**, and why. One `order_not_found` across three
  lookups is a security decision — separate codes would reveal which ids exist.
- **Failures that land on the job, not the request**, with their `code` /
  `reason` pair, so a reader does not go looking for an HTTP status that never
  arrives.

### 8.1 Errors of a Third-Party API

The caller cannot see the server's check order, so the table above does not
apply. At the end of each service's domain, under its own `###`, show the error
envelope once in a fence, then what each code means:

```markdown
| `code` | Meaning |
| --- | --- |
| `24` | The resource does not exist; also returned for a reply sent right after its parent was published |
```

- **Only codes seen and confirmed.** The vendor's full catalogue is the vendor's
  documentation; copying it buries the few that matter here.
- **No handling column.** What the program does with each code is its own
  behaviour and belongs in the architecture document.
- **Facts about repeating a call stay**, because they are the API's: a
  publish that timed out may already have gone through.

## 9. Documenting Known Gaps

When an endpoint ships with a real gap, name it:

```markdown
**Not implemented:** no per-account authorization on return shipments.
`account_id` is caller-declared, so any caller can buy a charged label against
any visible order. The order endpoints share the gap, but it needs real auth
before this path serves an end user.
```

Three parts, all required: what is missing, what it lets a caller do, and what
it blocks. A reader integrating against the endpoint has to know an auth check
is absent — discovering it in production is worse than reading it here.

Write it as a statement of current behaviour, not a `TODO`. Tracking belongs in
the issue tracker; the reference documents what the API does today.

## 10. Language and Tone

- **One language: the readers' working language.** Present tense, active
  voice. Describe the API's behaviour, not the caller's journey.
- **No hand-maintained translation beside it.** Two copies drift, and once they
  do neither can be trusted. A document that must also serve readers of another
  language needs a translation process with one designated source, not a second
  file edited by hand.
- **Say where a thing is, directly.** "The URL is `https://…`", not a note that
  it is not under some other URL, or that the parameters listed are only
  illustrative.
- **Explain why** wherever a constraint would otherwise look arbitrary —
  billing, a security boundary, a vendor quirk. This is what separates a
  reference from a restatement of the schema.

## 11. The Hand-Maintained HTML Twin

When the repo keeps a `.html` beside the `.md`:

- **Both files change in the same edit.** Never leave the twin for later — a
  half-updated pair is worse than one stale file, because neither can be trusted.
- **They must be content-equivalent, not byte-identical.** Styling is HTML-only:
  a CSS gutter rule, chip padding, column widths, and table classes have no
  Markdown expression. Say so when it comes up rather than trying to fake it in
  Markdown.
- **Scope styling to a class**, never to the bare element. A rule on `table`
  reaches every table in the document; a rule on `table.ordered` reaches the one
  that needs it.
- **Verify by stripping markup from both files**, collapsing whitespace and
  diffing the section you touched; only whitespace around code chips may
  differ.
