# Codex skills

Personal, reusable Codex workflows in the Agent Skills format.

## Included skills

- `code-understanding-guide` — creates source-grounded reading guides that explain code paths, invariants, and what verification does and does not establish.
- `human-review-guide` — surfaces the human decisions, code paths, and verification gaps that matter when reviewing a change.
- `review-and-fix` — coordinates independent review, validates findings, fixes confirmed defects, and verifies the repairs. Includes a review protocol for environments without an installed `review-agent` skill.
- `project-start-guide` — guides users from capability requirements to class and function design, records unresolved decisions, and adds implementation checks to a project's `AGENTS.md` using a bundled template.
- `skill-examiner` — compares a skill's task outcomes with a skill-free baseline and evaluates the evidence.
- `test-case-design` — maps requirements to preexisting checks and selects new cases that detect distinct regressions before tests are written.
- `test-redundancy-audit` — compares an existing test inventory with its assertions and identifies cases that can be removed or combined while preserving checks.

### Development workflow

- `ai-development-workflow` — guides a change through the following seven stages and carries agreed decisions into the next stage.
- `requirements-definition` — uses questions to agree on the goal, scope, constraints, and acceptance criteria.
- `basic-design` — compares approaches and maps responsibilities, data flow, and effects on existing features.
- `detailed-design` — defines the responsibilities, inputs, outputs, dependencies, and failure behavior needed for implementation.
- `test-planning` — agrees on which behaviors to protect and prioritizes checks before individual test cases are designed.
- `implementation-issue-planning` — turns the design and test plan into issues with dependencies, acceptance criteria, and integration checks.
- `implement-agreed-design` — implements an agreed change and records its diff and verification results for the next stage.
- `verify-and-handoff` — checks acceptance criteria and regressions through normal entry points and coordinates independent review when the change is delegated through completion.

## Install

With Node.js and `npx` available, install one or more skills with:

```sh
npx skills add yaoresugi/develop-environment --skill code-understanding-guide --skill human-review-guide --skill review-and-fix --skill project-start-guide --skill skill-examiner --skill test-case-design --skill test-redundancy-audit
```

To install the complete development workflow, install the entry point, its seven stage skills, and `review-and-fix` for independent review. You can also install any stage on its own.

```sh
npx skills add yaoresugi/develop-environment --skill ai-development-workflow --skill requirements-definition --skill basic-design --skill detailed-design --skill test-planning --skill implementation-issue-planning --skill implement-agreed-design --skill verify-and-handoff --skill review-and-fix
```

To install only the review workflow:

```sh
npx skills add yaoresugi/develop-environment --skill review-and-fix
```

To install only the project planning guide:

```sh
npx skills add yaoresugi/develop-environment --skill project-start-guide
```

`review-and-fix` needs an environment with independent subagents to perform independent review. When delegation is unavailable, it performs permitted checks and reports that independent review did not run.

The source folders are under `.agents/skills/`. The root `AGENTS.md` guides contributions to this repository; it is not installed with a skill.
