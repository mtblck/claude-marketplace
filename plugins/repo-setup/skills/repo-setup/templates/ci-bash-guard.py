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
"""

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


def sensitive(p):
    """A path, already absolute, that holds the runner's secrets or the system's."""
    return bool(
        re.match(r"/(proc|sys)(/|$)", p)
        or (p.startswith("/dev/") and p != "/dev/null")
        or re.search(r"(^|/)\.git/config$|(^|/)\.gitconfig$|(^|/)\.git-credentials$", p)
        or re.match(r"/home/runner/(work/_temp|\.config|\.ssh)(/|$)", p)
    )


def system_path(value):
    """True when any path in a word reaches a sensitive path, also through a symlink."""
    for part in [value] + value.split("=")[1:] + value.split(":")[1:]:
        part = part.lstrip("@")  # gh api -F field=@file
        if not part:
            continue
        p = os.path.normpath(os.path.join(CWD, part))
        if sensitive(p) or (os.path.lexists(p) and sensitive(os.path.realpath(p))):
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
              "--ext-diff", "--open-files-in-pager", "--git-dir", "--work-tree", "--exec-path")


def check_git(args):
    # -c and -C before the subcommand set config or change directory (`git commit -c` is fine).
    if args and args[0].startswith("-"):
        refuse(f"git option {args[0]} before the subcommand isn't allowed here")
    for a in args:
        name = a.split("=", 1)[0]
        # git takes any unambiguous start of a long option, so --upload-pa counts.
        if name.startswith("--") and len(name) >= 4 and any(b.startswith(name) for b in GIT_BANNED):
            refuse(f"git option {name} isn't allowed here")
    if args[:1] in (["fetch"], ["push"]):
        for a in args[1:]:
            if "://" in a or "::" in a or a.startswith(("/", ".", "~")) or re.match(r"[\w.-]+@[\w.-]+:", a):
                refuse("git fetch and push only talk to origin here")
    if args[:1] == ["commit"]:
        for i, a in enumerate(args):
            for flag in ("-F", "--file", "--template", "-t"):
                if a == flag or a.startswith(flag + "="):
                    val = a[len(flag) + 1 :] if "=" in a else (args[i + 1] if i + 1 < len(args) else "")
                    if not os.path.realpath(os.path.join(CWD, val)).startswith(os.path.realpath(CWD) + "/"):
                        refuse("git commit reads message files only from the repo")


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


JQ_ENV = re.compile(r"\benv\b|\$ENV\b|\binput_filename\b|\$__prog|\$__loc__|\bget_search_list\b")


def check_jq(args):
    for a in args:
        if JQ_ENV.search(a) or re.search(r"\b(import|include)\b", a):
            refuse("jq programs may not read the environment or load modules here")
        if a in ("-f", "--from-file", "-L") or a.startswith(("--from-file=", "-L")):
            refuse("jq programs come only from the command line here")


def check_gh(args):
    words = " ".join(args)
    for i, a in enumerate(args):
        if a.split("=", 1)[0] == "--hostname" or "://" in a:
            refuse("gh api talks only to GitHub's API here")
        if a in ("-X", "--method") and i + 1 < len(args) and args[i + 1].upper() in ("PUT", "DELETE"):
            refuse("gh api PUT and DELETE aren't allowed here")
        if a.upper() in ("--METHOD=PUT", "--METHOD=DELETE", "-XPUT", "-XDELETE"):
            refuse("gh api PUT and DELETE aren't allowed here")
        if re.search(r"(^|/)(merge|merges|git/refs|git/tags)(/|$|\?)", a.split("?")[0]) and not a.startswith("-"):
            refuse("gh api may not merge or write refs here")
    # Creating a release (any field makes it a POST) only as a draft, which makes no tag.
    # Changing one (PATCH) must keep it a draft too: publishing it would make the tag.
    if re.search(r"(^|\s)\S*/releases(/\d+)?(\s|$)", words) and re.search(r"(^|\s)-[fF](\s|$)|--(raw-)?field|--input", words):
        if not re.search(r"(^|\s)draft=true(\s|$)", words) or "--input" in words:
            refuse("gh api writes releases only as drafts here")
    # gh api --jq runs a jq program too (its -f is a field, not a program file).
    progs = [args[i + 1] for i, a in enumerate(args[:-1]) if a in ("--jq", "-q")]
    progs += [a[len("--jq=") :] for a in args if a.startswith("--jq=")]
    check_jq(progs)


def check_mkdir(args):
    for a in args:
        if a != "-p" and not under_work(a):
            refuse(f"mkdir only under {WORK}")


def check_diff(args):
    for a in args:
        if a.startswith("-") and not re.fullmatch(r"-[rquNa]+|--brief|--no-dereference", a):
            refuse(f"diff option {a} isn't allowed here")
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
        for a in seg[1:]:
            if system_path(a):
                refuse("system paths aren't readable here")
        CHECKS[seg[0]](seg[1:])


def main():
    global CWD
    event = json.load(sys.stdin)
    CWD = event.get("cwd") or "/"
    tool, given = event.get("tool_name"), event.get("tool_input", {})
    try:
        if tool == "Bash":
            check(given.get("command", ""))
        elif tool in ("Read", "Grep", "Glob"):
            for key in ("file_path", "path"):
                if given.get(key) and system_path(given[key]):
                    refuse("system paths aren't readable here")
    except Refused as e:
        print(f"ci-bash-guard: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
