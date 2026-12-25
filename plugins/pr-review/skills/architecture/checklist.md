# Code quality and architecture checklist

Shared by the `architecture` audit (a whole repo) and the `review` skill's code
quality and architecture angle (one PR), so a PR and an audit are judged by the same
rules. The general rules below apply to every project. The project-type rules are in
`profiles/`, next to this file: work out the type first, then read the profile.

A limit in the repo's `CLAUDE.md` wins over the one here. Its `REVIEW.md` can also raise or lower a limit, name a file that is allowed to be
big for a stated reason, or record a plan to split one. Those win over this file,
but only when they give the reason; "App.tsx is fine" with no reason does not. A split
plan with an open issue turns a 🔴 for growing that file into a 🟡, so work can go on
while the split happens; it never silences it.

## Project type

Decide from the base branch, not from the PR (from the head when the app is new in the
PR). A monorepo can be several types, one
per app or package: judge each path by the type of the app it lives in.

| Signal | Type | Profile |
| --- | --- | --- |
| `project.godot` | Godot game | `profiles/godot.md` |
| `.claude-plugin/plugin.json` or `marketplace.json`, `skills/*/SKILL.md`, `agents/`, `hooks/hooks.json` | Claude Code plugin or skill | `profiles/claude-plugin.md` |
| `manifest.json` with `manifest_version` | Browser extension | `profiles/browser-extension.md` |
| `src-tauri/`, Electron main process | Desktop app (its UI also uses web-app) | `profiles/desktop.md` |
| React, Vue, Svelte, Next.js, Vite, Astro app; Supabase or another backend | Web app or SaaS | `profiles/web-app.md` |
| A package with `bin`, `exports` or `main` and no app; a CLI; pyproject or Cargo library | Library or CLI | `profiles/library-cli.md` |

`REVIEW.md` can state the type in a `## Project type` section; that wins. When
nothing matches, use the general rules only and say so.

## Size and shape

Count every line, blank and comment lines included, so the numbers are reproducible.
Diffing against git's built-in empty tree gives the line count of any file at any
commit, in the first column:

`git diff --numstat 4b825dc642cb6eb9a060e54bf8d69288fbee4904 <rev> -- <paths>`

Exempt: test files (end-to-end scripts included), fixtures, generated code, lockfiles, data tables and vendored code.
Say which files you treated as exempt and why. When two rows fit a file, use the
stricter one. Git counts files only: for functions, parameters and hooks, count from
the line numbers when you read the file.

| Unit | Look closer | 🟡 when the change makes it bigger | 🔴 when the change makes it bigger |
| --- | --- | --- | --- |
| Source file of any kind, UI components and Godot scripts included | 200 lines | over 300 | over 400 |
| App entry point (`App.tsx`, `main.tsx`, `layout.tsx`, `page.tsx`) | 100 lines | over 200 | over 400 |
| Function, method or component body | 50 lines | over 80 | over 150 |
| Parameters of one function | 4 | over 5 (use an options object or a type) | |
| Nesting depth inside one function | 3 | over 4 | |
| `useState`/`useReducer` calls in one component | 5 | over 8 | |
| `useEffect` calls in one component | 3 | over 5 | |

How to apply:
- "Bigger" is net lines added to a file or function that is already past the limit, a
  change that takes it past the limit, or a new one that starts out past it. Every PR that grows a file over the 🔴 limit gets the
  finding: that is how a 3,000-line `App.tsx` happens, 40 lines at a time, each PR
  looking harmless on its own.
- A component body that is mostly flat markup, with little state or logic, is graded one
  step lower.
- The limit on parameters doesn't apply to numeric inner loops (pixels, geometry, audio)
  where an options object would cost speed.
- One file gets one size finding: put its long functions and its `useState` and
  `useEffect` counts in it as evidence, not as findings of their own.
- Growth under 10 net lines (a small bug fix) is 🟡 rather than 🔴, and its fix can be a
  follow-up issue that names the split, not a rewrite inside the bug fix.
