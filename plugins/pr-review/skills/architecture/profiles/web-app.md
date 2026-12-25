# Profile: web app or SaaS

React with Vite or Next.js on Vercel, often with Supabase. Read with the general
rules in `../checklist.md`.

## Shape of the app

- **Thin entry points.** `App.tsx`, `main.tsx`, `layout.tsx` and each route's
  `page.tsx` compose providers, routes and feature components. They do not hold
  feature state, effects, handlers or business logic. An `App.tsx` over 200 lines
  is a finding on any PR that grows it (🟡; 🔴 over 400, with the general rules'
  allowance for tiny changes).
- **Feature folders.** Code is grouped by feature (`src/features/export/`,
  `src/features/editor/`), each with its components, hooks, state and logic, plus
  shared `components/` (presentational), `lib/` or `domain/` (pure logic) and a
  data layer. A new feature goes in its own folder, not into the biggest existing
  file.
- **Domain logic out of components.** Calculations, parsing, transforms, geometry,
  pricing and validation are plain functions in their own modules with unit
  tests. A component calls them; it does not contain them.
- **Data access in one layer.** Supabase or `fetch` calls go through a module per
  resource (`lib/api/projects.ts`) or a query hook, not inline in components.
  Responses are validated (zod or a typed parser) where they enter the app.

## State

- State lives as close as possible to where it is used, and is lifted only as far
  as it must be. Prop drilling through more than two layers is a sign it belongs
  in a context or store.
- Related state that changes together is one `useReducer` or a store slice (with
  named actions), not a cluster of `useState` calls updated in step by handlers.
  Over 8 `useState` calls in one component is a 🟡 finding (see the general table).
- Derived values are computed (`useMemo` only when it's measurably expensive), not
  copied into state and synced with effects.
- Effects are for synchronising with something outside React (the DOM, a worker,
  a subscription, storage), each with cleanup. An effect that sets state from
  props or other state is a finding. Long effects move into a named custom hook.
- Server state (fetched data) is cached by one mechanism (TanStack Query, SWR,
  Next.js server components), not hand-rolled per component.
- Global stores and contexts are split by concern; one giant context re-renders
  everything that reads it.

## Components

- One exported component per file; small private helpers beside it are fine.
- A component either arranges data (container) or draws it (presentational);
  a file doing both at length should be split along that seam.
- Lists have stable keys; heavy children are memoised only with a measured reason.
- Repeated UI (buttons, dialogs, fields, menus) comes from the repo's shared
  components or design tokens, not restyled copies.

## Next.js

- `'use client'` sits on the smallest leaf that needs it; pages and layouts stay
  server components where they can.
- Server-only modules (`import 'server-only'`) hold secrets, service-role clients
  and direct database access; they are never imported by client code.
- Server actions and route handlers validate input and check auth themselves (see
  the security checklist); they call domain functions rather than holding logic.
- Data fetching happens on the server where it can, in parallel, not in request
  waterfalls.

## Workers, canvas and heavy work

- CPU-heavy work (image processing, tracing, parsing large files) runs in a Web
  Worker behind a typed message protocol in one module, not ad hoc `postMessage`
  calls in components.
- Canvas, WebGL or editor engines are wrapped in a module or class with a small
  API; React components hold a ref and call it, rather than drawing inline.

## SaaS concerns

- Multi-tenant data is scoped by tenant in the data layer and by RLS, never only by
  a filter in the UI.
- Schema changes are migrations in the repo, reversible or with a stated plan, with
  policies in the same migration.
- Billing, email, background jobs and webhooks each live behind one module, are
  idempotent (a webhook delivered twice does no harm) and log enough to debug.
- Feature flags and plans/entitlements are checked in one place, server-side.
- Environment config is validated at start-up; the app fails loudly when a
  variable is missing rather than running half-configured.
