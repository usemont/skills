"""Validate the checkout without running skill code or contacting linked sites."""

import json
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit

from github_slugger import GithubSlugger
from jschon import JSON, JSONSchema, create_catalog
from markdown_it import MarkdownIt
from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError


SKILLS = {
    'mont', 'mont-from-hyperframes', 'mont-from-remotion', 'mont-motion-design',
    'mont-product-launch', 'mont-recording', 'mont-video-review',
}
MARKDOWN = MarkdownIt('commonmark').enable('table')

# Snapshot of the published 1.0.0 schema at $id, omitting title/description annotations.
# Neither the schema nor its location should come from the manifest under test.
SCHEMA_URL = 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json'
create_catalog('2020-12')
PLUGIN = JSONSchema({
    '$schema': 'https://json-schema.org/draft/2020-12/schema',
    '$id': SCHEMA_URL,
    'type': 'object',
    'properties': {
        '$schema': {'const': SCHEMA_URL},
        'name': {
            'type': 'string', 'minLength': 1, 'maxLength': 64,
            'pattern': r'^(?!.*(?:--|\.\.))[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$',
        },
        'version': {'type': 'string'},
        'description': {'type': 'string'},
        'author': {
            'type': 'object',
            'properties': {key: {'type': 'string'} for key in ('name', 'email', 'url')},
            'additionalProperties': False,
        },
        'homepage': {'type': 'string'},
        'repository': {'type': 'string'},
        'license': {'type': 'string'},
        'keywords': {'type': 'array', 'items': {'type': 'string'}},
        'extensions': {'type': 'object', 'additionalProperties': {'type': 'object'}},
    },
    'required': ['$schema', 'name'],
    'additionalProperties': False,
})


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse_json(text):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            require(key not in obj, f'duplicate JSON key {key!r}')
            obj[key] = value
        return obj

    def invalid(value):
        raise ValueError(f'invalid JSON number {value}')

    return json.loads(text, object_pairs_hook=unique, parse_constant=invalid)


def manifests():
    plugin = parse_json(Path('plugin.json').read_text())
    result = PLUGIN.evaluate(JSON(plugin))
    if not result.valid:
        raise ValueError(f"plugin.json: {result.output('basic')['errors']}")
    require(plugin['name'] == 'mont' and plugin.get('description', '').strip(),
            'plugin.json: expected mont with a description')
    require(re.fullmatch(r'(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}', plugin.get('version', '')),
            'plugin.json: expected version X.Y.Z')
    require(plugin.get('license') == 'Apache-2.0', 'plugin.json: expected Apache-2.0')
    extension = plugin.get('extensions', {}).get('com.openai', {})
    require(extension.get('onboardingSkill') == './skills/mont/SKILL.md',
            'plugin.json: onboardingSkill must open the core mont skill')
    ui = extension.get('interface')
    require(isinstance(ui, dict), 'plugin.json: missing OpenAI interface')
    for key in ('displayName', 'category', 'shortDescription'):
        require(isinstance(ui.get(key), str) and ui[key].strip(), f'plugin.json: invalid {key}')
    for key in ('composerIcon', 'logo'):
        value = ui.get(key)
        require(isinstance(value, str) and value.startswith('./assets/')
                and '..' not in Path(value).parts and Path(value).is_file(),
                f'plugin.json: invalid {key} path {value!r}')
        with open(value, 'rb') as asset:
            require(asset.read(16) == b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR',
                    f'plugin.json: expected a PNG at {value}')

    market = parse_json(Path('.agents/plugins/marketplace.json').read_text())
    require(market == {
        'name': 'mont',
        'interface': {'displayName': ui['displayName']},
        'plugins': [{
            'name': plugin['name'],
            'source': {'source': 'local', 'path': './'},
            'policy': {'installation': 'AVAILABLE', 'authentication': 'ON_INSTALL'},
            'category': ui['category'],
        }],
    }, 'marketplace.json: expected one available local mont@mont from ./ matching plugin.json')

    # All clients discover the same skills/ directory by convention.
    shared = {key: plugin[key] for key in ('name', 'version', 'description', 'homepage',
                                          'repository', 'license', 'keywords')}
    owner = {'name': plugin['author']['name']}
    claude = parse_json(Path('.claude-plugin/plugin.json').read_text())
    require(claude == {**shared, 'author': plugin['author']},
            '.claude-plugin/plugin.json: expected matching metadata and default skill discovery')
    market = parse_json(Path('.claude-plugin/marketplace.json').read_text())
    require(market.get('name') == 'mont' and market.get('owner') == owner and market.get('plugins') == [
        {'name': 'mont', 'source': './', 'description': plugin['description']},
    ], '.claude-plugin/marketplace.json: expected mont@mont at the repository root')
    cursor = parse_json(Path('.cursor-plugin/plugin.json').read_text())
    require(cursor == {**shared, 'author': owner, 'displayName': ui['displayName'],
                       'logo': str(Path(ui['logo']))},
            '.cursor-plugin/plugin.json: expected matching metadata, logo and default skill discovery')