- Size is a signal, not the goal. Cutting a file into numbered parts that all share
  the same state is worse: each new file needs its own job and a small interface.
- The finding's fix is a concrete split, not "consider refactoring": name the
  pieces (which state, handlers and JSX move to which new file or hook) and say
  that this PR's new code should go in the new place, even if the rest moves later.
- A PR that shrinks an over-limit file, or moves new code out of it, gets credit in
  the summary.
- A file over the 🔴 limit that the PR touches but does not grow is not a finding;
  it goes in the summary's **Structure** line, so the debt stays visible.

## Responsibilities and boundaries

- One reason to change per module. A file that mixes rendering, state machines,
  data fetching, persistence, parsing and export is several modules. Name the
  seams.
- Dependencies point one way: UI → application logic → domain logic → data access
  and platform. Domain logic does not import UI, framework or platform code; a
  module low in the stack never imports one above it. Flag new imports that
  reverse the direction and new import cycles (a cycle of type-only imports is 🔵).
- Shared code lives in one place. A second copy of a helper, constant, type or
  validation rule is a finding: name the existing one. Three similar blocks in one
  change is a missing function.
- Side effects at the edges. Pure functions for logic that can be pure (geometry,
  pricing, formatting, parsing) so it can be tested without a browser, a scene tree
  or a network.
- Configuration and secrets come from one validated config module, not
  `process.env` / `import.meta.env` / `OS.get_environment` reads scattered through
  the code.
- Errors are handled at a boundary that can do something about them: no empty
  `catch`, no `catch` that logs and continues as if it worked, no swallowed promise.
  Errors that reach a user say what happened and what to do.

## Readability

- Names say what a thing is or does in the domain's words; booleans read as
  questions (`isOpen`, `hasCutLine`); no `data2`, `temp`, `handle2`, `doStuff`.
- Magic numbers that encode a decision (a threshold, a size, a timeout) are named
  constants with a comment on why that value.
- Comments explain why, not what. Commented-out code, stale TODOs with no owner or
  issue, and comments the change makes false are findings.
- Types: no new `any`, `as unknown as`, `@ts-ignore` or `// eslint-disable` without
  a comment saying why. GDScript: typed variables and function signatures.
- Dead code the change leaves behind (unused exports, unreachable branches, flags
  that are always on) is removed in the same change.

## Change hygiene

- The change does what its title says and no more. Unrelated refactors, renames and
  formatting in the same PR hide the real change: suggest splitting them out.
- A new dependency earns its place: it is maintained, its size and licence fit, and
  the repo doesn't already have one that does the job.
- A new pattern (a state library, a folder convention, a second way to fetch data)
  replaces the old one or has a reason to live beside it, ideally in an ADR. Two
  ways to do the same thing is a finding.
- Folder names in the profiles are defaults. When the repo already has a working
  convention, or CLAUDE.md or an ADR sets one, new files follow that. What the profile
  asks for is the separation, not the folder name.
- Feature flags and temporary code have a way out (an issue, a date, a condition).

## How to grade

- 🔴 growth of a file or function past the 🔴 limit by 10 or more lines; a new import cycle or a
  dependency pointing the wrong way between layers; a broken project-type rule the
  profile marks 🔴.
- 🟡 growth past a 🟡 limit; a broken project-type rule with no severity of its own; duplicated logic; logic in the wrong layer; a second
  way to do something the repo already does; a swallowed error.
- 🔵 naming, comments, small simplifications with a concrete benefit.

In an audit there is no change to measure: grade each file and function by its current
size against the same limits. The rules about growth, small changes and untouched files
are for PRs only. Group the over-limit files into a few findings, hotspots first, rather
than one each. Also check that a linter runs in CI (with the hooks rules for React) and
suggest a line limit in it: a machine catches growth that a reviewer lets through.

Never flag formatting, import order or anything the linter or type checker
catches.
