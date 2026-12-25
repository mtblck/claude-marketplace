#!/usr/bin/env node
// Sizes, growth and hotspots of a git repo, for the audit and architecture skills.
// Usage: node measure.mjs [repo] [--days 90] [--path <dir>] [--exempt <dir or file>]... [--json]
// Read-only: runs `git` and prints. Needs the history of the period (not a shallow clone).
import { execFileSync } from 'node:child_process';

const LIMITS = { look: 200, fix: 300, block: 400, entry: 200 };
const ENTRY = /(^|\/)(App|main|layout|page)\.(tsx|jsx)$/;
const SOURCE = /\.(tsx?|jsx?|mjs|cjs|mts|cts|vue|svelte|astro|gd|cs|rs|py|go|rb|swift|kt|java|css|scss|sh|sql)$/i;
const EXEMPT = [
  /(^|\/)(node_modules|vendor|vendored|dist|build|target|addons|fixtures?|__fixtures__|__snapshots__|generated|migrations)\//i,
  /(^|\/)(tests?|__tests__|e2e|spec)\//i,
  /[._-](test|spec|e2e|stories)\.[a-z]+$/i,
  /\.(min|generated|gen)\.[a-z]+$|\.d\.ts$/i,
];

const args = process.argv.slice(2);
const opt = { days: 90, path: '', exempt: [], json: false };
let repo = '.';
while (args.length) {
  const a = args.shift();
  if (a === '--days') opt.days = Number(args.shift());
  else if (a === '--path') opt.path = folder(a, args.shift());
  else if (a === '--exempt') opt.exempt.push(folder(a, args.shift()));
  else if (a === '--json') opt.json = true;
  else if (a.startsWith('-')) fail(`unknown option ${a}`);
  else repo = a;
}
if (!(opt.days > 0)) fail('--days needs a number above 0');

