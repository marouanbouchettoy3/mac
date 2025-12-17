#!/usr/bin/env python3
"""
mb.py - Ultimate Git wrapper with ALL common commands + smart features
"""

import argparse
import subprocess
import sys

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
except ImportError:
    print("Colorama not found. Installing automatically...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "colorama"])
        from colorama import init, Fore, Style
        init(autoreset=True)
        print(Fore.GREEN + "Colorama installed successfully!")
    except Exception as e:
        print(Fore.RED + f"Failed to install colorama: {e}")
        print("Please install manually: pip install colorama")
        sys.exit(1)

def run_git(cmd, capture=False):
    full_cmd = ["git"] + cmd
    print(Fore.YELLOW + f"Running: {' '.join(full_cmd)}")
    try:
        result = subprocess.run(full_cmd, capture_output=True, text=True)
        if result.stdout and not capture:
            print(Fore.CYAN + result.stdout.rstrip())
        if result.stderr:
            print(Fore.RED + result.stderr.rstrip())
        return result
    except FileNotFoundError:
        print(Fore.RED + "Git is not installed or not in your PATH.")
        sys.exit(1)

def generate_commit_message():
    diff = run_git(["diff", "--staged", "--name-only"], capture=True)
    if not diff.stdout.strip():
        return "chore: minor changes"

    files = diff.stdout.strip().split("\n")
    file_types = set()

    for file in files:
        if file.endswith(('.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.go', '.rs')):
            file_types.add("code")
        elif file.endswith(('.md', '.txt', 'README')) or file.startswith('docs/'):
            file_types.add("docs")
        elif file.endswith(('.json', '.yaml', '.yml', '.toml', '.env', '.gitignore')):
            file_types.add("config")
        elif 'test/' in file or file.endswith('_test.go') or '/tests/' in file:
            file_types.add("test")

    if "test" in file_types:
        return "test: update tests"
    elif "docs" in file_types:
        return "docs: update documentation"
    elif "config" in file_types:
        return "chore: update configuration"
    elif len(files) > 10:
        return "chore: multiple updates"
    else:
        return "fix: bug fixes and improvements"

def print_colored_help():
    print(Fore.MAGENTA + Style.BRIGHT + "\n🔥 mb.py - All available commands:\n")
    commands = [
        ("--acp [MSG]",          "Add all, commit (auto/custom msg), push"),
        ("-c, --commit [MSG]",   "Commit with auto-generated or custom message"),
        ("--init",               "git init"),
        ("--clone URL",          "git clone <url>"),
        ("-s, --status",         "git status"),
        ("-a, --add [FILES]",    "git add <files> (no args → add .)"),
        ("--diff",               "git diff"),
        ("--diff-staged",        "git diff --staged"),
        ("--restore FILES",      "git restore <files>"),
        ("--reset-file FILES",   "git reset <files>"),
        ("--rm FILES",           "git rm <files>"),
        ("--mv OLD NEW",         "git mv <old> <new>"),
        ("-b, --branch [NAME]",  "List branches or create new"),
        ("--checkout BRANCH",    "git checkout <branch>"),
        ("--checkout-b BRANCH",  "git checkout -b <branch>"),
        ("--switch BRANCH",      "git switch <branch>"),
        ("--switch-c BRANCH",     "git switch -c <branch>"),
        ("--merge BRANCH",       "git merge <branch>"),
        ("--mergetool",          "git mergetool"),
        ("-l, --log",            "git log --oneline --graph --decorate"),
        ("--blame FILE",         "git blame <file>"),
        ("--show COMMIT",        "git show <commit>"),
        ("--reset-hard COMMIT",  "git reset --hard <commit> (with confirm)"),
        ("--revert COMMIT",      "git revert <commit>"),
        ("--reflog",             "git reflog"),
        ("--remote",             "git remote -v"),
        ("--remote-add NAME URL","git remote add <name> <url>"),
        ("--fetch",              "git fetch"),
        ("--pull",               "git pull"),
        ("-p, --push",           "git push"),
        ("--push-u BRANCH",      "git push -u origin <branch>"),
        ("--stash",              "git stash"),
        ("--stash-pop",          "git stash pop"),
        ("--stash-list",         "git stash list"),
        ("--tag [NAME]",         "List tags or create lightweight tag"),
        ("--tag-a NAME",         "Create annotated tag (use with --msg)"),
        ("--msg TEXT",           "Message for annotated tag"),
        ("--help-cmd CMD",       "git help <command>"),
        ("--raw ...",            "Run any raw git command"),
        ("-h, --help",           "Show this help"),
    ]
    for cmd, desc in commands:
        print(Fore.GREEN + f"  {cmd.ljust(25)}" + Fore.CYAN + f"{desc}")
    print(Fore.YELLOW + "\n💡 Pro tips:")
    print(Fore.WHITE + "   mb.py --acp                  → add . + auto commit + push")
    print(Fore.WHITE + "   mb.py --acp \"Fix bug\"       → add . + custom commit + push")
    print(Fore.WHITE + "   mb.py -c                     → commit with auto message")
    print(Fore.WHITE + "   mb.py -c \"My message\"       → commit with custom message\n")

def main():
    parser = argparse.ArgumentParser(
        description="Ultimate Git shortcut tool with smart commit messages",
        add_help=False
    )
    parser.add_argument("-h", "--help", action="store_true", help="Show all commands with explanations")

    parser.add_argument("--acp", type=str, metavar="MSG", help=argparse.SUPPRESS)
    parser.add_argument("-c", "--commit", type=str, nargs="?", const="", help=argparse.SUPPRESS)

    parser.add_argument("--init", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--clone", type=str, metavar="URL", help=argparse.SUPPRESS)
    parser.add_argument("-s", "--status", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("-a", "--add", nargs="*", default=[], help=argparse.SUPPRESS)  # Fixed: use default instead of const
    parser.add_argument("--diff", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--diff-staged", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--restore", nargs="*", help=argparse.SUPPRESS)
    parser.add_argument("--reset-file", nargs="+", help=argparse.SUPPRESS)
    parser.add_argument("--rm", nargs="+", help=argparse.SUPPRESS)
    parser.add_argument("--mv", nargs=2, metavar=("OLD", "NEW"), help=argparse.SUPPRESS)
    parser.add_argument("-b", "--branch", nargs="?", const=True, help=argparse.SUPPRESS)
    parser.add_argument("--checkout", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--checkout-b", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--switch", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--switch-c", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--merge", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--mergetool", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("-l", "--log", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--blame", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--show", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--reset-hard", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--revert", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--reflog", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--remote", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--remote-add", nargs=2, metavar=("NAME", "URL"), help=argparse.SUPPRESS)
    parser.add_argument("--fetch", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--pull", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("-p", "--push", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--push-u", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--stash", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--stash-pop", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--stash-list", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--tag", nargs="?", const=True, help=argparse.SUPPRESS)
    parser.add_argument("--tag-a", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--msg", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--help-cmd", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--raw", nargs=argparse.REMAINDER, help=argparse.SUPPRESS)

    args = parser.parse_args()

    if args.help:
        print_colored_help()
        sys.exit(0)

    executed = False

    if args.raw:
        run_git(args.raw)
        executed = True

    if args.acp is not None:
        message = args.acp if args.acp else generate_commit_message()
        print(Fore.MAGENTA + "🚀 ACP: Add all + Commit + Push")
        run_git(["add", "."])
        run_git(["commit", "-m", message])
        run_git(["push"])
        executed = True

    if args.commit is not None:
        message = generate_commit_message() if args.commit == "" else args.commit
        if args.commit == "":
            print(Fore.GREEN + f"Auto-generated commit message: {message}")
        run_git(["commit", "-m", message])
        executed = True

    if args.init:
        run_git(["init"])
        executed = True
    if args.clone:
        run_git(["clone", args.clone])
        executed = True
    if args.status:
        run_git(["status"])
        executed = True
    if args.add is not None:
        files = args.add if args.add else ["."]
        run_git(["add"] + files)
        executed = True
    if args.diff:
        run_git(["diff"])
        executed = True
    if args.diff_staged:
        run_git(["diff", "--staged"])
        executed = True
    if args.restore is not None:
        run_git(["restore"] + args.restore)
        executed = True
    if args.reset_file:
        run_git(["reset"] + args.reset_file)
        executed = True
    if args.rm:
        run_git(["rm"] + args.rm)
        executed = True
    if args.mv:
        run_git(["mv", args.mv[0], args.mv[1]])
        executed = True
    if args.branch is not None:
        if args.branch is True:
            run_git(["branch"])
        else:
            run_git(["branch", args.branch])
        executed = True
    if args.checkout:
        run_git(["checkout", args.checkout])
        executed = True
    if args.checkout_b:
        run_git(["checkout", "-b", args.checkout_b])
        executed = True
    if args.switch:
        run_git(["switch", args.switch])
        executed = True
    if args.switch_c:
        run_git(["switch", "-c", args.switch_c])
        executed = True
    if args.merge:
        run_git(["merge", args.merge])
        executed = True
    if args.mergetool:
        run_git(["mergetool"])
        executed = True
    if args.log:
        run_git(["log", "--oneline", "--graph", "--decorate"])
        executed = True
    if args.blame:
        run_git(["blame", args.blame])
        executed = True
    if args.show:
        run_git(["show", args.show])
        executed = True
    if args.reset_hard:
        confirm = input(Fore.RED + "⚠️  DANGER: reset --hard will discard changes. Continue? (y/N): ")
        if confirm.lower() == 'y':
            run_git(["reset", "--hard", args.reset_hard])
        executed = True
    if args.revert:
        run_git(["revert", args.revert])
        executed = True
    if args.reflog:
        run_git(["reflog"])
        executed = True
    if args.remote:
        run_git(["remote", "-v"])
        executed = True
    if args.remote_add:
        run_git(["remote", "add", args.remote_add[0], args.remote_add[1]])
        executed = True
    if args.fetch:
        run_git(["fetch"])
        executed = True
    if args.pull:
        run_git(["pull"])
        executed = True
    if args.push:
        run_git(["push"])
        executed = True
    if args.push_u:
        run_git(["push", "-u", "origin", args.push_u])
        executed = True
    if args.stash:
        run_git(["stash"])
        executed = True
    if args.stash_pop:
        run_git(["stash", "pop"])
        executed = True
    if args.stash_list:
        run_git(["stash", "list"])
        executed = True
    if args.tag is not None:
        if args.tag is True:
            run_git(["tag"])
        else:
            run_git(["tag", args.tag])
        executed = True
    if args.tag_a:
        msg = args.msg or "Annotated tag"
        run_git(["tag", "-a", args.tag_a, "-m", msg])
        executed = True
    if args.help_cmd:
        run_git(["help", args.help_cmd])
        executed = True

    if not executed:
        print_colored_help()

if __name__ == "__main__":
    main()