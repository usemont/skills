"""Check one isolated installation against the checkout, including public installs."""

import json
import os
import subprocess as sp
import sys
from pathlib import Path

from test_review import check_review


REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
NAMES = sorted(path.parent.name for path in SKILLS.glob("*/SKILL.md"))


def loaded_skills(codex):
    # Wait for the initialize response before requesting skills. No login or model turn.
    command = ["timeout", "-k", "5s", "30s", codex, "app-server", "--listen", "stdio://"]
    with sp.Popen(command, stdin=sp.PIPE, stdout=sp.PIPE, text=True) as server:
        def send(**message):
            print(json.dumps({"jsonrpc": "2.0", **message}), file=server.stdin, flush=True)

        def response(request_id):
            for line in server.stdout:
                message = json.loads(line)
                if message.get("id") == request_id:
                    if "error" in message:
                        raise SystemExit(f"Codex app-server: {message['error']}")
                    return message["result"]
            raise SystemExit(f"Codex app-server stopped before response {request_id}")

        send(id=1, method="initialize", params={
            "clientInfo": {"name": "mont_install", "version": "1.0"},
            "capabilities": {"experimentalApi": True},
        })
        response(1)
        send(method="initialized")
        send(id=2, method="skills/list", params={"cwds": [str(Path.cwd())], "forceReload": True})
        result, = response(2)["data"]
        if result["errors"]:
            raise SystemExit(f"Codex skill errors: {result['errors']}")
        return result["skills"]


def plugin(codex, source):
    home = Path(os.environ["CODEX_HOME"])
    (home / "config.toml").write_text("[analytics]\nenabled = false\n")
    version = json.loads((REPO / "plugin.json").read_text())["version"]
    sp.run([codex, "plugin", "marketplace", "add", source], check=True)
    added = json.loads(sp.check_output([codex, "plugin", "add", "mont@mont", "--json"]))
    listing = sp.check_output([codex, "plugin", "list", "--marketplace", "mont", "--json"])
    installed, = json.loads(listing)["installed"]
    if (installed["pluginId"] != "mont@mont" or installed["version"] != version
            or not installed["installed"] or not installed["enabled"]):
        raise SystemExit(f"Expected enabled mont@mont {version}, got {installed}")

    root = Path(added["installedPath"]).resolve() / "skills"
    if not root.is_relative_to(home):
        raise SystemExit(f"Plugin not installed in the isolated Codex home: {root}")
    actual = sorted((s["name"], s["enabled"], Path(s["path"])) for s in loaded_skills(codex)
                    if s["name"].startswith("mont:") or Path(s["path"]).is_relative_to(root))
    expected = [(f"mont:{name}", True, root / name / "SKILL.md") for name in NAMES]
    if actual != expected:
        raise SystemExit(f"Expected enabled mont:* skills {NAMES} from {root}, got {actual}")
    print(f"Codex loaded mont@mont {version}: {', '.join(NAMES)}")
    return root


def claude_plugin(claude, source):
    for filename in ("plugin.json", "marketplace.json"):
        sp.run([claude, "plugin", "validate", REPO / ".claude-plugin" / filename], check=True)
    sp.run([claude, "plugin", "marketplace", "add", source], check=True)
    sp.run([claude, "plugin", "install", "mont@mont"], check=True)
    installed, = json.loads(sp.check_output([claude, "plugin", "list", "--json"]))
    version = json.loads((REPO / "plugin.json").read_text())["version"]
    if installed["id"] != "mont@mont" or installed["version"] != version or not installed["enabled"]:
        raise SystemExit(f"Expected enabled mont@mont {version}, got {installed}")
    root = Path(installed["installPath"]).resolve() / "skills"
    if not root.is_relative_to(Path.home()):
        raise SystemExit(f"Plugin not installed in the isolated Claude home: {root}")
    print(f"Claude Code installed mont@mont {version}")
    return root


def standalone(skills, source, agent):
    command = [skills, "add", source, "--skill", "*", "--agent", agent, "--copy", "--yes", "--json"]
    added = json.loads(sp.check_output(command))
    if sorted(row["name"] for row in added) != NAMES or any(row["status"] != "installed" for row in added):
        raise SystemExit(f"Expected standalone installs {NAMES}, got {added}")
    listed = json.loads(sp.check_output([skills, "list", "--json"]))
    if sorted(row["name"] for row in listed) != NAMES:
        raise SystemExit(f"Expected standalone skills {NAMES}, got {listed}")
    print(f"Standalone {agent} skills: {', '.join(NAMES)}")
    return Path.cwd() / ".agents/skills"


def files(root):
    paths = set()
    for path in root.rglob("*"):
        if path.is_symlink():
            raise SystemExit(f"Expected copied skills, found symlink: {path}")
        if path.is_file():
            paths.add(path.relative_to(root))
    return paths


def main():
    clients, channel, source = sys.argv[1:]
    if channel == "plugin":
        root = plugin(Path(clients) / "codex", source)
    elif channel == "claude":
        root = claude_plugin(Path(clients) / "claude", source)
    else:
        root = standalone(Path(clients) / "skills", source, channel)
    if root.is_symlink() or not root.is_dir():
        raise SystemExit(f"Expected a skills directory at {root}")
    expected, actual = files(SKILLS), files(root)
    if actual != expected:
        raise SystemExit(f"Missing files: {expected - actual}; extra files: {actual - expected}")
    for path in expected:
        if (SKILLS / path).read_bytes() != (root / path).read_bytes():
            raise SystemExit(f"Installed file differs from checkout: {path}")
    check_review(root / "mont-video-review/scripts/review.py")


if __name__ == "__main__":
    main()
