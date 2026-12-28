# Circle — Customization Guide

This guide explains how to customize Circle for your team and projects. You can change everything from team principles to individual role behavior.

## Quick Customization

If you just want to tweak how Circle works for your project, here are the most common changes:

| What you want to do | How |
|---|---|
| **Make Circle understand your project** | **Create a Knowledge Pack (see Section 1 below)** |
| Give a role extra instructions for your project | Create a config file (see Section 2 below) |
| Change the team's working principles | Edit `plugins/circle/resources/soul.md` — plain text, takes effect immediately |
| Add a document template for the Documentation Steward | Drop a `.md` file in `plugins/circle/resources/templates/docs/` |
| Add a new role to the circle | Create a folder and skill file (see Section 3 below) |

## Customization Layers

| Layer | What | Where | Friction |
|---|---|---|---|
| **Soul** | Team principles | `plugins/circle/resources/soul.md` | Edit file, instant effect |
| **Knowledge Pack** | Project-aware roles | `docs/circle/` in your repo | Create Markdown files |
| **Per-project config** | Role overrides, templates | `~/.circle/projects/<project>/config.yaml` | Create YAML file |
| **Role behavior** | Role definitions | `plugins/circle/skills/<name>/SKILL.md` | Edit SKILL.md |
| **Templates** | Document templates | `plugins/circle/resources/templates/` | Drop .md file |
| **New role** | Add a circle member | `plugins/circle/skills/<name>/SKILL.md` | Create directory + file |
| **PR review** | PR review with CLAUDE.md compliance | `/circle:pr-review <PR>` | Invoke on any open PR |

---

## 1. Project Knowledge Packs

A Knowledge Pack makes Circle understand your project. It's a set of Markdown files committed to your repo that Circle roles can read. CLAUDE.md handles coding standards; the Knowledge Pack handles everything else — domain, architecture, build, integrations.

### Step 1: Create knowledge files

Create `docs/circle/` (or `Docs/circle/`) in your repo with these files:

| File | What to include | Target size |
|---|---|---|
| `project.md` | Product name, team, stakeholders, multi-region context, business rules | ~80 lines |
| `domain.md` | Domain vocabulary, data types, terminology glossary, canonical names | ~120 lines |
| `architecture.md` | Layer diagram, DI patterns, navigation, state management, migration boundaries | ~150 lines |
| `build.md` | Build commands, CI pipelines, test commands, release process, environments | ~80 lines |
| `integrations.md` | SDKs, health platforms, analytics, auth, feature flags, project management | ~100 lines |

Each file starts with a metadata comment for staleness tracking:

```markdown
<!-- circle-knowledge | last-reviewed: 2026-03-04 | owner: @yourhandle -->
# Your Title

Content organized with ## headers...
```

For cross-platform projects sharing domain vocabulary, add a sync marker:

```markdown
<!-- shared-origin: my-domain | sync-with: other-repo/docs/circle/domain.md -->
```

### Step 2: Create config template

Add `docs/circle/config.yaml` to your repo. This maps knowledge files to Circle roles:

```yaml
agents:
  scope:
    context_files:
      - docs/circle/project.md
      - docs/circle/domain.md

  refine:
    context_files:
      - docs/circle/project.md
      - docs/circle/domain.md

  arch:
    context_files:
      - docs/circle/project.md
      - docs/circle/domain.md
      - docs/circle/architecture.md
      - docs/circle/integrations.md
    extra_instructions: |
      Use domain-specific skills for architecture decisions.

  impl:
    context_files:
      - docs/circle/project.md
      - docs/circle/domain.md
      - docs/circle/architecture.md
      - docs/circle/build.md
      - docs/circle/integrations.md
    extra_instructions: |
      Run build verification before committing.

  qa:
    context_files:
      - docs/circle/project.md
      - docs/circle/domain.md
      - docs/circle/architecture.md
      - docs/circle/build.md

  pr-review:
    context_files:
      - docs/circle/project.md
      - docs/circle/architecture.md
      - docs/circle/build.md

  ux:
    context_files:
      - docs/circle/project.md
      - docs/circle/domain.md

  security:
    context_files:
      - docs/circle/project.md
      - docs/circle/architecture.md
      - docs/circle/integrations.md
```

