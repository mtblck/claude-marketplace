# UI and UX checklist

Shared by the `ux` audit and the `review` skill's UI and UX angle. Accessibility has
its own checklist (`../accessibility/checklist.md`); this one is about whether the
interface is clear, consistent and kind to the person using it. Judge it as a user
doing the task, not as a reader of the code. If the `web-design-guidelines` or
`interaction-design` plugins are enabled, their rules apply too.

## Every state is designed

- Each screen, panel or component the change adds handles: empty (first use, no
  results), loading (skeleton or progress for anything over ~300 ms; progress with
  a sense of how long for anything over a few seconds), error, partial (some
  items failed), success, and offline where the app works offline.
- Loading states don't shift the layout when content arrives.
- Long work can be cancelled, and says what it is doing.

## Feedback and errors

- Every action gets visible feedback within ~100 ms (pressed state, spinner, toast,
  the change itself).
- Error messages say what happened and what to do next, in plain words, next to
  where the problem is. No raw error codes, stack traces or "Something went
  wrong" alone.
- Failed actions keep what the user entered; forms never clear on error.
- Validation happens at a sensible time (on blur or submit, not on every keystroke
  before the user is done).

- Try the failures on purpose (in a PR review, trace them in the code): a bad file while other work is open, a lazy chunk or model
  that doesn't load, the clipboard or storage refused, an export during a running job.
  Then carry on and reload: the app must recover, and the message must be on screen.

## Safety

- Destructive or hard-to-undo actions (delete, replace, start over, overwrite,
  send, pay) either have undo or a confirmation that names what will be lost. Undo
  is better than a confirm dialog for frequent actions.
- Everything that replaces the current work (open, paste, drop, new, a sample) protects
  every kind of change, not only the most obvious one. Try each kind.
- Unsaved work is protected: a warning before leaving, or autosave.
- Primary and destructive buttons look different; the default (Enter) is the safe
  choice.

## Consistency

- New UI uses the repo's existing components, tokens, spacing scale, icon set and
  wording. A new button style, colour, font size or spacing value outside the
  tokens is a 🟡 finding: name the token to use.
- The same action has the same name, icon and place everywhere ("Export" vs
  "Download" vs "Save as" for one thing is a finding).
- Patterns match platform conventions (Escape closes, Enter submits, Cmd/Ctrl+Z
  undoes, links look like links).

## Clarity and hierarchy

- Each screen has one obvious primary action; secondary actions are visibly
  secondary.
- Labels and copy are short, specific and in the user's words, not the code's
  ("Trace", not "runVTracer"). Buttons say what they do ("Export SVG", not "OK").
- Controls are near what they affect; related settings are grouped.
- Advanced options are available without crowding the default path (progressive
  disclosure), and sensible defaults mean most users never open them.

## Responsive and input

- Works at 320 px wide and on a large desktop; nothing overflows or is cut off;
  no horizontal scroll except where it is the content (a canvas, a table).
- Touch: targets of 44×44 px where there's room (🔵; under 24 px is an accessibility finding), no hover-only actions, gestures have a button
  alternative.
- Keyboard shortcuts are discoverable (tooltip or help) and don't override
  browser or OS shortcuts users rely on.
- Dark and light themes both get the new UI right.

## Flow

- The change fits the user's path: they can tell where they are, go back, and the
  URL (or saved state) brings them back to the same place where that matters.
- First-run: a new user can do the main task without reading docs; onboarding can
  be skipped and doesn't block.
- Perceived speed: optimistic updates where safe, work started early, nothing
  blocking the main thread long enough to drop input.

## Games (Godot)

- Feedback for every player action (sound, animation, screen response).
- The player can always pause, change settings and quit; menus work with
  keyboard, mouse and controller.
- Difficulty ramps; failure is clear and retry is quick.
- UI and text are readable at the smallest supported resolution.

## How to grade

- 🔴 a user can lose work or data without warning; a task can't be completed (a
  dead end, an error with no way forward); a destructive action with neither undo
  nor confirmation.
- 🟡 a failure that is silent but loses nothing; a missing loading, empty or error state; an unhelpful error message; a
  pattern or token inconsistent with the rest of the app; broken layout at a
  supported size; hover-only actions.
- 🔵 copy, hierarchy and polish with a concrete benefit.

Taste with no concrete cost to the user is not a finding.
