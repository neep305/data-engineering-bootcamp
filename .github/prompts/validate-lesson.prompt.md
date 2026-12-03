---
name: validate-lesson
description: "Validate a bootcamp lesson using its documented runner, with safety checks and explicit simulation versus integration results."
argument-hint: "Lesson path or week and level, e.g. Week 01 Level 1"
agent: agent
---

Validate the lesson specified in the user's request. Follow the repository's
[agent guidelines](../../AGENTS.md). This task is validation only: do not modify
lesson code, documentation, or dependency declarations to make checks pass.

## Identify the Target

- Resolve the requested week and level to an existing directory. If no target is
  given, use the active lesson file when unambiguous; otherwise ask for the target.
- Read the owning week's README, any level-local README, and the relevant runner
  implementation. Do not infer a runner's behavior from its filename or label.
- Check existing worktree changes and validate the current files without reverting
  learner work. Keep checks scoped to the requested lesson and its prerequisites.

## Choose and Run Checks

- Use documented commands and existing runners. State the working directory,
  required dependencies, services, and versions before executing checks.
- Inspect seeds, runners, and invoked scripts for resets, file deletion, external
  endpoints, and potentially billable operations. Confirm disposable targets;
  obtain approval for destructive or remote operations as required by the guidelines.
- Prefer the documented local or emulated setup. Use an isolated environment for
  dependency installation; do not change the user's global environment.
- Run the cheapest relevant check first, then the lesson's required checks when
  prerequisites are available. Do not invent a repository-wide test command.
- If blocked, report the missing prerequisite and any safe narrower check that was
  actually run. Do not silently substitute a simulation for integration testing.

## Report Results

Respond in the user's language. Include the target lesson and a compact table:

| Check and command | Working directory | Validation type | Result |
| --- | --- | --- | --- |

Classify each check as syntax, local simulation, or real-service integration.
Distinguish passed, failed, and not run. Summarize failures, missing prerequisites,
and generated artifacts. State what the results do not establish and the smallest
next step for any blocker. Never claim an unexecuted check passed.