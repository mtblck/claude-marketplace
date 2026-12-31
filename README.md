# claude-marketplace

Matt's [Claude Code plugin marketplace](https://code.claude.com/docs/en/plugin-marketplaces):
the skills he wants in every repo, on his machine, in Claude's cloud sessions
and in the Claude GitHub Action. The marketplace is called **`mtblck`**, so
plugins are installed as `<plugin>@mtblck`.

## Plugins

| Plugin | Skills | Source |
| --- | --- | --- |
| `proofmark` | Proofmark (formerly `pr-review`). `review`: PR review that works out the project type and runs only the areas the PR needs (correctness, tests and docs, code quality and architecture, security, privacy, accessibility, UI and UX, performance), checks public and private APIs and packages for breaking changes, publishing and testability, checks Godot games for what goes wrong on screen, in sound and in play, flags files that keep growing past a size limit, every finding verified, graded 🔴 critical, 🟡 warning or 🔵 nitpick, untested new code from CI coverage, optional inline comments plus one summary comment that updates on each push, run by a hook before a session marks its own PR ready; `eval`: replays past PRs with known problems to score the review's recall and noise; `lessons`: proposes `REVIEW.md` rules from dismissed findings and bugs that got through; `audit`: full project health check with a grade per area, covering tests, docs, dependencies and dead code too, plus hotspots and the trend since the last audit; `architecture`, `security`, `privacy`, `accessibility` (WCAG 2.2 AA), `ux` and `performance` audits; `dependabot` (formerly the `dependency-review` plugin): Dependabot PR review with the real diff, advisory reachability, supply-chain vetting and one verdict comment. Lives in [mtblck/proofmark](https://github.com/mtblck/proofmark), pinned by sha | Matt (from `mtblck/boards`) |
| `repo-setup` | `repo-setup`: the baseline every repo gets: CI with coverage report, Dependabot, changelog, ADR template, bundle-size and Lighthouse checks, Claude workflows (review, Dependabot review, docs drift check, `@claude`), security settings | Matt |
| `maintenance` | `release`: changelog and GitHub release from merged PRs; `docs-check`: README, docs, ADRs and privacy page against the code (also as a monthly drift issue); `adr`: decision records; `health-check`: weekly summary of alerts, red CI, skipped reviews, stale PRs and baseline drift across the repos; `test-gaps`: riskiest untested code, then tests for it | Matt |
| `front-door` | `readme`: writes, rewrites or reviews a README as the repo's landing page (name and tagline, live badges, nav row, demo, quick start, proof, limits, signs of maintenance), from guidelines drawn from 49 widely used open-source READMEs and a fill-in template; a zero-dependency checker flags broken links and images, commands that don't exist, missing alt text, badge clutter and unproven adjectives; after Claude commits, a hook flags changes the README doesn't reflect yet, and `sync` mode fixes those lines; `audit` mode grades an existing README A to F and checks it against the whole repo as it is now (package name, badges, runtime versions, license, paths, flags), with the fixes as a patch. `media`: makes the README's hero image and a looping GIF per feature, recorded from the running app or drawn as animated explainers. `repo-page`: reviews and fixes the About text, website, topics, social preview, releases, community files and npm, PyPI or crates.io page so they match the README. `community-files`: writes or reviews CONTRIBUTING, SECURITY, the code of conduct, issue forms and the PR template from the repo's own facts, and flags AI agent workflows anyone can start from an issue. Lives in [mtblck/front-door](https://github.com/mtblck/front-door), pinned by sha | Matt |
| `crawlspace` | `audit`: full SEO audit (crawl and index, metadata, canonicals, sitemaps, raw vs rendered HTML, structured data, Core Web Vitals, content, AI search) measured with a bundled zero-dependency checker against the live site or a local build, verified, graded and scored, fixes on request; `page`: one page against the query it should win; `schema`: JSON-LD; `social`: OG and Twitter tags, share images and how links unfurl on Slack, Facebook, X, LinkedIn and iMessage; `ai-search`: AI crawler access and readiness; `geo`: whether AI answers (ChatGPT, AI Overviews, Copilot, Perplexity) cite the site, who is cited instead and what to change, graded by evidence; `keywords`: keyword research and a one-query-per-page map without paid tools; `search-console`: striking-distance queries, low CTR and cannibalisation from Search Console data; `links`: an internal linking plan from the real link graph; the checker also diffs runs for drift, verifies migration redirects and flags heavy images and near-duplicate template pages. Formerly `seo`; lives in [mtblck/crawlspace](https://github.com/mtblck/crawlspace), pinned by sha | Matt |
| `cover-art` | `cover-art`: full-bleed, representational 16:10 cover illustrations with the project's logo in a pill, from its repo, purpose and colours, for portfolio cards, case-study heroes, Ko-fi posts and square Instagram posts. Lives in [mtblck/cover-art](https://github.com/mtblck/cover-art), pinned by sha | Matt |
| `linewash` | `linewash`: spot illustrations for empty states, error pages, onboarding and success screens in one bold line with pale two-tone washes, as SVG. Lives in [mtblck/linewash](https://github.com/mtblck/linewash), pinned by sha | Matt |
| `logowright` | `logo`: SVG logos with the typeface picked from real Google Fonts, exported with icons, brand guidelines, email signature, business card, slides, social templates and portfolio covers with an icon and alt text; `icons`: favicon, app and PWA icon sets. Lives in [mtblck/logowright](https://github.com/mtblck/logowright), pinned by sha | Matt |
| `reelwright` | `reelwright`: 20 to 40 second promo videos from a project's repo and brand, in square, vertical and landscape cuts, with a voiceover, a music bed written to length, sound effects, a GIF and a poster (Remotion and a local Kokoro voice). Lives in [mtblck/reelwright](https://github.com/mtblck/reelwright), pinned by sha | Matt |
| `showpiece` | `direct`: brief, three concepts drawn side by side, art direction in `DESIGN.md` and one `tokens.json` that generates CSS, SwiftUI, Compose and React Native themes. `site`: builds the website for desktop and mobile web. `jury`: scores any website blind from screenshots and measurements, with a ranked fix list and a jury estimate calibrated on recent Sites of the Day. `media`: site loops, social cards, and App Store and Play graphics checked against the stores' specs. `app` (preview): screens in SwiftUI, Compose or Expo. Lives in [mtblck/showpiece](https://github.com/mtblck/showpiece), pinned by sha | Matt |
| `groundwork` | `creature-to-meshy`: turns an approved drawing of a creature into a Meshy 3D model (how to draw the picture, which settings, what they cost, what to look for when it comes back). `model-check`: photographs a model from every side in color, gray, outline and at game size, and measures its outline against the drawing. `mesh-cleanup`: makes a heavy model light while keeping its face and paint. `hair-and-fur`: picks how to build hair and lays hair cards. `hit-feel`: makes hits and actions feel strong. `speed-check`: times a Godot game before and after a change, against a frame limit. `draw-cost`: lists what each part of a scene costs to draw. `play-check`: tests whether an ability, area or fight will be fun, clear and fair. Lives in [mtblck/groundwork](https://github.com/mtblck/groundwork), pinned by sha | Matt |
| `web-design-guidelines` | `web-design-guidelines`: UI and accessibility review | vendored from [vercel-labs](https://github.com/vercel-labs/web-interface-guidelines), MIT |
| `interaction-design` | `interaction-design`: microinteractions, motion, transitions, loading states, reduced motion | vendored from [wshobson/agents](https://github.com/wshobson/agents), MIT |
| `frontend-design` | `frontend-design`: distinctive frontend design direction | upstream [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official), Apache-2.0 |
| `commit-commands` | `/commit`, `/commit-push-pr`, `/clean_gone` | upstream anthropics/claude-plugins-official, Apache-2.0 |
| `ui-ux-pro-max` | searchable styles, palettes, fonts, UX rules per stack | upstream [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), MIT |
| `interface-design` | design engineering and design review, decisions kept across sessions | upstream [Dammyjay93/interface-design](https://github.com/Dammyjay93/interface-design), MIT |
| `superpowers` | brainstorm, plan, execute; TDD, systematic debugging, verification before completion, code review, worktrees | upstream [obra/superpowers](https://github.com/obra/superpowers), MIT |
| `godot-skills` | 18 Godot 4 skills covering 2D, 3D, UI, audio, shaders, GDScript, C#, editor tools and headless testing. The skill text is in Chinese | upstream [MindsMaster/godot-claude-code-skills](https://github.com/MindsMaster/godot-claude-code-skills), MIT |
| `sfx-skill` | Game sound effects built from synthesis and CC0 recordings: variants, seamless loops, loudness checks, a page to listen on, and exports for Godot and others. No AI audio model. Needs Python with numpy; the optional recordings are a 2.9 GB download | upstream [owoevan-dev/sfx-skill](https://github.com/owoevan-dev/sfx-skill), MIT |
| `music-skill` | Game music written as editable notes and played on sampled instruments: seamless loops, separate layers for music that builds, mixing and mastering. No AI audio model. Needs Python with numpy, FFmpeg and FluidSynth; use FluidSynth 2.6 or newer, as Ubuntu 24.04's 2.3.4 adds clicks to the notes. All the instrument banks are a 4 GB download, or pick a few | upstream [owoevan-dev/music-skill](https://github.com/owoevan-dev/music-skill), MIT and GPL-3.0-or-later |

**Vendored** plugins are copied into `plugins/` with their license and a README
saying what changed. **Upstream** plugins are only an entry in
`.claude-plugin/marketplace.json`, pinned to a commit `sha`; nothing is copied,
and bumping the `sha` is the update. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

`superpowers` is on by default: its SessionStart hook tells Claude to look for
a matching skill before acting, which is what makes the brainstorm, plan and
TDD workflow kick in by itself. It costs some tokens per session; that's the
intended trade.

Plugin skills are namespaced: `/proofmark:review`, `/repo-setup:repo-setup`,
`/maintenance:release`, and so on. Claude also picks them up from their
descriptions without the slash command.

## Use it on your machine

Once, for every project:

```
/plugin marketplace add mtblck/claude-marketplace
/plugin install proofmark@mtblck
/plugin install maintenance@mtblck
/plugin install superpowers@mtblck
```

The repo is public, so no credentials are needed to install or auto-update it.

## Enable it in a project repo

Commit `.claude/settings.json` in the repo (the `repo-setup` skill does this; the
template is [`plugins/repo-setup/skills/repo-setup/templates/settings.json`](plugins/repo-setup/skills/repo-setup/templates/settings.json)):

```json
{
  "extraKnownMarketplaces": {
    "mtblck": {
      "source": { "source": "github", "repo": "mtblck/claude-marketplace" },
      "autoUpdate": true
    }
  },
  "enabledPlugins": {
    "proofmark@mtblck": true,
    "maintenance@mtblck": true,
    "repo-setup@mtblck": true,
    "superpowers@mtblck": true
  }
}
```

Add `"frontend-design@mtblck": true`, `"web-design-guidelines@mtblck": true` and so on
per repo as they fit. Claude Code offers to install the marketplace and plugins
when the folder is trusted. `claude plugin marketplace add mtblck/claude-marketplace --scope project`
writes the marketplace half for you.

**Claude's cloud sessions** (claude.ai/code) read the same `.claude/settings.json`
from the cloned repo and install the marketplace from GitHub. It's public, so
the session needs no extra repository access.

## Use it in the GitHub Action

[`anthropics/claude-code-action`](https://github.com/anthropics/claude-code-action)
takes `plugin_marketplaces` (git URLs or local paths, newline-separated) and
`plugins` (`name@marketplace`, newline-separated). This marketplace is public,
so the workflows pass its git URL and need no token for it:

```yaml
      - uses: anthropics/claude-code-action@v1
        with:
          claude_code_oauth_token: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}
          plugin_marketplaces: https://github.com/mtblck/claude-marketplace.git
          plugins: proofmark@mtblck
          prompt: "/proofmark:review --comment ${{ github.repository }}/pull/${{ github.event.pull_request.number }}"
```

Full workflows to copy into a repo's `.github/workflows/`:

- [`claude-review.yml`](plugins/repo-setup/skills/repo-setup/templates/claude-review.yml):
  reviews a PR when it's opened as non-draft or marked ready (or by hand with a
  PR number). Skips fork PRs, keeps the repo's `.claude/` from the default
  branch so a PR can't change its own review settings, and skips with a notice
  until the secret exists. When the repo's CI uploads a coverage report (the
  [`ci.yml`](plugins/repo-setup/skills/repo-setup/templates/ci.yml) template with
  `coverage-report.mjs`), it waits for that run and hands the report to the review,
  which flags new code no test runs. If the repo has `perf.yml`, it does the same
  with its bundle-size and Lighthouse numbers (waiting up to 15 minutes).
- [`perf.yml`](plugins/repo-setup/skills/repo-setup/templates/perf.yml) and
  [`perf.mjs`](plugins/repo-setup/skills/repo-setup/templates/perf.mjs) (as
  `.github/scripts/perf.mjs`), web apps only: builds base and head, compares
  gzipped bundle sizes and runs Lighthouse CI on a local production server, then
  writes the job summary and the `perf` artifact. Reports, never fails a PR.
- [`ci-bash-guard.py`](plugins/repo-setup/skills/repo-setup/templates/ci-bash-guard.py)
  (as `.claude/hooks/ci-bash-guard.py`): a hook the review, Dependabot review and
  release-draft workflows load, which checks every Bash, Read, Grep, Glob, Edit and Write call
  Claude makes there (what it refuses is listed at the top of the file; its cases are
  in `tests/`). Those workflows refuse all of these tools until it is on the default
  branch, so land it with the workflows or before them.
- [`claude-dependabot.yml`](plugins/repo-setup/skills/repo-setup/templates/claude-dependabot.yml):
  reviews every Dependabot PR with `/proofmark:dependabot` on a read-only token, then a
  second job without Claude posts (then updates) one verdict comment. Never merges or installs anything. Needs the token as a
  Dependabot secret too.
- [`claude-docs-check.yml`](plugins/repo-setup/skills/repo-setup/templates/claude-docs-check.yml):
  once a month (or by hand), runs `maintenance:docs-check` on the default branch
  and keeps one open "Docs drift" issue listing what's out of date, closing it when
  the docs are clean. Report-only: it never edits docs or opens a PR.
- [`claude.yml`](plugins/repo-setup/skills/repo-setup/templates/claude.yml):
  `@claude` on demand, only from the owner, members and collaborators.
- [`changelog.yml`](plugins/repo-setup/skills/repo-setup/templates/changelog.yml):
  adds a line under Unreleased in `CHANGELOG.md` for each merged PR, from its title
  and labels. A plain script, no Claude and no secret.
- [`claude-release.yml`](plugins/repo-setup/skills/repo-setup/templates/claude-release.yml):
  every Monday (or by hand) runs `/maintenance:release --draft`: a changelog PR and a
  draft GitHub release. Never tags or publishes; skips Claude when Unreleased is empty.

### Secrets, once per repo

1. Install the [Claude GitHub App](https://github.com/apps/claude) on the repo.
2. `CLAUDE_CODE_OAUTH_TOKEN`: run `claude setup-token` locally and save it as a
   repo secret (Settings → Secrets and variables → Actions), and again under
   Dependabot in the same menu for the Dependabot review. For API billing
   instead, save `ANTHROPIC_API_KEY` and swap the input to `anthropic_api_key`.

The marketplace needs no secret: it's public (it holds no credentials, only skills,
account names and IDs), which is what lets every repo load it without a per-repo token.
Keep it that way: nothing secret goes in this repo.

## Repo layout

```
.claude-plugin/marketplace.json   the catalog: one entry per plugin
plugins/<name>/                   vendored or Matt's own plugins
  .claude-plugin/plugin.json      manifest (name, version, author, license)
  skills/<skill>/SKILL.md         the skills, with any supporting files beside them
  README.md                       what it is, and for vendored ones what changed
```

## Changing things

- Edit a skill, bump `version` in its `plugin.json` (installed copies only
  update when the version changes), open a PR. CI runs `claude plugin validate .`.
- Add a plugin: a folder under `plugins/` plus an entry in `marketplace.json`,
  or just an entry with a `github` / `git-subdir` source and a pinned `sha` for
  something that lives upstream. Check the license first; vendor only MIT,
  Apache-2.0 or BSD content and keep its LICENSE file.
- Test locally: `claude --plugin-dir plugins/<name>` loads one plugin for a
  session; `claude plugin marketplace add ./` adds the whole checkout.
