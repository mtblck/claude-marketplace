# Summary comment

The shape of the summary comment from step 7 of the `review` skill.

```markdown
## Claude review

<✅ No blocking issues | ⚠️ Worth fixing before merge | ❌ Blocking issues>: <one sentence>

🔴 <n> · 🟡 <n> · 🔵 <n>

<For a re-review: which earlier blocking findings are fixed and which still stand.>

**Checked:** <the areas that ran>, as <project type>, against <which CLAUDE.md /
REVIEW.md files>. **Skipped:** <each area that didn't run, with the reason in a few words>.
<**Not read:** any changed file or range no reviewer read, and why. Leave out when none.>
<**Structure:** each touched file over a size limit, base → head lines, e.g.
"`App.tsx` 3,291 → 3,335 (limit 400)", and any file the PR brought down. Leave out when none.>
<**Coverage** (with a report): changed lines <pct>% (<hit>/<found>), whole repo <pct>%.
Or why the report was skipped. Leave the line out when there was no report.>
<**Performance:** when measured, one line of base → head numbers: initial JS gzipped
(and %), and Lighthouse score and LCP per page; plus deltas measured with no cause
found, and improvements. When not measured, say why (no perf.yml, run not finished,
build failed).>
<**Not posted:** extra nits, one line each, if any.>
<**Issue:** for a PR that fixes or closes an issue, each thing it asks for as done,
partial or missing, in one line, e.g. "#12: export button ✓, Safari fix ✓, docs ✗".
Leave out when no issue is linked that way.>
<**Dismissed:** findings from an earlier review that a maintainer dismissed, one line
each with who and why. Security findings and data-loss 🔴s whose dismissal didn't hold
up are marked still open and still counted above.
Leave out when none.>

<details><summary>Seen in touched files, not caused by this PR (<n>)</summary>

<Up to five verified pre-existing bugs, each with `file:line`, the bug and its scenario.
Not part of the verdict. In a public run, those with security or privacy impact are only
counted, with no file named ("1 more with security impact: run /pr-review:security
privately"). Leave the whole block out when none.>

</details>

<details><summary>Considered and dropped</summary>

<Candidates that failed verification, one line each with why. In a public run, never one
that was dropped as an existing security or privacy bug: those are only counted above.>

</details>

<!-- claude-review head=<head.sha> -->
```