### Step 3: Activate

Run `/circle:init`. It finds the config template at `docs/circle/config.yaml`, shows it to you and, after your yes, copies it to `~/.circle/projects/<project>/config.yaml`. Each mapped role now loads its project knowledge automatically. Scope, Refiner, Experience Designer, Architecture Owner, Security Guardian, Implementer, Quality Guardian, E2E Author and PR Review read `context_files`; the other roles ignore it.

New team members: clone the repo → `/circle:init` → accept the config → done.

### Design principles

- **Complement, don't duplicate**: CLAUDE.md owns coding standards. Knowledge Pack owns domain, architecture, build, integrations. Never overlap.
- **Shard by concern, not by role**: 5 files by topic. Roles compose what they need via config. One vocabulary change propagates to all roles.
- **Budget tokens**: Keep each file under 500 lines (~2000 tokens). The heaviest role (Implementer) loads ~5000 tokens of knowledge pack — about 2.5% of the context window.
- **Dual purpose**: Knowledge files serve as both AI context and human-readable project documentation.

---

## 2. Per-Project Configuration

This is a settings file that tells Circle roles how to behave differently for a specific project. You can create it manually or use a Knowledge Pack config template (see above).

Create `~/.circle/projects/<project-name>/config.yaml`:

```yaml
# Instructions for specific roles
agents:
  arch:
    context_files:
      - docs/ARCHITECTURE.md
    extra_instructions: |
      This project uses a layered architecture with dependency injection.

  impl:
    extra_instructions: |
      Follow project coding standards and existing conventions.

# TDD (Test-Driven Development)
# Enabled by default. The Implementer enforces red-green-refactor via /circle:tdd.
# The Quality Guardian verifies TDD compliance in commit history.
tdd:
  enabled: true           # Set to false to disable TDD workflow
  enforcement: hard       # hard = QA blocks on violation; soft = QA warns only
# You can also turn TDD off for one piece of work when a role asks; the notes record it and tests are still required.

# Handoff digest (Phase 2 — token reduction)
# When true, each role writes a compact handoff-digest.md at handoff and
# downstream roles read it as their primary input (escalating to the full
# document on demand). guardrails builds its Traceability table from the
# digest too. Default false = roles read full upstream docs as before.
# Currently wired on the scope→arch hop only.
handoff:
  digest: false           # Set to true to enable digest handoff

# Where /circle:greenfield stops for you
# three (default) = requirements, plan with security, result before publishing
# every-phase = also a confirmation after each role
# Failed gates and blocking questions always stop it.
greenfield:
  checkpoints: three
```

See `plugins/circle/resources/templates/config-example.yaml` for a fuller example.

### Test evidence

After verifying a code change, the Quality Guardian writes a package to `~/.circle/projects/<project>/output/evidence/<session or ticket>/`: a report, a text for the PR (`pr.md`) and one for Linear or Jira (`comment.md`). Nothing is posted without your yes.

Screenshots are optional and never change the verdict when they are not taken:

```yaml
test_evidence:
  visual: suggest   # suggest (default) asks once when the interface changes; on always takes them then; off never does
  max_captures: 5   # images per ticket

agents:
  qa:
    extra_instructions: |
      For visual checks, start the app with <your command> and capture with <your tool>.
```

