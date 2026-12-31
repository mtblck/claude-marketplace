#!/usr/bin/env python3
"""PreToolUse guard for Claude in CI: copy to .claude/hooks/ci-bash-guard.py.

The Claude workflows load it through the action's `settings` input, so it runs only
in CI, never in a person's own session. It checks each Bash command's options and
paths on top of the workflow's --allowedTools rules, and never allows anything
itself: a command it passes still has to match those rules. Exit 2 refuses; the
workflows mark the hook onFailure block, so a crash or a missing file refuses too.

It reads the command the way bash does only for the plain subset Claude needs here:
words, single and double quotes, | || && ; and newlines, and 2>/dev/null. Anything
bash would expand or treat specially (variables, substitutions, globs, braces with a
comma or .., ~, backslashes, comments, redirections) is refused rather than guessed at.

What it allows, beyond each command's own option list:
- reading only inside the repo, /tmp, the runner temp folder's perf/ (the review's perf
  summary) and the installed plugins, never /proc, /sys, /dev (but /dev/null), git config
  or credential files, also through symlinks; Grep and Glob roots and patterns that would
  walk into .git, the runner temp folder, ~/.config, ~/.ssh, /proc, /sys or /dev are refused;
- Edit and Write only in the repo or /tmp, never in .git, .claude (which holds this file),
  .github, .mcp.json, CLAUDE.md or AGENTS.md;
- git fetch and push only to origin, commit message files only from the repo, and no
  --no-index, --filters or --textconv;
- git checkout only as -B claude/release-draft origin/<branch>, and fetch refspecs without
  a destination, so the working tree only ever holds origin's branches;
- gh api only, never graphql, PUT or DELETE; its writes only to issue comments, pull
  requests (title and body when changing one) and draft releases;
- jq programs that don't read the environment, files or modules.
Options are taken only in the spellings listed for each command; anything else is refused.
"""

import fnmatch
import json
import os
import re
import sys

WORK = "/tmp/depreview/"
CURL_HOSTS = ("api.osv.dev", "pypi.org", "files.pythonhosted.org", "crates.io", "static.crates.io")
COMMANDS = ("git", "gh", "jq", "npm", "mkdir", "tar", "unzip", "diff", "curl")
OPERATORS = ("&&", "||", "2>", "|", ";", "&", ">", "<", "(", ")")
CWD = "/"


class Refused(Exception):
    pass


def refuse(why):
    raise Refused(why)


def tokenize(command):
    """Words as bash would pass them, plus unquoted operators as ("op", text)."""
    out, word, i, n = [], None, 0, len(command)

    def end():
        nonlocal word
        if word is not None:
            out.append(("word", word))
        word = None

    while i < n:
        c = command[i]
        if c in " \t":
            end()
        elif c == "\n":
            end()
            out.append(("op", ";"))
        elif c == "'":
            j = command.find("'", i + 1)
            if j < 0:
                refuse("unclosed quote")
            word = (word or "") + command[i + 1 : j]
            i = j
        elif c == '"':
            j = i + 1
            while j < n and command[j] != '"':
                if command[j] in "$`\\":
                    refuse("$, ` and \\ aren't allowed inside double quotes here; use single quotes")
                j += 1
            if j >= n:
                refuse("unclosed quote")
            word = (word or "") + command[i + 1 : j]
            i = j
        elif c in "$`\\*?[]~#!":
            refuse(f"unquoted {c} isn't allowed here; quote the argument")
        elif c == "{":
            j = command.find("}", i)
            if j < 0 or not re.fullmatch(r"[A-Za-z_]+", command[i + 1 : j]):
                refuse("brace expansion isn't allowed here")
            word = (word or "") + command[i : j + 1]  # gh api's {owner} and {repo}
            i = j
        else:
            op = next((o for o in OPERATORS if command.startswith(o, i)), None)
            if op:
                if op == "2>" and word is not None:
                    refuse("redirections aren't allowed here")
                end()
                out.append(("op", op))
                i += len(op)
                continue
            word = (word or "") + c
        i += 1
    end()
    return out


