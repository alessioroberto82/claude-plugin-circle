# circle

Holacracy-based Agent Skills plugin for Claude Code and Codex with distributed roles, quality gates, and Shape Up planning.

## Overview

Circle's core is a pure Markdown plugin that provides a circle of AI roles to help build software — from initial idea through to working code. The core plugin ships 21 shared Agent Skills: 10 holacracy roles and 11 utilities, including the status dashboard.

The core is domain-agnostic: platform-specific review capabilities are packaged as companion plugins that register via a frontmatter extensibility contract. The companion plugin `circle-ios` ships alongside core in this repository and supplies iOS/Swift review via the same monorepo marketplace listing. See [`plugins/circle/resources/extensibility.md`](plugins/circle/resources/extensibility.md) for the contract.

Each role has a clear purpose, domain, and accountability following holacracy principles — authority is distributed and roles act within their domain without asking permission. Circle works for product people, designers, analysts, developers, and documentation writers. No programming knowledge is required to get started.

The plugin follows a zero-footprint principle: it never adds files to the user's project repository. All outputs are stored in `~/.circle/projects/<project>/`.

## Stack & Infrastructure

| Layer | Technology | Details |
|---|---|---|
| Format | Pure Markdown | Skills are SKILL.md files with YAML frontmatter |
| Plugin system | Claude Code and Codex | Manifests in `plugins/circle/.claude-plugin/` and `plugins/circle/.codex-plugin/` |
| Marketplace | Claude and Codex | Listings in `.claude-plugin/` and `.agents/plugins/` |
| Version control | Git | GitHub-hosted at `alessioroberto82/claude-plugin-circle` |
| CI/CD | GitHub Actions | `.github/workflows/release-circle.yml` publishes a Circle release when a `vX.Y.Z` tag is pushed. Nothing runs on pull requests |
| Checks | Run by hand | `claude plugin validate` for the plugins and marketplace, `scripts/check-project-resolver.sh` for the shared project resolver |

## Structure

```
├── .claude-plugin/        — Claude marketplace
├── .agents/plugins/       — Codex marketplace
├── plugins/circle/                — Core plugin source (namespace: circle)
│   ├── .claude-plugin/    — Claude manifest
│   ├── .codex-plugin/     — Codex manifest
│   ├── commands/          — Claude-only /circle alias
│   ├── resources/         — Shared resources
│   │   ├── extensibility.md — Platform-review extensibility contract
│   │   ├── governance-protocol.md — Tension and new-role protocol
│   │   ├── handoff-digest-template.md — Digest handoff format
│   │   ├── skill-security-criteria.md — Third-party skill security criteria
│   │   ├── soul.md        — Team principles (loaded by every role)
│   │   ├── guardrails.md  — Guardrail definitions
│   │   ├── deps-manifest.yaml — Core dependency registry (source of truth)
│   │   ├── work-summary-template.md — Assessment-aware work summary
│   │   └── templates/     — Output templates (docs/, software/, business/, personal/)
│   └── skills/            — 21 shared Agent Skills
│       ├── arch/          — Architecture Owner
│       ├── council/       — Multi-perspective analysis of a hard decision
│       ├── pr-review/     — Multi-agent PR review with platform-review dispatch
│       ├── cycle/         — Cycle planning ceremony
│       ├── docs/          — Documentation Steward
│       ├── e2e/           — E2E Author
│       ├── facilitate/    — Facilitator
│       ├── greenfield/    — Full workflow orchestrator
│       ├── impl/          — Implementer
│       ├── init/          — Project initialization
│       ├── refine/        — Refiner
│       ├── qa/            — Quality Guardian
│       ├── scope/         — Scope Clarifier
│       ├── security/      — Security Guardian
│       ├── shard/         — Context sharding
│       ├── skills-discovery/ — Third-party skill install with security gate
│       ├── status/        — Project status dashboard
│       ├── tdd/           — TDD Guardian
│       ├── triage/        — PR comment triage
│       ├── ux/            — Experience Designer
│       └── validate-prd/  — PRD Validator
├── plugin-ios/            — iOS companion for Claude and Codex (namespace: circle-ios)
│   ├── .claude-plugin/    — Claude manifest
│   ├── .codex-plugin/     — Codex manifest
│   ├── resources/         — Companion-specific resources
│   │   ├── deps-manifest.yaml — iOS/Swift dependency registry
│   │   └── project-resolver.md — Checked copy of the core project resolver
│   └── skills/
│       └── ios-review/    — iOS platform review (registers via metadata.platform_review)
├── plugin-factory/        — Parallel factory companion, Claude only (namespace: circle-factory)
│   ├── .claude-plugin/    — Claude manifest
│   └── skills/
│       └── factory/       — Runs several work items through the roles in parallel
├── plugin-token-observer/ — Token usage observer, Claude only
│   ├── .claude-plugin/    — Claude manifest
│   ├── hooks/             — Hook registration (JavaScript)
│   └── tests/             — Observer tests (TypeScript)
├── scripts/               — Repository checks
├── .github/workflows/     — Release workflow
├── docs/                  — Documentation
│   ├── CHANGELOG.md       — Release history
│   ├── CUSTOMIZATION.md   — Configuration guide
│   ├── GETTING-STARTED.md — Onboarding guide
│   ├── CODEX.md           — Codex guide
│   ├── adr/               — Architecture Decision Records
│   └── plans/             — Design documents
└── CLAUDE.md              — Project coding standards
```

