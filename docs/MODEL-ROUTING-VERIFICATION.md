# Checking Which Model and Effort Ran

Most Circle skills run on your host session's model and reasoning effort. This page covers the places that can use something else, and how to check what ran.

## What you can configure

Project settings go in `~/.circle/projects/<project>/config.yaml`.

| Where | Setting | Default |
|---|---|---|
| PR review | `pr_review.agent_a` and `pr_review.agent_b`: `model`, `effort` | `sonnet`; no effort passed |
| Council advisors | `council.advisors.model`, `council.advisors.effort` | `sonnet`; no effort passed |
| Council critics | `council.critics.model`, `council.critics.effort` | `opus`; no effort passed (the chairman uses the session model) |
| `circle-factory` roles | `agents.<role>.model`, `agents.<role>.effort` | session model; no effort passed |
| `circle-ios` review | `model` and `effort` in the `ios-review` skill's frontmatter | `sonnet`, `medium` |

`inherit` as a model value in PR review or council means the session model. Factory `effort` is `low`, `medium`, `high`, `xhigh` or `max` and needs Claude Code 2.1.292 or later. What happens when effort is unset is described in the [factory README](../plugin-factory/README.md#model-and-effort-per-role).

## Where the result shows

- **PR review**: the `Reviewers:` line of the review names the model of Agent A and Agent B. `session` means `inherit`, or a configured model the host could not select.
- **Council**: the verdict does not name a model. If a configured model is not available, the run says once which agents (advisors, critics or both) use the session model.
- **Factory** (Claude Code only): `sessions.<item>.runs.<role>` in `~/.circle/projects/<project>/output/session-state.json`. `model` is the configured model (`session` when unset), not a measurement. `effort` is what the role reported while running, or `null`.
- **iOS review** (run on its own): the `Model: {model}/{effort}` line, as reported by the host; `session` when the host does not report it.

To confirm the model itself, run your host's usage command (`/cost` in Claude Code) after the run and look at the models listed. Use a session whose own model differs from the one you configured, otherwise the two cannot be told apart.

## Codex

Codex does not offer `sonnet` or `opus`. A configured model the host cannot select is ignored without error, and the agents run on the session model. `ios-review` frontmatter settings are ignored too: choose the model and reasoning effort for the session before you start.

## Privacy

Do not paste raw usage output into issues, pull requests or other public places. It can include account totals, session IDs and timestamps. Share only the model name you observed.
