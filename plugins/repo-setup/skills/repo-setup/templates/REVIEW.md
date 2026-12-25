# Review focus

Read by the `pr-review` skill (from the base branch) on top of CLAUDE.md.

## Project type

- <Optional, when it isn't obvious from the files: web app, Godot game, Claude plugin,
  browser extension, desktop app, library or CLI; one line per app in a monorepo.>

## Size and structure

- <Optional limits that replace the defaults in pr-review's architecture checklist, with
  the reason, e.g. "`src/schema.ts` may be long: it's one flat table definition".>
- <Files being split, with the open issue: "`src/App.tsx`: split tracked in #12". Growth
  there is 🟡 instead of 🔴 until the issue closes.>

## What matters most here

- <e.g. Anything that changes what anonymous visitors can see.>

## Performance

- <Optional budgets that replace the defaults in pr-review's performance checklist,
  e.g. "initial JS stays under 150 KB gzipped", or routes allowed to be heavy:
  "/editor loads Monaco on purpose". Pages to measure are `PAGES` in perf.yml.>

## Don't flag

- <e.g. Copy and wording in the landing page; Matt edits that by hand.>