Circle names no capture tool: without one in `config.yaml` or in an installed platform skill, the visual scenarios are reported as not run. For iOS, copy the example in the [circle-ios README](../plugin-ios/README.md#simulator-captures-for-test-evidence).

Two things are not set in this file. Circle detects the domain (`software`, `business`, `personal`, or `general`) from the files in your project. `/circle:greenfield` proposes the optional phases at its requirements stop; security is always included.

---

## 3. Adding a New Role

1. Create the directory: `plugins/circle/skills/<name>/`
2. Create `SKILL.md` with this template:

```yaml
---
name: <name>
description: "<Role Name> — <One-line purpose>. <When to use>."
---

# <Role Name>

You energize the **<Role Name>** role in the Circle.

## Soul
Read and embody the principles in `../../resources/soul.md`.

## Your Role
<2-3 sentences about the role's purpose and accountabilities>

## Domain Detection
<Standard domain detection block>

## Input Prerequisites
<What files to read, error if missing>

## Process
1. <Step-by-step execution>
2. <Save output to ~/.circle/projects/{project}/output/<name>/>

## Handoff
> **<Role Name> — Complete.**
> Output saved to: <path>
> Next suggested role: <recommendation>
```

3. Done. Claude Code and Codex discover the skill through the universal plugin.
4. Optionally add to `greenfield/SKILL.md` workflow sequence.

---

## 4. Adding a New Template

1. Drop a `.md` file in the appropriate directory:
   - `plugins/circle/resources/templates/docs/` — for the Documentation Steward
   - `plugins/circle/resources/templates/software/` — for roles (PRD, architecture, etc.)

2. Use `{placeholder}` patterns for dynamic content.

3. The Documentation Steward will automatically discover and list new templates in the docs/ directory.

---

## 5. Modifying the Soul

Edit `plugins/circle/resources/soul.md`. Changes take effect on the next skill invocation.

The Soul is loaded by every role and sets the behavioral foundation. It includes both team principles and holacracy alignment guidelines. Keep it concise and principle-based.

---

## 6. Adding to the Greenfield Workflow

To add a new role to the greenfield orchestrator:

1. Edit `plugins/circle/skills/greenfield/SKILL.md`
2. Add the role to the workflow sequence
3. Add to the "Role Sequence Detail" table
4. Decide which of the three stops covers it, and add its gate if it has one

---

## 7. Host Execution

Circle uses the model, tools, permissions, and delegation mechanism provided by the current host session. Skills must not require Claude- or Codex-specific model routing.

PR review's two reviewers and the council's five advisors default to `sonnet`, and the council's critic to `opus`; change this with `pr_review.agent_a.model`, `pr_review.agent_b.model`, `council.advisors.model` and `council.critics.model` (`inherit` = session model). `council.critics.count` sets the number of critics (default 1, up to 5). See [how to check which model ran](MODEL-ROUTING-VERIFICATION.md) for these and the companion plugins' settings.

## 8. Parallel Implementation

When work items are sharded (via `/circle:shard`), greenfield can implement independent tasks in parallel using git worktrees. This reduces wall-clock time for multi-task features.

### How It Works

1. Greenfield detects `shards/sessions/<session-id>/tasks/` with ≥2 task files
2. Parses `Dependencies` from each task shard
3. Builds a dependency graph (task-to-task deps only)
4. Groups independent tasks into parallel waves (max 3 concurrent) and shows them at the plan stop
5. Launches impl agents in isolated worktrees
6. Merges completed worktrees into the feature branch via `git merge --no-ff`
7. Pauses on merge conflicts for manual resolution

### Configuration

```yaml
parallel:
  enabled: true       # default: true (disable to force sequential impl)
  max_agents: 3       # default: 3, max concurrent worktree agents
```

### When It Activates

Parallel impl runs only when:
- `shards/sessions/<session-id>/tasks/` exists with ≥2 task files
- `parallel.enabled` is not `false` in config.yaml
- The host supports isolated worktree delegation

Otherwise, greenfield falls back to sequential implementation silently.

---

## For Developers: MCP Integration

> This section is for developers who want to connect Circle roles to external services via MCP (Model Context Protocol).

Roles can use integrations exposed by the current host but degrade gracefully when they are unavailable. To configure:

- **Linear**: Connect the Linear plugin or MCP integration in the current host
- **Notion**: Connect the Notion plugin or MCP integration in the current host
- **ponytail**: Optional integration. When the host lists it, impl writes with it and records a `## Lean Check`, qa runs an optional Lean Review, and facilitate counts `shortcut:` markers; without it everything runs as before
- **Domain-specific tools**: Install the appropriate companion plugin; shared core skills never install them automatically
