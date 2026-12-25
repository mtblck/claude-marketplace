# Profile: library, package or CLI

Read with the general rules in `../checklist.md`.

## Libraries

- **A small, deliberate public API.** Everything exported from the entry point is
  public and covered by semver. New exports are intentional and documented;
  internals stay unexported. A breaking change (renamed or removed export, changed
  signature or default) needs a major version and a changelog line.
- **No side effects on import.** No network, filesystem or global state when the
  module loads; `sideEffects: false` in `package.json` when true.
- **Inputs validated at the boundary, errors typed.** Throw errors callers can tell
  apart (a class or a `code`), not bare strings.
- **Dependencies are few**, and peer dependencies are used for frameworks the
  caller already has.
- **Types ship** (`types`/`exports` conditions) and match the runtime.

## CLIs

- Parsing, then a pure core, then output: the command logic can be called and
  tested without spawning the CLI.
- Results go to stdout, messages and errors to stderr; exit codes are 0 for
  success and non-zero for failure, documented when they mean different things.
- `--help` matches the flags the code reads; a machine-readable mode (`--json`)
  when output is likely to be scripted.
- Destructive commands confirm or need `--yes`, and support `--dry-run` where it
  makes sense.
- No secrets in arguments (they land in shell history); read them from the
  environment or a file.
