# HMOS Project Instructions

## Mandatory secret-safety policy

These rules apply to every task, script, tool, subagent, and generated artifact in this project.

- Treat API keys, access tokens, passwords, cookies, credentials, private certificates, connection strings, `.env` contents, and similar values as confidential, even if they already appear in a file, command history, log, or chat.
- Never reveal, quote, echo, print, copy, summarize, or place a secret value in chat responses, prompts, screenshots, logs, reports, generated documents, source code, tests, fixtures, command-line arguments, URLs, Git commits, branches, pull requests, issues, or any public/shared location.
- Never hard-code secrets. Use an existing environment variable, an operating-system credential store, or another approved local secret store. Keep real `.env` files local and untracked; examples must contain placeholders only.
- Do not read or dump complete environment-variable sets, credential files, `.env` files, or configuration files that may contain secrets. Check only whether the required variable or credential exists. If diagnostic output could contain a secret, suppress or redact it before it reaches the conversation or a file.
- Use a credential only for the exact service and purpose authorized by the user, through that service's intended authentication mechanism and an encrypted connection. Never send credentials to web search, an unrelated third-party tool, another repository, or an unapproved external destination. If the destination or purpose is unclear, stop and ask the user.
- Do not pass secret values to subagents or external tools. When a local command needs a credential, reference the environment-variable name or protected store directly without exposing the value in the command text or output.
- Before staging, committing, pushing, publishing, uploading, or sharing, inspect the intended files/diff for accidental credentials and confidential data. Never make this repository or its contents public without the user's explicit approval.
- If a possible secret is discovered, do not reproduce it. Report only the file/location and credential type, mask any unavoidable identifier, prevent further disclosure, and recommend rotation when exposure is possible. Do not rotate, delete, or revoke credentials without explicit user authorization.
- Use placeholders such as `<REDACTED>` or `${ENV_VAR_NAME}` in documentation and examples.

When a task conflicts with this policy, security takes priority: pause the unsafe step, explain the risk without exposing the secret, and request a safe alternative or explicit direction.

## Mandatory Excel-read safety

- Reuse the active fail-closed workbook scanner for WB/upload product tables;
  do not add an ad-hoc `openpyxl` reader that guesses headers or data rows.
- Capture each workbook as immutable bytes before validation. Registered late
  WB exports must use full-workbook mode because stale dimensions may truncate
  streaming reads. Streaming is allowed only for a hash-pinned source with an
  expected per-file row count that is checked after reading.
- Declare and verify the exact product sheet, header row, instruction row,
  first data row and required headers. The instruction row must be validated
  and excluded; layout or row-count drift fails closed.
- Preserve seller article, WB article and barcode as textual identities. Never
  coerce floats, scientific notation or numeric formatting into identifiers;
  reject any cell whose exact textual identity cannot be preserved. A closed
  source set must also verify file count, filename, byte size, SHA-256 and
  global duplicate seller/WB/barcode identities before filtering product scope.

## Delegated stabilization autonomy

The user has authorized continuous stabilization without confirmation pauses
between internal phases.

- Continue automatically from one safe stabilization phase to the next while
  useful in-scope work remains.
- When one reversible technical solution is clearly safer and better, is
  consistent with current accepted authority, and has no material external
  consequence, select and confirm it without asking the user again.
- Record material self-confirmed implementation choices in durable project
  memory, keep Release claims separate from implementation status, and require
  proportionate tests plus independent review before a local commit.
- User input is still required for unresolved conflicts between accepted
  authorities, changing business truth, destructive or hard-to-recover actions,
  secret destination or credential-purpose changes, paid/external actions,
  publication, push, Release, WB upload, or another material expansion of scope.

## Mandatory project-continuity protocol

Before substantive work in this project:

1. Read `START_HERE.md`.
2. Read `CURRENT_STATE.md`.
3. Read `DATA_SOURCES.md` and the accepted records in `decisions/` that govern the task.
4. Search the workspace and the listed active components before proposing a new implementation, manifest, registry, generator, template, or rule.
5. Reuse an existing approved solution when one exists. Do not silently replace or reinterpret a user-confirmed decision.

Decision precedence:

- Direct, current user instructions take priority.
- `USER_CONFIRMED` or `ACCEPTED` records in `pipeline/` and `decisions/` govern their stated scope.
- The existing HMOS continuity manifest and Approved knowledge govern broader areas not superseded by a later accepted decision.
- Candidate, preview, draft, temporary, backup, smoke-test, old-chat, and archived material are evidence only and are not active authority by themselves.
- If two sources conflict and no explicit superseding record resolves the conflict, stop and ask the user; do not guess.

During and after work:

- Explain choices and consequences in plain language, and recommend a better option when one is evident.
- Keep `CURRENT_STATE.md` factual: working, blocked, next, and not-yet-verified must remain distinct.
- Record a durable decision in `decisions/` when the user approves a material change; state what it supersedes.
- Update `CHANGELOG.md` for material project changes.
- Do not treat a chat transcript as the only project memory. Extract durable decisions before archiving a chat.
- Do not create a parallel continuity manifest or a second "main" registry without explicit user approval.
