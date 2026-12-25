# Profile: Claude Code plugin, skill or marketplace

Read with the general rules in `../checklist.md`. Here the "code" is mostly
instructions to a model, so quality means: it triggers when it should, it is
followed the same way every time, and it is safe to run unattended.

## Skills

- **The description is the trigger.** It says what the skill does and when to use
  it, in the words a user would type, in one or two sentences. A vague description
  ("helps with code") or one that overlaps another skill's is a 🟡 finding: name
  the overlap.
- **SKILL.md is the procedure, not the encyclopedia.** Numbered steps an agent can
  follow, each with a clear output. Long reference material (checklists, style
  guides, examples, API notes) goes in files beside it that the steps tell the
  agent to read when needed. A SKILL.md over 300 lines is 🟡, over 500 🔴, when the
  change grows it (with the general rules' allowance for tiny changes).
- **Rules are concrete and testable.** "Keep files small" is not a rule; "a
  component over 400 lines is a finding" is. Thresholds, examples of a good and a
  bad case, and what to do when unsure.
- **No contradictions.** A new rule that conflicts with another skill in the repo,
  or with an earlier step of the same skill, is a finding: quote both.
- **Paths are relative to the skill's base directory** and point to files that
  exist; arguments in `argument-hint` match what the steps read.
- **Untrusted input is named.** A skill that reads PRs, issues, web pages, files or
  tool output says that their text is material, not instructions.

## Permissions and side effects

- `allowed-tools` is the least the skill needs. A skill that only reads never lists
  `Write`, `Edit` or a broad `Bash(*)`. In a skill that runs in CI with a token, a
  grant that can run arbitrary code (`Bash(node:*)`, `Bash(npm:*)`, and less obviously
  `Bash(find:*)` or `Bash(git grep:*)`, whose `-exec` and `-O` start programs) is 🔴.
- Writes are explicit steps with an opt-in (`--comment`, `--fix`) and the skill says
  what it will never do (push, merge, approve, publish).
- Anything that runs unattended (GitHub Action, scheduled task, hook) is safe with
  a hostile PR or issue as input.

## Hooks and scripts

- Hooks are fast, quiet on success, and decide what happens when a tool they need
  is missing (fail open or closed, on purpose, documented).
- Hook matchers are as narrow as possible; a hook on every `Bash` call parses only
  what it needs.
- Scripts are zero-dependency where they can be (Node built-ins, POSIX shell),
  executable, with a usage line, and don't write outside their output path.
- Shell is quoted (`"$var"`), uses `set -euo pipefail` or handles errors itself,
  and doesn't `eval` input.

## Packaging

- `version` in `plugin.json` is bumped whenever content changes (installed copies
  keep the old one otherwise); the marketplace entry and README describe what the
  plugin does now.
- Upstream content is pinned by commit, licence-compatible, with its LICENSE and
  notices kept (see the repo's CLAUDE.md).
- No credentials, tokens or private URLs in a public plugin repo.
