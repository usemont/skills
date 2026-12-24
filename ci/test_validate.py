import shlex
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ruamel.yaml.error import YAMLError

from validate import document, links, skill_body


class ValidationTests(unittest.TestCase):
    def test_ambiguous_skill_id(self):
        path = Path('skills/mont/SKILL.md')
        with self.assertRaises((YAMLError, ValueError)):
            skill_body(path, '---\nname: other\nname: mont\ndescription: Edit\nlicense: Apache-2.0\n---\nEdit')

    def test_malformed_examples(self):
        for example in (
            '```sh\nif true; then echo broken\n```',
            '```json\n{"width": 1, "width": 2}\n```',
            '```sh\nmont dispatch - <<\'JSON\'\n{"value": NaN}\nJSON\n```',
            '```bash\ncat <<JSON\n{}\n```',
            '```sh\necho unfinished',
        ):
            with self.subTest(example=example), self.assertRaises(ValueError):
                document(Path('example.md'), example)

    def test_shell_is_not_executed(self):
        with TemporaryDirectory() as tmp:
            marker = Path(tmp) / 'marker'
            document(Path('example.md'), f'```sh\necho "$(touch {shlex.quote(str(marker))})"\n```')
            self.assertFalse(marker.exists())

    def test_links_cannot_escape_or_use_headings_inside_code(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve() / 'checkout'
            root.mkdir()
            outside = root.parent / 'outside'
            outside.touch()
            (root / 'alias').symlink_to(outside)
            page = root / 'guide.md'
            page.touch()
            for url in ('%2e%2e/outside', 'alias', '#example'):
                with self.subTest(url=url), self.assertRaisesRegex(ValueError, 'local target'):
                    doc = document(page, f'[next]({url})\n\n```text\n# Example\n```')
                    links(root, {page: doc})


if __name__ == '__main__':
    unittest.main()
