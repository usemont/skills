"""Read-only version guard and release planner. Run from a full checkout."""

import argparse
import json
import re
import subprocess


DISTRIBUTION = ("plugin.json", ".agents/plugins", ".claude-plugin", ".cursor-plugin", "assets", "skills")


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def version(ref):
    value = json.loads(git("show", f"{ref}:plugin.json"))["version"]
    component = r"(?:0|[1-9][0-9]*)"
    if not isinstance(value, str) or not re.fullmatch(rf"{component}\.{component}\.{component}", value):
        raise SystemExit(f"{ref}: plugin.json version must be stable X.Y.Z")
    return tuple(map(int, value.split(".")))


def tag_for(number):
    return "v" + ".".join(map(str, number))


def plan(base, latest, current):
    previous = version(base)
    if latest is not None:
        if latest != tag_for(previous):
            raise SystemExit("Latest release tag does not match its plugin.json version")
        if git("merge-base", base, "HEAD") != git("rev-parse", f"{base}^{{commit}}"):
            raise SystemExit("Latest release is not an ancestor of this checkout")
    if current < previous:
        raise SystemExit(f"Plugin version cannot go backwards from {tag_for(previous)}")
    if current == previous:
        if git("diff", "--name-only", base, "HEAD", "--", *DISTRIBUTION):
            raise SystemExit("Bump plugin.json version when changing the plugin or skills")
        return "published"

    tag = tag_for(current)
    if not git("tag", "--list", tag):
        return "create"
    if git("rev-parse", f"refs/tags/{tag}") != git("rev-parse", "HEAD"):
        raise SystemExit(f"{tag} already points elsewhere; never move a release tag")
    return "resume"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--base", help="PR base SHA")
    source.add_argument("--latest", help="Latest published GitHub release tag")
    args = parser.parse_args()
    current = version("HEAD")
    action = plan(args.base or f"refs/tags/{args.latest}", args.latest, current)
    if args.latest is not None:
        print(f"action={action}")
        print(f"tag={tag_for(current)}")
        print(f"latest={args.latest}")
