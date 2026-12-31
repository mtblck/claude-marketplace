#!/usr/bin/env python3
"""PreToolUse guard for Claude in CI: copy to .claude/hooks/ci-bash-guard.py.

The Claude workflows load it through the action's `settings` input, so it runs only
in CI, never in a person's own session. It checks each Bash command's options and
paths on top of the workflow's --allowedTools rules, and never allows anything
itself: a command it passes still has to match those rules. Exit 2 refuses; the
workflows mark the hook onFailure block, so a crash or a missing file refuses too.
"""

import json
import re
import shlex
import sys

WORK = "/tmp/depreview/"
CURL_HOSTS = ("api.osv.dev", "pypi.org", "files.pythonhosted.org", "crates.io", "static.crates.io")


def refuse(why):
    print(f"ci-bash-guard: {why}", file=sys.stderr)
    sys.exit(2)


def under_work(path):
    return path.startswith(WORK) and ".." not in path.split("/")


def flag_value(args, i, flag):
    """The value of a flag written `-x v`, `--x v` or `--x=v`, and the next index."""
    a = args[i]
    if a.startswith(flag + "="):
        return a[len(flag) + 1 :], i + 1
    if i + 1 >= len(args):
        refuse(f"{flag} needs a value")
    return args[i + 1], i + 2


def check_git(args):
    for a in args:
        name = a.split("=", 1)[0]
        if name in ("--upload-pack", "--receive-pack", "--exec", "--output", "--config", "--config-env",
                    "--ext-diff", "--open-files-in-pager", "--git-dir", "--work-tree"):
            refuse(f"git option {name} isn't allowed here")
    # -c and -C before the subcommand set config or change directory (`git commit -c` is fine).
    if args and args[0] in ("-c", "-C"):
        refuse(f"git option {args[0]} isn't allowed here")


def check_tar(args):
    dest = None
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-C", "--directory") or a.startswith("--directory="):
            dest, i = flag_value(args, i, "--directory" if a.startswith("--directory") else "-C")
            continue
        if a.startswith("-"):
            if not re.fullmatch(r"-[xzfvjJ]+", a):
                refuse(f"tar option {a} isn't allowed here")
        elif not under_work(a):
            refuse(f"tar reads only from {WORK}")
        i += 1
    if dest is None or not under_work(dest):
        refuse(f"tar must extract with -C into {WORK}")


def check_unzip(args):
    dest = None
    i = 0
    while i < len(args):
        a = args[i]
        if a == "-d":
            dest, i = flag_value(args, i, "-d")
            continue
        if a.startswith("-"):
            if a not in ("-q", "-qq", "-o", "-n"):
                refuse(f"unzip option {a} isn't allowed here")
        elif not under_work(a):
            refuse(f"unzip reads only from {WORK}")
        i += 1
    if dest is None or not under_work(dest):
        refuse(f"unzip must extract with -d into {WORK}")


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
            if a in ("-d", "--data") and val.startswith("@"):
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


NPM_FLAGS = ("--ignore-scripts", "--diff-name-only", "--json", "--diff-text", "--diff-ignore-all-space")


def check_npm_spec(a):
    if ":" in a or a.startswith((".", "/", "~")) or ".." in a or (not a.startswith("@") and "/" in a):
        refuse(f"npm takes registry packages only, not {a}")


def check_npm(args):
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--pack-destination" or a.startswith("--pack-destination="):
            dest, i = flag_value(args, i, "--pack-destination")
            if not under_work(dest):
                refuse(f"npm pack writes only under {WORK}")
            continue
        if a.startswith("--diff=") or a == "--diff":
            spec, i = flag_value(args, i, "--diff")
            check_npm_spec(spec)
            continue
        if a.startswith("--diff-unified="):
            i += 1
            continue
        if a.startswith("-"):
            if a not in NPM_FLAGS:
                refuse(f"npm option {a} isn't allowed here")
        else:
            check_npm_spec(a)
        i += 1


def check_mkdir(args):
    for a in args:
        if a != "-p" and not under_work(a):
            refuse(f"mkdir only under {WORK}")


def check_gh(args):
    for a in args:
        if a.split("=", 1)[0] == "--hostname":
            refuse("gh --hostname isn't allowed here")


CHECKS = {"git": check_git, "tar": check_tar, "unzip": check_unzip, "curl": check_curl,
          "npm": check_npm, "mkdir": check_mkdir, "gh": check_gh}
SEPARATORS = {"|", "||", "&&", ";", "\n"}


def run_checks(segment):
    if not segment:
        return
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", segment[0]):
        refuse("setting environment variables isn't allowed here")
    CHECKS.get(segment[0], lambda _a: None)(segment[1:])


def check(command):
    if "`" in command or "$(" in command or "<(" in command or ">(" in command:
        refuse("command substitution isn't allowed here")
    # Lines are separate commands; only the checks see this copy, so a newline inside
    # quotes turning into " ; " changes nothing that runs.
    lexer = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError as e:
        refuse(f"can't parse the command ({e})")
    segment = []
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t in SEPARATORS:
            run_checks(segment)
            segment = []
        elif t == ">" and tokens[i + 1 : i + 2] == ["/dev/null"]:
            # Throwing output away is fine: `2>/dev/null`, `>/dev/null`.
            if segment and segment[-1] in ("1", "2"):
                segment.pop()
            i += 1
        elif t == ">&" and tokens[i + 1 : i + 2] in (["1"], ["2"]):
            if segment and segment[-1] in ("1", "2"):
                segment.pop()
            i += 1
        elif set(t) <= set("<>&|;()"):
            refuse(f"shell operator {t} isn't allowed here")
        elif re.search(r"/proc(/|$)|(^|=|/)sys/|environ", t) or re.match(r"/dev/(?!null$)", t):
            refuse("system paths aren't readable here")
        else:
            segment.append(t)
        i += 1
    run_checks(segment)


def main():
    event = json.load(sys.stdin)
    if event.get("tool_name") == "Bash":
        check(event.get("tool_input", {}).get("command", ""))
    sys.exit(0)


if __name__ == "__main__":
    main()