def segments(tokens):
    seg, i = [], 0
    while i < len(tokens):
        t = tokens[i]
        nxt = tokens[i + 1] if i + 1 < len(tokens) else None
        if t[0] == "word":
            seg.append(t[1])
        elif t[1] in ("|", "||", "&&", ";"):
            yield seg
            seg = []
        elif t[1] in ("2>", ">") and nxt == ("word", "/dev/null"):
            i += 1  # throwing output away is fine
        else:
            refuse(f"shell operator {t[1]} isn't allowed here")
        i += 1
    yield seg


ROOTS = ("/proc", "/sys", "/dev", "/home/runner/work/_temp", "/home/runner/.config", "/home/runner/.ssh")
ALLOWED = ("/dev/null", "/home/runner/work/_temp/perf")  # the review workflow's perf summary
NAMES = re.compile(r"(^|/)(\.git/(modules/.+/)?config|\.gitconfig|\.git-credentials)$")


def within(p, root):
    return p == root or p.startswith(root + "/")


def sensitive(p):
    """A path, already absolute, that holds the runner's secrets or the system's."""
    if any(within(p, a) for a in ALLOWED):
        return False
    return any(within(p, r) for r in ROOTS) or bool(NAMES.search(p))


def readable_roots():
    """Where tools may reach at all: the repo, /tmp, the perf summary and the installed plugins."""
    return (os.path.realpath(CWD), "/tmp", ALLOWED[1], "/dev/null",
            "/home/runner/.claude/plugins", os.path.realpath(os.path.expanduser("~/.claude/plugins")))


def outside(p):
    """A path, already absolute, that is not under any readable root or is sensitive."""
    return sensitive(p) or not any(within(p, r) for r in readable_roots())


def holds_sensitive(p):
    """A directory that a search from would walk into a sensitive one, or a .git folder."""
    p = p.rstrip("/") or "/"
    return p == "/" or any(r.startswith(p + "/") for r in ROOTS) or bool(re.search(r"(^|/)\.git(/|$)", p))


def system_path(value):
    """True when a path in a word (also after = or : or @) leaves the readable roots, also through a symlink."""
    if "://" in value:
        return False  # a URL: each command's own check decides where it may go
    # The word itself, everything after each = or : in it (a flag's value, a field's value,
    # a rev:path), and each of those with one @ taken off (gh api -F field=@file).
    tails = [value] + [value[i + 1 :] for i, c in enumerate(value) if c in "=:"]
    for part in tails + [t[1:] for t in tails if t.startswith("@")]:
        if not part:
            continue
        p = os.path.normpath(os.path.join(CWD, part))
        if sensitive(p):
            return True
        if os.path.lexists(p):
            p = os.path.realpath(p)
        elif not (part.startswith(("/", "~")) or ".." in part.split("/")):
            continue  # a word that names no file here, such as a ref or a jq program
        if outside(p):
            return True
    return False


def under_work(path):
    return os.path.normpath(path).startswith(WORK) and ".." not in path.split("/")


def flag_value(args, i, flag):
    """The value of a flag written `-x v`, `--x v` or `--x=v`, and the next index."""
    if args[i].startswith(flag + "="):
        return args[i][len(flag) + 1 :], i + 1
    if i + 1 >= len(args):
        refuse(f"{flag} needs a value")
    return args[i + 1], i + 2


GIT_BANNED = ("--upload-pack", "--receive-pack", "--exec", "--output", "--config", "--config-env",
              "--ext-diff", "--open-files-in-pager", "--git-dir", "--work-tree", "--exec-path",
              "--no-index", "--filters", "--textconv")


