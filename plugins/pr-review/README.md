# pr-review

Matt's review skills, first piloted in `mtblck/boards`.

## `review`: pull requests

The review works out the project type and what the PR does, then runs only the areas
that apply, in parallel:

| Area | Runs |
| --- | --- |
| Correctness | always |
| Tests, docs and repo rules | always |
| Code quality and architecture | when source code changes (skills, hooks and scripts count) |
| Security | on everything except docs, tests, copy and pure styling |
| Privacy | when personal data, user content, third parties, analytics or LLM calls are involved |
| Accessibility | when UI markup, components or styles change |
| UI and UX | when what a person sees or does changes |
| Performance | when browser code, dependencies, assets or build config change |

A separate agent verifies every finding, and the rest is graded 🔴 blocking, 🟡 should
fix or 🔵 nit. The summary names the areas skipped and why, and any file nobody read.
With `--comment` it posts inline comments plus one summary comment carrying a
`<!-- claude-review head=<sha> -->` marker, so a re-run reviews only what changed since.
The performance area reads the bundle-size and Lighthouse numbers from the repo's
`perf.yml` run (the `repo-setup` template) when there is one.

### Size and structure

A review that only looks at the diff misses a file that grows a little in every PR. So
this one also measures each changed file before and after. Growing a file that is over
a limit is that PR's finding even though the file was already big, and the fix names
what to split out. The main limits (all in
[`checklist.md`](skills/architecture/checklist.md)):

| | 🟡 over | 🔴 over |
| --- | --- | --- |
| Any source file | 300 lines | 400 |
| App entry point (`App.tsx`, `page.tsx`) | 200 | 400 |
| Function or component body | 80 | 150 |

Growth under 10 lines is 🟡 at most. Tests, generated code and data are exempt.

Architecture rules depend on the project type:
[web app or SaaS](skills/architecture/profiles/web-app.md),
[Godot game](skills/architecture/profiles/godot.md),
[Claude plugin](skills/architecture/profiles/claude-plugin.md),
[browser extension](skills/architecture/profiles/browser-extension.md),
[desktop app](skills/architecture/profiles/desktop.md),
[library or CLI](skills/architecture/profiles/library-cli.md).

### Running it

When CI uploads a coverage report (the `ci.yml` template in `repo-setup`), the
review workflow passes it with `--coverage <dir>` and the tests area reports new
functions and branches that no test runs, each still verified against the tests.

- Locally: `/pr-review:review 42` (prints only) or `/pr-review:review --comment owner/repo/pull/42`.
- In CI: the `claude-review.yml` template in the `repo-setup` plugin.
- Before a session readies its own PR: automatic, see below.

### The ready-for-review hook

`hooks/ready-gate.sh` makes the review part of readying a PR in any Claude session
that has the plugin enabled, rather than leaving it to the review Action. It denies:

- marking a PR ready (`mcp__github__update_pull_request` with `draft: false`,
  `gh pr ready`, or `gh api` to `pulls/<n>/…/ready_for_review` or with `draft=false`)
  until `/pr-review:review <n>` has run on that PR in the session, and
- opening a PR that isn't a draft (`mcp__github__create_pull_request`, `gh pr create`
  or `gh api …/pulls` without draft), so every PR goes through that step.

The denial tells Claude to run the review (print only), fix every 🔴 and 🟡 finding,
push, and mark the PR ready again. A review counts when it starts, through the
`Skill` tool or a typed `/pr-review:review <n>`; the PR numbers are kept per
session under `$TMPDIR/pr-review-gate/`, so a new session reviews again. When the
user says to skip the review for a PR, the denial names the one-line command that
records it. The hook does nothing in GitHub Actions (`GITHUB_ACTIONS` is set) and
lets everything through when `jq` is missing.

Per-repo tuning lives in the reviewed repo, not here: `CLAUDE.md` rules and an
optional `REVIEW.md` (project type, size limits and split plans, what matters most, what
to stop flagging), both read from the PR's base branch.

## Audits

The deeper, on-demand passes over a whole repo, a feature or a branch. They find what is
already there, which no PR review reports:

- `/pr-review:audit`: the full project health check. Picks the areas that apply, adds
  tests, docs, dependencies and dead code, runs them all and merges them into one report
  with a grade per area and a fix-first list. It also ranks hotspots (big files that change
  often) and shows what moved since the last audit, or over the last 90 days when there
  isn't one. Start here on a repo that has only had PR reviews. Tests and docs use the
  `maintenance` plugin's `test-gaps` and `docs-check` when it is on. In a public repo,
  security findings stay in the conversation and are never saved.
- `/pr-review:architecture`: code quality and architecture. Measures file sizes, growth
  and churn, maps dependencies, applies the project-type rules, and gives each oversized
  file a split plan as a series of small PRs.
- `/pr-review:security`: maps the attack surface and trust boundaries, then checks
  access control, Supabase/Firebase rules, secrets, injection, headers and CSP,
  abuse limits, CI workflows and dependencies; verified, graded Critical to Low.
- `/pr-review:privacy`: maps what data is collected, where it goes and how long it stays,
  then checks it against the privacy page and store listings.
- `/pr-review:accessibility`: WCAG 2.2 AA. A code pass, then a real-browser pass
  (axe, keyboard walkthrough, 320 px and 200% zoom, reduced motion) when the app runs.
- `/pr-review:ux`: walks each flow as a user: states, feedback, errors, undo,
  consistency, copy and responsive layout, in the code and in a browser.
- `/pr-review:performance`: builds the app, measures gzipped bundles and runs
  Lighthouse locally, then finds the causes in the code (heavy dependencies,
  splitting, images, fonts and scripts, waterfalls, client/server boundaries).

Each area has a `checklist.md`, which the `review` skill reads too, so a PR and an
audit are judged by the same list.
Dependabot PRs are reviewed by the `dependency-review` plugin instead.
