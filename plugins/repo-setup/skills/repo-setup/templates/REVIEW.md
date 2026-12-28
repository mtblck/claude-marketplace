# Review focus

Read by Proofmark's `review` skill (from the base branch) on top of CLAUDE.md.

## Project type

- <Optional, when it isn't obvious from the files: web app, API or backend
  service, Godot game, Claude plugin, browser extension, desktop app, library, package or
  CLI; one line per app in a monorepo.>
- <Optional, for an API or package: who uses it, since that decides how strict the review is
  about breaking changes: public, private but deployed apart (a mobile app, another repo),
  or private and shipped together.>

## Size and structure

- <Optional limits that replace the defaults in Proofmark's architecture checklist, with
  the reason, e.g. "`src/schema.ts` may be long: it's one flat table definition".>
- <Files being split, with the open issue: "`src/App.tsx`: split tracked in #12". Growth
  there is 🟡 instead of 🔴 until the issue closes.>

## What matters most here

- <e.g. Anything that changes what anonymous visitors can see.>

## Performance

- <Optional budgets that replace the defaults in Proofmark's performance checklist,
  e.g. "initial JS stays under 150 KB gzipped", or routes allowed to be heavy:
  "/editor loads Monaco on purpose". Pages to measure are `PAGES` in perf.yml.>

## Always check

- <Rules to check on every PR, usually from `/proofmark:lessons` after a bug got
  through, e.g. "New Supabase tables have RLS enabled in the same migration".>

## Don't flag

- <e.g. Copy and wording in the landing page; Matt edits that by hand. Keep each line
  narrow: a path, a file type or a kind of change.>

<!-- A line holding only @<file> includes that file from beside this one (up to eight).
A REVIEW.md in a subdirectory adds rules for the files under it, e.g. a stricter
packages/core/REVIEW.md in a monorepo. Every copy is read from the base branch. -->