def check_git(args):
    # -c and -C before the subcommand set config or change directory (`git commit -c` is fine).
    if args and args[0].startswith("-"):
        refuse(f"git option {args[0]} before the subcommand isn't allowed here")
    for a in args:
        name = a.split("=", 1)[0]
        # git takes any unambiguous start of a long option, so --upload-pa counts.
        if args[:1] == ["rev-parse"] and a == "--git-dir":
            continue  # only prints where .git is
        if name.startswith("--") and len(name) >= 4 and any(b.startswith(name) for b in GIT_BANNED):
            refuse(f"git option {name} isn't allowed here")
    if args[:1] in (["fetch"], ["push"]):
        check_remote(args[1:], FETCH_FLAGS if args[0] == "fetch" else PUSH_FLAGS)
    if args[:1] == ["checkout"] and not re.fullmatch(r"checkout -B claude/release-draft origin/\w[\w-]*(/\w[\w-]*)*", " ".join(args)):
        refuse("git checkout only as -B claude/release-draft origin/<branch> here")
    if args[:1] == ["fetch"] and any(":" in a for a in args[1:] if not a.startswith("-")):
        refuse("git fetch takes refspecs without a destination here")
    if args[:1] == ["commit"]:
        for val in commit_files(args[1:]):
            inside = os.path.realpath(os.path.join(CWD, val)).startswith(os.path.realpath(CWD) + "/")
            if not inside or system_path(val):
                refuse("git commit reads message files only from the repo")


FETCH_FLAGS = ("--no-tags", "--tags", "--prune", "--quiet", "-q", "--force", "-f", "--unshallow",
               "--all", "--no-recurse-submodules")
PUSH_FLAGS = ("--force", "-f", "--force-with-lease", "--set-upstream", "-u", "--quiet", "-q")


def check_remote(args, allowed):
    """git fetch and push take only the options listed and name no remote but origin."""
    i, positional = 0, []
    while i < len(args):
        a = args[i]
        if a in ("--depth", "--deepen") and i + 1 < len(args) and args[i + 1].isdigit():
            i += 2
            continue
        if a.startswith("-"):
            if a not in allowed and not re.fullmatch(r"--(depth|deepen)=\d+|--force-with-lease=[\w./:+-]+", a):
                refuse(f"git option {a} isn't allowed here")
        else:
            positional.append(a)
        i += 1
    for a in positional:
        if "://" in a or "::" in a or a.startswith(("/", ".", "~")) or re.match(r"[\w.-]+@[\w.-]+:", a):
            refuse("git fetch and push only talk to origin here")
    if positional and positional[0] != "origin":
        refuse("git fetch and push only talk to origin here")


def commit_files(args):
    """Every file git commit would read a message from: -F/-t in any short cluster, --file/--template prefixes."""
    out = []
    for i, a in enumerate(args):
        nxt = args[i + 1] if i + 1 < len(args) else ""
        if a.startswith("--"):
            name, eq, val = a.partition("=")
            if len(name) >= 3 and ("--file".startswith(name) or "--template".startswith(name)):
                out.append(val if eq else nxt)
        elif a.startswith("-") and len(a) > 1:
            for j, c in enumerate(a[1:], 1):
                if c in "mcCS":  # these take the rest of the word as their value
                    break
                if c in "Ft":
                    out.append(a[j + 1 :] or nxt)
                    break
    return out


def check_extract(args, tool, dest_flags, allowed):
    dest, i = None, 0
    while i < len(args):
        a = args[i]
        flag = next((f for f in dest_flags if a == f or a.startswith(f + "=")), None)
        if flag:
            dest, i = flag_value(args, i, flag)
            continue
        if a.startswith("-"):
            if not re.fullmatch(allowed, a):
                refuse(f"{tool} option {a} isn't allowed here")
        elif not under_work(a):
            refuse(f"{tool} reads only from {WORK}")
        i += 1
    if dest is None or not under_work(dest):
        refuse(f"{tool} must extract into {WORK}")


