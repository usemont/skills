"""Check the public workflows catalog and skill references without running upstream code."""

import json
import re
from base64 import b64decode
from pathlib import Path
from urllib.request import urlopen

REPO = "https://github.com/usemont/workflows"
RAW = "https://raw.githubusercontent.com/usemont/workflows"
GIT = "https://api.github.com/repos/usemont/workflows/git"
REVIEWED = "2a20637be83f21ee82f8caa7e06ba9e8abae7e7c"
PIN = "17f3c6c5aa3003349f7dcc070c2692cf85b3cd88"
RIBBONS = "templates/kinetic/stretch-row-repeater"


def fetch(url):
    print(f"Reading {url}", flush=True)
    with urlopen(url, timeout=30) as response:
        return response.read()


def check_pin(motion):
    base = f"{RAW}/{PIN}/{RIBBONS}"
    links = {
        f"{base}/scene.tsx",
        f"{REPO}/blob/{PIN}/{RIBBONS}/scene.tsx",
        f"{REPO}/blob/{PIN}/{RIBBONS}/template.mont",
    }
    for link in links:
        if link not in motion:
            raise SystemExit(f"Linux fallback must reference {link}")
    scene = fetch(f"{base}/scene.tsx")
    contract = fetch(f"{base}/template.mont")
    if b'defineSpanScene(' not in scene or b'id: "stretch-row-repeater"' not in scene:
        raise SystemExit("Pinned stretch-row scene is missing or incompatible")
    if json.loads(contract)["id"] != "stretch-row-repeater" or b'"sourceTsx"' not in contract:
        raise SystemExit("Pinned template no longer uses sourceTsx")
    return links


def require(tree, path, kind="blob"):
    item = tree.get(path, {})
    if item.get("type") != kind or item.get("size") == 0 or item.get("mode") == "120000":
        raise SystemExit(f"Missing or invalid {kind} in usemont/workflows: {path}")
    return item


def read_blob(tree, path):
    # Use the same snapshot as the tree even if main advances during this run.
    sha = require(tree, path)["sha"]
    blob = json.loads(fetch(f"{GIT}/blobs/{sha}"))
    return b64decode(blob["content"]).decode()


def check_catalog(tree):
    catalog = json.loads(read_blob(tree, "catalog.json"))
    if catalog["schemaVersion"] != 1:
        raise SystemExit("Unsupported workflows catalog schema")
    entries = {}
    for section in ("templates", "tools", "workflows"):
        if not catalog[section]:
            raise SystemExit(f"Empty catalog section: {section}")
        for item in catalog[section]:
            name = item["name"]
            key = section, name
            if key in entries:
                raise SystemExit(f"Duplicate {section} entry: {name}")
            entries[key] = item
            if section == "tools" and "example" in item:
                example = item["example"]
                for asset in [example["recipe"], *example["assets"], *example["previews"].values()]:
                    require(tree, asset["path"])
                continue
            folder = item["path"]
            if section == "tools":
                require(tree, item["packagePath"])
            elif item.get("entry", "scene.tsx") not in item["files"]:
                raise SystemExit(f"Missing entry point in catalog files: {folder}")
            for filename in item["files"]:
                require(tree, f"{folder}/{filename}")
    return entries


def check_links(catalogs, docs, pinned):
    # Never fetch a URL supplied by a PR. Only resolve links against known snapshots.
    workflow_url = r'''https?://(?:raw\.githubusercontent\.com|github\.com)/usemont/workflows/[^\s"'<>`)]*'''
    target = rf"(?:{re.escape(REPO)}/(tree|blob)|{re.escape(RAW)})/([^/]+)/(.+)"
    urls = set(re.findall(workflow_url, docs))
    for url in sorted(urls - pinned):
        location, _, anchor = url.partition("#")
        match = re.fullmatch(target, location)
        if not match:
            raise SystemExit(f"Invalid workflow link: {url}")
        kind, ref, path = match.groups()
        if ref not in catalogs:
            raise SystemExit(f"Unsupported workflow revision: {url}")
        tree, entries = catalogs[ref]
        if kind == "tree":
            folder = path.rstrip("/")
            require(tree, folder, "tree")
            if folder.startswith("templates/kinetic/"):
                name = folder.rsplit("/", 1)[1]
                if entries.get(("templates", name), {}).get("path") != folder:
                    raise SystemExit(f"Missing or moved catalog template: {folder}")
            path = f"{folder}/README.md"
        require(tree, path)
        if anchor and path.endswith(".md"):
            headings = re.findall(r"^#+ (.+)$", read_blob(tree, path), re.MULTILINE)
            if anchor not in {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}:
                raise SystemExit(f"Missing heading: {url}")
        if path.startswith("assets/previews/recorder-"):
            recorder = re.fullmatch(r"assets/previews/recorder-([\w-]+)\.(gif|mp4)", path)
            if not recorder:
                raise SystemExit(f"Invalid recorder preview: {url}")
            name, fmt = recorder.groups()
            example = entries.get(("tools", name), {}).get("example", {})
            if example.get("previews", {}).get(fmt, {}).get("path") != path:
                raise SystemExit(f"Recorder preview differs from catalog: {url}")

    tree, entries = catalogs["main"]
    for path in re.findall(r'\$WORKFLOWS/([\w./-]+)', docs):
        require(tree, path)
    command = r"\bmont (?:--json )?(templates|tools|workflows) (?:show|create|preview) ([a-z0-9][\w-]*)"
    for key in re.findall(command, docs):
        if key not in entries:
            raise SystemExit(f"Unknown catalog command target: {' '.join(key)}")
    print(f"Checked {len(entries)} catalog entries and {len(urls)} workflow links")


def load_catalog(revision):
    snapshot = json.loads(fetch(f"{GIT}/trees/{revision}?recursive=1"))
    if snapshot["truncated"]:
        raise SystemExit("GitHub returned an incomplete workflows tree")
    print(f"usemont/workflows tree: {snapshot['sha']}")
    tree = {item["path"]: item for item in snapshot["tree"]}
    return tree, check_catalog(tree)


def main():
    # The trees API returns a tree SHA, not the commit SHA used in links.
    head = json.loads(fetch(f"{GIT}/ref/heads/main"))["object"]["sha"]
    live = load_catalog(head)
    catalogs = {"main": live, REVIEWED: live if head == REVIEWED else load_catalog(REVIEWED)}
    docs = {path: path.read_text() for path in [*Path().glob("*.md"), *Path("skills").rglob("*.md")]}
    pinned = check_pin(docs[Path("skills/mont-motion-design/SKILL.md")])
    check_links(catalogs, "\n".join(docs.values()), pinned)


if __name__ == "__main__":
    main()
