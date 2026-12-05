# front-door

Makes a repo's README into a landing page a stranger trusts. Matt's own; nothing
vendored.

```
/plugin install front-door@mtblck
```

- `/front-door:readme`: writes, rewrites (default) or reviews a README
  (`review` reports only). Gathers facts from the repo, fills the template in
  the order visitors read (name and tagline, badges, nav row, demo, what and
  why, quick start, proof, limits, docs, contributing, security, license),
  runs the checker, renders the result, and opens a draft PR. Repo settings
  (About, topics, social preview) are proposed, never changed without a go.

Inside `skills/readme/`:

| File | What |
| --- | --- |
| `references/guidelines.md` | The rules, in the order a visitor reads, and a checklist |
| `references/research.md` | The sample: 49 READMEs (ripgrep, uv, Vite, esbuild, Bun, tldraw, Excalidraw, Immich…), counts and examples |
| `templates/README.md` | Fill-in template with `{{PLACEHOLDERS}}` and notes per shape (library, CLI, app, monorepo) |
| `scripts/check-readme.mjs` | Zero-dependency checker: placeholders, broken relative links, images and anchors, alt text, badge count and kind, first code block position, oversize media, dark-mode logo, 500 KiB limit, unproven adjectives, community files. `--json` for machines; exit 1 on errors |

```bash
node skills/readme/scripts/check-readme.mjs path/to/README.md
```
