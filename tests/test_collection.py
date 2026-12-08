"""Regression tests for the collection contract and ALP import."""
import copy
import hashlib
import tempfile
import unittest
from pathlib import Path

import yaml

from tools.collection import (
    LICENSE, CollectionError, discover, make_catalog, make_catalog_md,
    update_catalog, validate_alp, validate_body, validate_graph, validate_header,
)

HEADER = {
    'name': 'alpha-example',
    'description': 'Reviews an example source file.',
    'license': LICENSE,
    'allowed-tools': 'file_read',
    'metadata': {
        'category': 'engineering',
        'display-name': 'Example',
        'updated': '2026-12-08',
        'relations': '',
        'alp': {
            'version': '1.0.0',
            'author': 'Devsolux',
            'tags': ['engineering', 'git'],
            'required_capabilities': ['file:read'],
        },
    },
}

BODY = '# Example\n\nUse `file_read` for the supplied file.\n'


class CollectionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()

    def package(self, name='alpha-example', category='engineering', *, header=None, body=BODY):
        if header is None:
            header = copy.deepcopy(HEADER)
            header['name'] = name
            header['metadata']['category'] = category
        path = self.root / category / name / 'SKILL.md'
        path.parent.mkdir(parents=True, exist_ok=True)
        frontmatter = yaml.safe_dump(header, sort_keys=False)
        path.write_text(f'---\n{frontmatter}---\n\n{body}', encoding='utf-8')
        return path

    def test_native_discovery_import_and_resource_identity(self):
        package = self.package(body=BODY + '\n[Notes](references/notes.md#sample)\n').parent
        (package / 'references').mkdir()
        notes = (package / 'references' / 'notes.md')
        notes.write_text('# Sample\n', encoding='utf-8')
        skills = discover(self.root)
        self.assertEqual(validate_body(skills[0]), 1)
        self.assertEqual(validate_alp(self.root, skills, import_packages=True), 1)
        catalog = make_catalog(skills, validate_graph(skills))
        self.assertEqual(catalog['skills'][0]['path'], 'engineering/alpha-example/SKILL.md')
        self.assertEqual(catalog['integrity']['alpha-example']['resources'], {
            'references/notes.md': hashlib.sha256(notes.read_bytes()).hexdigest(),
        })
        self.assertIn('(engineering/alpha-example/SKILL.md)', make_catalog_md(skills))

    def test_catalog_update_is_deterministic_and_detects_resource_changes(self):
        resource = self.package().parent / 'assets' / 'sample.txt'
        resource.parent.mkdir()
        resource.write_text('First\n', encoding='utf-8')
        self.assertCountEqual(
            update_catalog(self.root, discover(self.root), 0, write=True),
            ['CATALOG.md', 'catalogs.json'],
        )
        self.assertEqual(update_catalog(self.root, discover(self.root), 0, write=False), [])
        resource.write_text('Second\n', encoding='utf-8')
        with self.assertRaisesRegex(CollectionError, 'Stale catalogs: catalogs.json'):
            update_catalog(self.root, discover(self.root), 0, write=False)

    def test_privileged_import_requires_confirmation(self):
        header = copy.deepcopy(HEADER)
        header['allowed-tools'] = 'shell_exec'
        header['metadata']['alp']['required_capabilities'] = ['code:execute']
        self.package(header=header, body='# Example\n\nUse `shell_exec` for permitted local work.\n')
        self.assertEqual(validate_alp(self.root, discover(self.root), import_packages=True), 1)

    def test_alp_tool_translation_is_a_validation_failure(self):
        self.package(body=BODY + '\nRead the result.\n')
        with self.assertRaisesRegex(CollectionError, 'translations=.*Read->file_read'):
            validate_alp(self.root, discover(self.root), import_packages=True)

    def test_rejects_misplaced_or_lowercase_entrypoints(self):
        self.package()
        examples = ('SKILL.md', 'tests/data/copy/SKILL.md', 'engineering/other/skill.md')
        for example in examples:
            with self.subTest(example=example):
                path = self.root / example
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
                with self.assertRaisesRegex(CollectionError, 'Misplaced skill entrypoint'):
                    discover(self.root)
                path.unlink()

    def test_rejects_symlink_before_following(self):
        package = self.package().parent
        (package / 'assets').mkdir()
        (package / 'assets' / 'link.txt').symlink_to(self.root / 'missing')
        with self.assertRaisesRegex(CollectionError, 'Symlink'):
            discover(self.root)

    def test_rejects_repeated_global_names(self):
        self.package()
        self.package(category='research')
        with self.assertRaisesRegex(CollectionError, 'Duplicate skill name'):
            discover(self.root)

    def test_rejects_bundled_names_and_overlong_tool_names(self):
        for name, message in (('code-lint', 'collides'), ('a' * 59, '58 ASCII')):
            with self.subTest(name=name):
                header = copy.deepcopy(HEADER)
                header['name'] = name
                with self.assertRaisesRegex(CollectionError, message):
                    validate_header(header, 'engineering', name, {'code-lint'})

    def test_rejects_noncanonical_header_and_capabilities(self):
        for key, value, message in (
            ('relations', 'another-skill', 'Unsupported frontmatter'),
            ('allowed-tools', 'file_glob', 'allowed-tools'),
            ('compatibility', 'x' * 501, 'compatibility'),
        ):
            with self.subTest(key=key):
                header = copy.deepcopy(HEADER)
                header[key] = value
                with self.assertRaisesRegex(ValueError, message):
                    validate_header(header, 'engineering', 'alpha-example', set())
        header = copy.deepcopy(HEADER)
        header['metadata']['alp']['required_capabilities'] = ['shell:execute']
        with self.assertRaisesRegex(CollectionError, 'Unknown ALP capability'):
            validate_header(header, 'engineering', 'alpha-example', set())

    def test_rejects_duplicate_yaml_keys(self):
        path = self.package()
        text = path.read_text().replace('name: alpha-example', 'name: alpha-example\nname: duplicate')
        path.write_text(text, encoding='utf-8')
        with self.assertRaisesRegex(CollectionError, 'duplicate YAML key'):
            discover(self.root)

    def test_rejects_missing_and_nonreciprocal_relations(self):
        header = copy.deepcopy(HEADER)
        header['metadata']['relations'] = 'beta-example'
        self.package(header=header)
        with self.assertRaisesRegex(CollectionError, 'unknown relation'):
            validate_graph(discover(self.root))
        self.package('beta-example')
        with self.assertRaisesRegex(CollectionError, 'reverse relation missing'):
            validate_graph(discover(self.root))

    def test_body_rejects_escaping_links_embedded_payloads_and_unknown_tools(self):
        for suffix, message in (
            ('[outside](../../README.md)', 'inside its package'),
            ('[missing](references/missing.md)', 'inside its package'),
            ('<!-- embedded-resource: {} -->', 'legacy content'),
            ('Use `unknown_tool`.', 'undeclared tools'),
            ('\n' * 501, 'exceeds 500 lines'),
        ):
            with self.subTest(message=message):
                self.package(body=BODY + '\n' + suffix + '\n')
                with self.assertRaisesRegex(CollectionError, message):
                    validate_body(discover(self.root)[0])


if __name__ == '__main__':
    unittest.main()