def skill_body(path, text):
    header = re.match(r'---\n(.*?)\n---(?:\n|$)', text, re.S)
    require(header, 'expected YAML frontmatter between --- lines')
    fields = YAML(typ='safe', pure=True).load(header[1])
    allowed = {'name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools'}
    require(isinstance(fields, dict) and fields.keys() <= allowed, 'invalid frontmatter fields')
    name = path.parent.name
    require(fields.get('name') == name and len(name) <= 64
            and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name),
            f'expected valid skill name matching {name!r}')
    require(fields.get('license') == 'Apache-2.0', 'expected Apache-2.0 license')
    for field, limit in [('description', 1024), ('compatibility', 500)]:
        if field == 'description' or field in fields:
            value = fields.get(field)
            require(isinstance(value, str) and value.strip() and len(value) <= limit,
                    f'{field} must have 1–{limit} characters')
    metadata = fields.get('metadata', {})
    require(isinstance(metadata, dict) and all(isinstance(k, str) and isinstance(v, str)
                                               for k, v in metadata.items()), 'invalid metadata')
    require(isinstance(fields.get('allowed-tools', ''), str), 'invalid allowed-tools')
    body = text[header.end():]
    require(body.strip(), 'missing instructions')
    return '\n' * header[0].count('\n') + body  # Preserve source line numbers.


def shell(text):
    # Parse stdin only. A missing heredoc terminator can warn but still exit zero.
    result = subprocess.run(['bash', '--noprofile', '--norc', '-n'], input=text, text=True,
                            env={'LC_ALL': 'C', 'PATH': os.environ['PATH']}, stderr=subprocess.PIPE)
    require(not result.returncode and not result.stderr, result.stderr.strip())
    for match in re.finditer(r'''<<[ \t]*(['"]?)JSON\1[ \t]*\n(.*?)^JSON$''', text, re.M | re.S):
        parse_json(match[2])


class HTMLLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.anchors = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ('href', 'src'):
                self.links.append(value)
            elif key == 'id' or (tag == 'a' and key == 'name'):
                self.anchors.add(value)


def document(path, text):
    if path.name == 'SKILL.md':
        text = skill_body(path, text)
    tokens = MARKDOWN.parse(text)
    html = HTMLLinks()
    slugs = GithubSlugger()
    for index, token in enumerate(tokens):
        if token.type == 'heading_open':
            title = ''.join(child.content for child in tokens[index + 1].children
                            if child.type in ('text', 'code_inline'))
            html.anchors.add(slugs.slug(title))
        elif token.type == 'html_block':
            html.feed(token.content)
        elif token.type == 'inline':
            for child in token.children:
                if child.type == 'html_inline':
                    html.feed(child.content)
                elif child.type == 'link_open':
                    html.links.append(child.attrGet('href'))
                elif child.type == 'image':
                    html.links.append(child.attrGet('src'))
                elif child.type == 'code_inline' and child.content.startswith('scripts/'):
                    html.links.append(child.content)
        elif token.type == 'fence':
            start, end = token.map
            require(end - start == len(token.content.splitlines()) + 2, f'line {start + 1}: unclosed fence')
            language = token.info.strip().partition(' ')[0].lower()
            try:
                if language in ('sh', 'bash', 'shell'):
                    shell(token.content)
                elif language == 'json':
                    parse_json(token.content)
                elif language in ('python', 'py'):
                    compile(token.content, str(path), 'exec')
            except ValueError as exc:
                raise ValueError(f'line {start + 1} ({language}): {exc}') from exc
    html.close()
    return html


def links(root, documents):
    for path, doc in documents.items():
        for url in doc.links:
            error = f'{path}: invalid or missing local target {url!r}'
            require(url, error)
            target = urlsplit(url)
            if target.scheme in ('http', 'https', 'mailto'):
                continue
            relative = unquote(target.path)
            require(not target.scheme and not target.netloc and not relative.startswith('/')
                    and '\\' not in relative, error)
            dest = (path.parent / relative).resolve() if relative else path
            require(dest.is_relative_to(root) and not dest.is_relative_to(root / '.git')
                    and dest.exists(), error)
            if target.fragment:
                require(dest in documents and unquote(target.fragment) in documents[dest].anchors, error)


def main():
    root = Path.cwd()
    files = [Path('plugin.json'), *Path('.').glob('*.md')]
    for directory in map(Path, ('skills', 'assets', '.agents', '.claude-plugin', '.cursor-plugin', 'ci')):
        files.append(directory)
        files.extend(directory.rglob('*'))
    documents = {}
    for path in sorted(files):
        require(not path.is_symlink(), f'{path}: cannot distribute symlinks')
        if not path.is_file():
            continue
        try:
            if path.suffix == '.md':
                documents[path.absolute()] = document(path, path.read_text())
            elif path.suffix == '.py':
                compile(path.read_bytes(), str(path), 'exec')
            elif path.suffix in ('.sh', '.bash'):
                shell(path.read_text())
        except (ValueError, YAMLError) as exc:
            raise ValueError(f'{path}: {exc}') from exc
    expected = {root / 'skills' / name / 'SKILL.md' for name in SKILLS}
    actual = {path for path in documents if path.name == 'SKILL.md'}
    require(actual == expected, f'missing or unexpected skill files: {sorted(actual ^ expected)}')
    require({p.name for p in Path('skills').iterdir() if p.is_dir()} == SKILLS,
            'each skills/ directory must contain a published SKILL.md')
    manifests()
    links(root, documents)
    print(f'Validated mont@mont, {len(actual)} skills, scripts, examples and local links.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc)) from exc
