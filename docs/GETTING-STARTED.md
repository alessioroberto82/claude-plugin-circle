# Getting Started with Circle

Circle is a circle of AI roles that help you build software — from initial idea through to working code. Each role has a clear purpose and accountability, following holacracy principles.

You talk to them using simple instructions in Claude Code or Codex. No programming knowledge required.

## Who is this for?

Circle is designed for everyone involved in building a product:

- **Product people** — define what to build, prioritize features, create roadmaps
- **Analysts** — gather requirements, define work items, clarify scope
- **Designers** — create UI/UX designs, map user journeys, build wireframes
- **Coordinators** — plan work cycles, coordinate the team, track progress
- **Developers** — implement features, review code, run tests
- **Documentation writers** — generate docs from templates, keep things consistent

You don't need to be technical to use Circle. If you can type a sentence and press Enter, you can work with the circle.

## Meet the circle

| Role | What it does |
|------|-------------|
| **Scope Clarifier** | Helps you define what you're building and why |
| **Refiner** | Refines requirements into a product plan, prioritizes features |
| **Experience Designer** | Designs the user experience and interface |
| **Architecture Owner** | Plans how the software will be structured |
| **Implementer** | Writes and reviews the actual code |
| **Quality Guardian** | Makes sure everything works correctly |
| **E2E Author** | Turns acceptance scenarios into automated end-to-end tests |
| **Facilitator** | Plans work cycles using Shape Up methodology |
| **Security Guardian** | Audits security, models threats, checks compliance |
| **Documentation Steward** | Creates project documentation |

## Your first conversation

The easiest way to start is by talking to the **Scope Clarifier**. It will ask you questions about what you want to build and help you think through the details.

1. Open Claude Code or Codex
2. In Claude Code, type this and press Enter; in Codex, ask to use the Circle Scope skill:

```
/circle:scope
```

3. The Scope Clarifier will ask you about your project. Just answer in plain language — describe what you want to build, who it's for, and what problem it solves.

4. When done, it will save a requirements document and suggest which role to invoke next.

That's it. Each role works the same way: type the command, have a conversation, get results.

## Quick paths by role

### If you define the product

Start with the Scope Clarifier to gather requirements. Scope decides whether refine is needed; invoke the Refiner to create a product requirements document (PRD) and prioritize features only when needed or explicitly selected:

```
/circle:scope
```
then, when refine is needed or explicitly selected,
```
/circle:refine
```

### If you're a Designer

After requirements are gathered, invoke the Experience Designer:

```
/circle:ux
```

### If you coordinate the team

Use the Facilitator to plan a cycle, or use the cycle planning ceremony:

```
/circle:facilitate
```
or
```
/circle:cycle
```

### If you're a Developer

After the architecture is designed, invoke the Implementer to start building:

```
/circle:impl
```

### If you want the full workflow

The greenfield command runs the entire process from start to finish and stops for your decisions:

```
/circle:greenfield
```

It runs the roles itself and stops at three points:

1. **Requirements**: what will be built, open decisions, optional phases and the design link, if there is one.
2. **Plan**: architecture, security verdict and tasks, before any code is written.
3. **Result**: the QA verdict with its evidence, and the exact commits, pull request and ticket comment. Nothing is published until you say which of these to do.

It also stops when a gate fails or a role has a question it cannot go on without. To confirm every phase instead, set `greenfield.checkpoints: every-phase` in `config.yaml`. You can `pause` and `resume` at any time.

The base workflow is init → Scope Clarifier (requirements) → Architecture Owner (architecture) → Security Guardian (security audit) → Implementer (simplicity assessment + implementation with TDD) → Quality Guardian (testing + TDD compliance + coherence & scope drift check). Scope decides whether Refiner (product plan) is needed; PRD Validator (quality check) is opt-in. Experience Designer (design) runs before architecture and is mandatory when the item has a design link. Otherwise UX, Facilitator (cycle planning), E2E Author (end-to-end tests), and the retrospective are optional.

## Available commands

The table uses Claude Code's `/circle:` syntax. In Codex, mention the matching Circle skill or ask in natural language.

| Command | What it does |
|---------|-------------|
| `/circle:scope` | Gather requirements and clarify scope |
| `/circle:refine` | Create a product plan and prioritize features |
| `/circle:ux` | Design user experience and interface |
| `/circle:arch` | Plan software architecture |
| `/circle:impl` | Implement code |
| `/circle:qa` | Test and validate quality |
| `/circle:e2e` | Write end-to-end tests for the acceptance scenarios |
| `/circle:facilitate` | Plan cycles and coordinate |
| `/circle:security` | Audit security and model threats |
| `/circle:docs` | Generate documentation |
| `/circle:greenfield` | Run the full workflow start to finish |
| `/circle:cycle` | Run a cycle planning session (Shape Up) |
| `/circle:pr-review` | Review a pull request |
| `/circle:triage` | Handle review feedback on a pull request |
| `/circle:validate-prd` | Validate PRD quality before architecture design |
| `/circle:tdd` | Enforce test-driven development (red-green-refactor cycle) |
| `/circle:shard` | Split large documents into smaller pieces (saves time and cost) |
| `/circle:skills-discovery` | Discover and install third-party skills with security validation |
| `/circle:council` | Pressure-test a hard decision with multi-perspective analysis |
| `/circle:init` | Set up Circle for your current project (run once) |
| `/circle` or `circle:status` | See project status and what's been done (pass `detailed` for version and integration info) |

## Where does everything go?

Circle keeps all its work in a folder on your computer, completely separate from your project files. Your codebase changes only when you ask for code work, such as implementation, end-to-end tests or fixes for review comments.

All outputs are saved to: `~/.circle/projects/<your-project>/output/`

Each role saves their work in their own subfolder (e.g., `scope/`, `arch/`, `impl/`). A `/circle:greenfield` session has its own copy of these subfolders in `sessions/<session-id>/`, which stays after the session is completed.

## Tips

- **You can invoke any role at any time.** There's no strict order — use whoever makes sense for what you need right now.
- **Roles read each other's saved outputs.** If the Scope Clarifier creates requirements, the Refiner can read them when you invoke it to create a product plan.
- **Make Circle know your project.** Create a Knowledge Pack — a set of Markdown files in `docs/circle/` that describe your project's domain, architecture, build system, and integrations. The roles you map in its `config.yaml` load the relevant files. See the [Customization Guide](CUSTOMIZATION.md) for details.
- **You can customize how roles behave** per project. See the [Customization Guide](CUSTOMIZATION.md) for details.
- **All dependencies are optional.** Circle works out of the box. Extra integrations (like Linear for issue tracking) add functionality but aren't required.

## Next steps

- Run `/circle:init` to set up Circle for your project
- Start with `/circle:scope` to define what you're building
- Check status anytime with `/circle`
- Read the [Customization Guide](CUSTOMIZATION.md) when you want to tailor the workflow
