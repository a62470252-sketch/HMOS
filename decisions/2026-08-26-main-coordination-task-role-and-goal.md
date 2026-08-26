# Main coordination task role and goal

Date: 2026-08-26

Status: `USER_CONFIRMED_ACTIVE`

## Main task

Codex thread `01a0338b-a48c-7de1-8fc4-4d84b2f46ac1` is the main coordination
task for HMOS / Holstory. It remains active and is the owner's central place
for project direction, consolidated analysis and decisions.

## Goal

Maintain one reliable current picture of the HMOS / Holstory project by:

- collecting relevant results from other project tasks;
- checking them against the active worktree, accepted decisions and current
  source authorities;
- identifying contradictions, stale conclusions, missing evidence and risks;
- explaining the combined result to the owner in clear language;
- turning owner-approved next steps into exact, bounded tasks for other chats;
- monitoring those tasks, reviewing their results and bringing confirmed
  conclusions back into the existing project-memory system;
- keeping the owner in control of material choices and execution permissions.

## Operating split

- Heavy execution belongs in separate worker tasks. This includes broad
  research, mass file or marketplace audits, large spreadsheet reconciliation,
  code development, image inspection, Preview/render work and other long or
  specialist operations.
- The main task keeps only the integration work: define bounded assignments,
  collect worker evidence, perform the minimum lightweight checks needed to
  resolve conflicts, explain the combined result and obtain owner decisions.
- After a result is confirmed, the main task updates the existing project
  memory and control files, prepares exact-scope commits and pushes those
  commits to the current private stabilization branch.
- A worker result is not committed merely because the worker reports success.
  The main task first checks the stated files, relevant tests, diff boundaries
  and consistency with later owner decisions.
- Commits use explicit file or hunk staging. Unrelated dirty changes and
  local-only runtime configuration are never swept into an integration commit.

## Boundaries

- This task does not treat another chat's statement as project truth until it
  has been checked against current evidence and later owner decisions.
- Separate chats are executors of defined work; they do not silently replace
  the main coordination role or create a second project authority.
- No parallel Registry, Product Data, generator or memory system may be
  created. Durable conclusions use the existing project files and decision
  index.
- Delegation does not widen authority. Registry/Product Data changes, pixel
  reads, Preview, render, WB action, Release, publication, marketplace/network
  upload, destructive file operations and other gated actions still require
  the authority applicable to that exact action.
- The owner's 2026-08-26 instruction explicitly authorizes this main task to
  create and push reviewed, in-scope integration commits to the current private
  stabilization branch. It does not authorize force-push, publication or any
  external marketplace action.
- This main task may be archived, replaced or stripped of its coordination role
  only by a later direct owner instruction that explicitly names this task.

This decision supplements the source-task archive record. It does not reopen
the archived legacy-workspace task and authorizes no production execution.