def check_curl(args):
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-o", "--output") or a.startswith("--output="):
            out, i = flag_value(args, i, "--output" if a.startswith("--output") else "-o")
            if not under_work(out):
                refuse(f"curl writes only under {WORK}")
            continue
        if a in ("-d", "--data", "--data-raw", "-A", "--user-agent", "-H", "--header"):
            val, i = flag_value(args, i, a)
            if val.startswith("@"):
                refuse("curl may not send a file")
            if a in ("-H", "--header") and val.strip().lower().startswith("host:"):
                refuse("curl may not set the Host header here")
            continue
        if a.startswith("-"):
            if not re.fullmatch(r"-[sSfL]+", a):
                refuse(f"curl option {a} isn't allowed here")
        else:
            m = re.match(r"https://([^/:@?#]+)(?:[/?#]|$)", a)
            if not m or m.group(1) not in CURL_HOSTS:
                refuse("curl may only fetch from the registries the review reads")
        i += 1


NPM_FLAGS = ("--ignore-scripts", "--diff-name-only", "--json", "--diff-text", "--diff-ignore-all-space", "--")


def npm_spec(a):
    if ":" in a or a.startswith((".", "/")) or ".." in a or (not a.startswith("@") and "/" in a):
        refuse(f"npm takes registry packages only, not {a}")


def check_npm(args):
    i, paths = 0, False
    while i < len(args):
        a = args[i]
        if a == "--pack-destination" or a.startswith("--pack-destination="):
            dest, i = flag_value(args, i, "--pack-destination")
            if not under_work(dest):
                refuse(f"npm pack writes only under {WORK}")
            continue
        if a == "--diff" or a.startswith("--diff="):
            spec, i = flag_value(args, i, "--diff")
            npm_spec(spec)
            paths = True  # after --diff specs, plain words are file paths inside the packages
            continue
        if a.startswith("--diff-unified="):
            i += 1
            continue
        if a.startswith("-"):
            if a not in NPM_FLAGS:
                refuse(f"npm option {a} isn't allowed here")
        elif not (paths and args[:1] == ["diff"] and not a.startswith("/") and ".." not in a):
            npm_spec(a)
        i += 1


JQ_ENV = re.compile(r"(?<![.\w$])env\b|\$ENV\b|\binput_filename\b|\$__prog|\$__loc__|\bget_search_list\b")


def check_jq(args):
    for a in args:
        if JQ_ENV.search(a) or re.search(r"\b(import|include)\b", a):
            refuse("jq programs may not read the environment or load modules here")
        cluster = re.match(r"-[A-Za-z]+", a) and not a.startswith("--")
        if a.split("=", 1)[0] == "--from-file" or (cluster and ("f" in a or "L" in a)):
            refuse("jq programs come only from the command line here")


def check_gh(args):
    if args[:1] != ["api"]:
        refuse("only gh api is allowed here")
    endpoints, fields, method, has_input, progs, _ = gh_parts(args[1:])
    if method in ("PUT", "DELETE"):
        refuse("gh api PUT and DELETE aren't allowed here")
    writes = method in ("POST", "PATCH") or ((fields or has_input) and method != "GET")
    for e in endpoints:
        path, _, query = e.partition("?")
        segments = [p for p in path.split("/") if p]
        if "://" in e or not re.fullmatch(r"[A-Za-z0-9_.{}/,:@+-]*", path) or not re.fullmatch(r"[A-Za-z0-9_.~{}/,:@+=&%*-]*", query) \
                or any(p in (".", "..") for p in segments):
            refuse("gh api endpoints are plain paths here")
        path = "/".join(segments).lower()
        if path == "graphql":
            refuse("gh api graphql isn't allowed here")
        if writes:
            check_gh_write(path, fields, has_input)
    check_jq(progs)  # gh api --jq runs a jq program too


