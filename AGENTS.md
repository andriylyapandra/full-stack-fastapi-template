# Agent Workflow

## Communication and Environment

- Start every user-facing progress or final message with the current local date and time in `YYYY-MM-DD HH:mm` format, using the `Europe/Kyiv` timezone.
- Assume the user works on Windows 11 and prefers Git Bash (MinGW) commands when shell commands are useful. Write commands that work from the repository root unless stated otherwise.
- Give concise progress updates during multi-step work. Keep the final report self-contained.

## End-to-End Task Process

### 1. Understand the Request and Repository

1. Read the task statement and all applicable repository instructions before changing files. Identify the authoritative requirements and their locations.
2. Inspect the repository structure, relevant existing code and documentation, Git branch/remotes, and working tree. Preserve existing user work; do not overwrite unrelated edits or files.
3. Translate the task into concrete requirements and acceptance criteria. Record assumptions, dependencies, risks, and questions that could change scope or implementation.
4. If information is missing, inspect available files and connected project context first. Ask the user only for decisions that cannot be inferred and materially affect the result; continue independent analysis while waiting.

### 2. Prepare and Agree on a Plan

1. For any task with multiple steps, create or update `flow/plan.md`. If the folder does not exist, create it. Preserve prior progress and notes; never replace a plan wholesale when it already contains work.
2. Organize the plan into numbered phases and actionable items. For each item, include:
   - the intended change or investigation;
   - the requirement it addresses;
   - how completion will be verified;
   - dependencies or decisions, if any.
3. Separate analysis, implementation, verification, documentation, and delivery steps where that makes progress clear. Identify optional suggestions separately from required scope.
4. Present the proposed plan to the user, summarize important tradeoffs and open decisions, and explicitly ask whether the plan is acceptable. **Do not begin implementation until the user approves the plan.**
5. If the user objects or proposes changes, revise the plan and show the changed version. Ask for approval again. Repeat this review cycle until the user approves or cancels the task. Treat explicit approval such as “OK” or “proceed” as approval.
6. Once approved, record the approval and the approved scope in `flow/plan.md`. Do not ask for approval again for routine implementation choices already covered by the plan.

### 3. Execute the Approved Plan

1. Work through plan items in order unless a documented dependency requires a different order. Before starting an item, mark it `in_progress` in `flow/plan.md`.
2. Make focused changes that satisfy the accepted criteria. Check the task statement while implementing; do not add unrelated features or silently change approved behavior.
3. When a reasonable implementation choice is needed, make the lowest-risk choice consistent with the task and repository conventions, and document it. Ask the user only when the choice materially changes behavior, scope, data, or delivery.
4. If an issue blocks an item, record the evidence and options in a focused file under `flow/results/` (create the directory if needed), mark the plan item `blocked`, and continue other independent approved work. Clearly state any decision needed from the user.
5. Delegate only when subagents are available and the work benefits from parallel analysis. Give each agent a bounded task and avoid parallel file edits that could conflict. Do not delegate implementation if the plan or user restricts delegation.
6. Record important commands, findings, changed files, and decisions in `flow/plan.md` or the relevant result report. Do not claim a command ran unless it actually ran.

### 4. Verify and Record Results

1. Verify each item against its acceptance criteria and the original task. Run the relevant checks required by the task and repository. Add or update tests when they are part of the approved work or needed to verify changed behavior.
2. Record the actual commands and outcomes in a result file under `flow/results/`. Include failures, skipped checks, and limitations accurately.
3. After recording evidence, update the corresponding plan item with its result and final status. Mark an item `done` only when its result is documented and the acceptance criteria have passed. Otherwise leave it `in_progress` or `blocked` with a clear explanation.
4. Review the final diff and Git status. Confirm no unrelated user changes were included, no required task item was skipped, and documentation matches the implemented behavior.
5. Complete a final cross-check against the authoritative task statement and summarize coverage of every requirement.

### 5. Commit and Deliver

1. Commit when the user or approved plan requests it, or when repository instructions require it. Stage only files belonging to the approved task.
2. Use clear English commit subjects. For planned work, include the plan item or phase number when appropriate and put the expanded explanation in the commit body.
3. Before publishing, deployment, or any other external write, make the result concrete and reviewable. Push or deploy only when explicitly requested or authorized by the approved plan.
4. At completion, report what changed, where to find it, how it was verified, the commit/push status when applicable, and any remaining blockers or decisions. Do not report completion while required plan items remain unfinished.

## Plan and Report Status Vocabulary

Use these statuses consistently in `flow/plan.md`:

- `pending` — not started;
- `in_progress` — currently being worked on;
- `done` — completed and supported by a recorded result;
- `blocked` — cannot proceed until a stated dependency or decision is resolved;
- `skipped` — explicitly removed from scope, with the reason recorded.

Keep reports factual and concise. Link each report to the relevant plan item, list the commands or evidence used, and distinguish verified facts from assumptions or proposals.