function folder(option, value) {
  if (!value) fail(`${option} needs a path`);
  const path = value.replace(/^\.\//, '').replace(/\/+$/, '');
  return path === '.' ? '' : path;
}
function fail(message) {
  console.error(`measure.mjs: ${message}`);
  process.exit(1);
}
function git(...cmd) {
  return execFileSync('git', ['-C', repo, '-c', 'core.quotepath=off', ...cmd], {
    encoding: 'utf8',
    maxBuffer: 1 << 29,
    stdio: ['ignore', 'pipe', 'pipe'],
  });
}
const under = (path, dir) => !dir || path === dir || path.startsWith(`${dir}/`);
const counted = (path) =>
  SOURCE.test(path) &&
  under(path, opt.path) &&
  !EXEMPT.some((r) => r.test(path)) &&
  !opt.exempt.some((dir) => dir && under(path, dir));

/** Lines per counted file at a revision, under the name `rename` gives it. */
function sizes(rev, rename = (path) => path) {
  const out = new Map();
  // --no-renames and -z: one record per file, paths unescaped.
  for (const record of git('diff', '--numstat', '--no-renames', '-z', emptyTree, rev).split('\0')) {
    const [lines, , ...name] = record.split('\t');
    const path = rename(name.join('\t'));
    if (path && lines !== '-' && counted(path)) out.set(path, Number(lines));
  }
  return out;
}

/** Changes per file on the main line since a date, following renames to today's path. */
function churn(since) {
  const changes = new Map();
  const nameNow = new Map();
  const now = (path) => nameNow.get(path) ?? path;
  const fields = git('log', '--first-parent', '-m', `--since=${since}`, '--name-status', '-M', '-z', '--format=%x01').split('\0');
  // Newest first, so a rename seen here maps every older mention to the new name.
  for (let i = 0; i < fields.length; i++) {
    const status = fields[i].replace(/[\x01\n]/g, '');
    if (!/^[A-Z]\d*$/.test(status)) continue;
    let path = fields[++i];
    if (status[0] === 'R' || status[0] === 'C') {
      const to = now(fields[++i]);
      if (status[0] === 'R') nameNow.set(path, to);
      path = to;
    }
    changes.set(now(path), (changes.get(now(path)) ?? 0) + 1);
  }
  return { changes, nameNow };
}

let head;
let emptyTree;
try {
  emptyTree = git('hash-object', '-t', 'tree', '--stdin').trim();
  head = git('rev-parse', 'HEAD').trim();
} catch {
  fail(`${repo} is not a git repository with a commit`);
}
const shallow = git('rev-parse', '--is-shallow-repository').trim() === 'true';
const since = new Date(Date.now() - opt.days * 864e5).toISOString();
const then = git('rev-list', '-1', '--first-parent', `--before=${since}`, 'HEAD').trim();
// A repo younger than the period: compare with the middle of its life instead of an empty start.
function halfway() {
  const commits = git('log', '--first-parent', '--format=%H %ct', 'HEAD').trim().split('\n').map((l) => l.split(' '));
  const middle = (Number(commits[0][1]) + Number(commits.at(-1)[1])) / 2;
  return (commits.find(([, time]) => Number(time) <= middle) ?? commits.at(-1))[0];
}
const start = then || halfway();

const { changes, nameNow } = churn(since);
const before = sizes(start, (path) => nameNow.get(path) ?? path);
const current = sizes('HEAD');

const files = [...current].map(([path, lines]) => ({
  path,
  lines,
  before: before.get(path) ?? 0,
  changes: changes.get(path) ?? 0,
  hot: lines * (changes.get(path) ?? 0),
}));
const over = (map, limit) => [...map.values()].filter((n) => n > limit).length;
const total = (map) => [...map.values()].reduce((a, b) => a + b, 0);
const summary = (map) => ({
  files: map.size,
  lines: total(map),
  over300: over(map, LIMITS.fix),
  over400: over(map, LIMITS.block),
  largest: Math.max(0, ...map.values()),
});
const report = {
  commit: head,
  days: opt.days,
  comparedWith: { commit: start, date: git('log', '-1', '--format=%cs', start).trim(), halfway: !then },
  shallow,
  now: summary(current),
  then: summary(before),
  overLimit: files.filter((f) => f.lines > (ENTRY.test(f.path) ? LIMITS.entry : LIMITS.fix)).sort((a, b) => b.lines - a.lines),
  hotspots: files.filter((f) => f.lines > LIMITS.look && f.changes > 1).sort((a, b) => b.hot - a.hot).slice(0, 15),
  growing: files.filter((f) => f.before && f.lines - f.before >= 100).sort((a, b) => b.lines - b.before - (a.lines - a.before)).slice(0, 10),
};

if (opt.json) {
  console.log(JSON.stringify(report, null, 2));
} else {
  const n = (x) => x.toLocaleString('en-US');
  const table = (rows) => [
    '| File | Lines | Then | Changes |', '| --- | ---: | ---: | ---: |',
    ...rows.map((f) => `| ${f.path} | ${n(f.lines)} | ${f.before ? n(f.before) : 'new'} | ${f.changes} |`),
  ].join('\n');
  const { now, then: was, comparedWith: c } = report;
  const row = (label, key) => `| ${label} | ${n(was[key])} | ${n(now[key])} |`;
  console.log(`Commit ${head.slice(0, 7)}, compared with ${c.commit.slice(0, 7)} (${c.date}${c.halfway ? `, halfway through the history: the repo is younger than ${opt.days} days` : ''}).
Changes are commits or merges on the main line in the last ${opt.days} days.${shallow ? '\nShallow clone: growth and changes are incomplete.' : ''}

| | Then | Now |
| --- | ---: | ---: |
${row('Source files', 'files')}
${row('Lines', 'lines')}
${row(`Files over ${LIMITS.fix} lines`, 'over300')}
${row(`Files over ${LIMITS.block} lines`, 'over400')}
${row('Largest file', 'largest')}

## Hotspots (lines × changes)

${table(report.hotspots)}

## Growing by 100 lines or more

${table(report.growing)}

## Over ${LIMITS.fix} lines (${LIMITS.entry} for an app's entry file)

${table(report.overLimit)}`);
}