GH_WRITES = (  # (endpoint under repos/<owner>/<repo>/, field names allowed or None for any)
    (r"issues/\d+/comments", None), (r"issues/comments/\d+", None),
    (r"pulls", None), (r"pulls/\d+", ("title", "body")),
    (r"releases", None), (r"releases/\d+", None), (r"releases/generate-notes", None),
)


def check_gh_write(path, fields, has_input):
    """gh api writes only comments, the release PR and draft releases."""
    m = re.fullmatch(r"repos/[^/]+/[^/]+/(.+)", path)
    rule = m and next((r for r in GH_WRITES if re.fullmatch(r[0], m.group(1))), None)
    if not rule:
        refuse("gh api writes only comments, pull requests and draft releases here")
    if rule[1] and any(k not in rule[1] for k, _ in fields):
        refuse(f"gh api may change only {', '.join(rule[1])} there")
    # A release only as a draft, which makes no tag; changing one must keep it a draft.
    if re.fullmatch(r"releases(/\d+)?", m.group(1)):
        drafts = [v for k, v in fields if k == "draft"]
        if has_input or not drafts or any(v != "true" for v in drafts):
            refuse("gh api writes releases only as drafts here")


GH_FIELD = ("-f", "-F", "--field", "--raw-field")
GH_VALUE = ("-X", "--method", "-H", "--header", "-q", "--jq", "--input", "--cache", "-p", "--preview")
GH_BOOL = ("--paginate", "--slurp", "-i", "--include", "--silent", "--verbose")


def gh_parts(args):
    """gh api's endpoints, (key, value) fields, method, whether --input is given, --jq programs
    and the endpoints' positions.

    Only the exact spellings listed are taken (a long value flag also as --name=value); any
    other option, such as a short cluster or an attached short value, is refused.
    """
    endpoints, fields, method, has_input, progs, at, i = [], [], None, False, [], [], 0
    while i < len(args):
        a = args[i]
        if a in GH_BOOL:
            i += 1
            continue
        if not a.startswith("-"):
            endpoints.append(a)
            at.append(i)
            i += 1
            continue
        name, eq, val = a.partition("=")
        if eq and name.startswith("--") and (name in GH_FIELD or name in GH_VALUE):
            flag, i = name, i + 1
        elif a in GH_FIELD or a in GH_VALUE:
            if i + 1 >= len(args):
                refuse(f"{a} needs a value")
            flag, val, i = a, args[i + 1], i + 2
        else:
            refuse(f"gh api option {a} isn't allowed here")
        if flag in GH_FIELD:
            fields.append(tuple(val.partition("=")[::2]))
        elif flag in ("-X", "--method"):
            method = val.upper()
        elif flag in ("-q", "--jq"):
            progs.append(val)
        elif flag == "--input":
            has_input = True
    return endpoints, fields, method, has_input, progs, at


def check_mkdir(args):
    for a in args:
        if a != "-p" and not under_work(a):
            refuse(f"mkdir only under {WORK}")


def check_diff(args):
    for a in args:
        if a.startswith("-") and not re.fullmatch(r"-[rquNa]+|--brief|--no-dereference", a):
            refuse(f"diff option {a} isn't allowed here")
    for a in args:
        if not a.startswith("-") and a != "/dev/null" and not under_work(os.path.realpath(a)):
            refuse(f"diff compares only files under {WORK}")
    if any(re.fullmatch(r"-[quNa]*r[quNa]*", a) for a in args) and "--no-dereference" not in args:
        refuse("diff -r needs --no-dereference here, so links in a package aren't followed")


CHECKS = {
    "git": check_git, "gh": check_gh, "jq": check_jq, "npm": check_npm, "curl": check_curl,
    "mkdir": check_mkdir, "diff": check_diff,
    "tar": lambda a: check_extract(a, "tar", ("-C", "--directory"), r"-[xzfvjJ]+"),
    "unzip": lambda a: check_extract(a, "unzip", ("-d",), r"-(q|qq|o|n)"),
}