## Conventions

- **Naming**: Lowercase for skill names — directories, frontmatter, output paths. `circle` as plugin namespace
- **Agent Skills standard**: Shared skills use only `name` and `description` frontmatter and host-neutral instructions
- **Single source**: Both plugin manifests use `plugins/circle/`; no provider-specific skill copy
- **Zero footprint**: All outputs written to `~/.circle/projects/<project>/`, never to the repo
- **Domain-agnostic core**: Skills never name-drop domain-specific tools in SKILL.md body; domain deps live only in `deps-manifest.yaml`
- **Version bump**: Both core manifests and the versioned Claude marketplace entry must match; the Codex marketplace must point to `./plugins/circle`
- **Workflow order**: init → scope → arch → security → impl → qa is the greenfield base. Refine is conditional; validate-prd is opt-in. UX is mandatory for a design link; facilitate, e2e and retro are optional. Greenfield runs the roles and stops at requirements, plan and result, and at every failed gate. Factory defaults to scope → arch → security, then impl → qa; queue `include: [refine, validate-prd]` forces those roles, while `skip: [refine]` forbids refine. Commit, push and PR follow the user's consent at the result stop; then pr-review.
- **Host execution**: Skills use the current host model, permissions, tools, and delegation mechanism
- **Holacracy**: Roles have purposes, not personas. Reference roles, not names. External comms use team voice

## Direction

[USER]: Where is this project heading? What are the next 2-3 major milestones?
What constraints shape architectural decisions (e.g., budget, team size, compliance)?
What would you explicitly not change about the current approach?

## Decisions

- **Pure Markdown core, no build**: The core plugin is Markdown files with YAML frontmatter, YAML configuration and JSON manifests. No compilation. CI only publishes releases. [USER]: Why was this approach chosen over a code-based plugin?
- **Holacracy model**: Roles follow holacracy principles — distributed authority, clear accountabilities, no job titles. [USER]: What drove the choice of holacracy over other team models?
- **Zero repo footprint**: All outputs go to `~/.circle/projects/` — the plugin never writes to the user's repository. [USER]: What motivated this constraint?
- **Shape Up planning**: Appetite-based sizing (cappuccino/sandwich/hutspot) and cycle-based planning instead of sprints and story points. [USER]: Why Shape Up over Scrum or Kanban?
- **Host-neutral skills**: Workflow semantics are shared; execution details belong to the current host rather than duplicated skill trees.
- **Domain-agnostic core with conditional deps**: Core skills are domain-free; domain-specific tools are declared in `deps-manifest.yaml` and auto-detected at init. [USER]: What drove the separation?

[USER]: What other key architectural decisions have been made? Consider: the choice of Claude Code plugin system, the dependency management approach, the Knowledge Pack pattern.