def check(command):
    for seg in segments(tokenize(command)):
        if not seg:
            continue
        if seg[0] not in COMMANDS:
            refuse(f"{seg[0]} isn't a command this guard knows")
        skip = {i + 2 for i in gh_parts(seg[2:])[5]} if seg[:2] == ["gh", "api"] else set()
        for i, a in enumerate(seg):
            if i and i not in skip and system_path(a):
                refuse("that path is outside the folders this job may read")
        CHECKS[seg[0]](seg[1:])


GIT_NAMES = (".git", ".gitconfig", ".git-credentials")
GLOB_NAMES = GIT_NAMES + ("_temp", ".ssh", ".config", "proc", "sys", "dev")  # for patterns outside the repo


def braces(pattern):
    """The patterns a {a,b} glob stands for (one level, which is what file globs use)."""
    m = re.search(r"\{([^{}]*)\}", pattern)
    if not m:
        return [pattern]
    return [x for alt in m.group(1).split(",") for x in braces(pattern[: m.start()] + alt + pattern[m.end() :])]


def check_pattern(pattern, root):
    """A Grep or Glob file pattern, read from its search root, stays in the readable roots.

    Its literal start is checked as a path, links included. After the first wildcard, a
    pattern in the repo may not name git's files, and one elsewhere (such as an unpacked
    package) may not name any sensitive folder; ripgrep doesn't follow links while it walks.
    """
    if pattern.startswith("~") or "\\" in pattern or re.search(r"[@!+*?]\(", pattern):
        refuse("search patterns stay inside the work folder here")
    for one in braces(pattern):
        if ".." in one.split("/"):
            refuse("search patterns stay inside the work folder here")
        one = os.path.normpath(os.path.join(CWD, root or "", one))
        fixed = re.split(r"/[^/]*[*?\[{]", one, maxsplit=1)[0] or "/"
        if system_path(fixed) or holds_sensitive(os.path.realpath(fixed)):
            refuse("search patterns stay inside the work folder here")
        names = GIT_NAMES if within(os.path.realpath(fixed), os.path.realpath(CWD)) else GLOB_NAMES
        for seg in one[len(fixed) :].split("/"):
            if seg.strip("*") and any(fnmatch.fnmatchcase(n, seg) for n in names):
                refuse("search patterns stay inside the work folder here")


def main():
    global CWD
    event = json.load(sys.stdin)
    CWD = event.get("cwd") or "/"
    tool, given = event.get("tool_name"), event.get("tool_input", {})
    try:
        if tool == "Bash":
            check(given.get("command", ""))
        elif tool in ("Edit", "Write"):
            p = os.path.realpath(os.path.join(CWD, given.get("file_path", "")))
            repo = os.path.realpath(CWD)
            rel = os.path.relpath(p, repo) if within(p, repo) else ""
            if sensitive(p) or not (rel or within(p, "/tmp")) or re.search(r"(^|/)\.git(/|$)", p) \
                    or re.match(r"(\.claude|\.github)(/|$)|(\.mcp\.json|CLAUDE\.md|AGENTS\.md)$", rel):
                refuse("files are written only in the repo or /tmp here")
        elif tool in ("Read", "Grep", "Glob"):
            for key in ("file_path", "path"):
                if given.get(key) and system_path(given[key]):
                    refuse("system paths aren't readable here")
            if tool != "Read" and given.get("path"):
                p = os.path.normpath(os.path.join(CWD, given["path"]))
                if holds_sensitive(p) or holds_sensitive(os.path.realpath(p)):
                    refuse("searches start inside the work folder here")
            pattern = given.get("glob") or (given.get("pattern") if tool == "Glob" else "")
            if pattern:
                check_pattern(pattern, given.get("path"))
    except Refused as e:
        print(f"ci-bash-guard: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
