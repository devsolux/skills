#!/usr/bin/env python3
"""Validate native ALP packages and generate their browsing catalogs."""
from __future__ import annotations

import argparse
import collections
import contextlib
import datetime
import hashlib
import html
import json
import logging
import os
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
from urllib.parse import unquote, urlsplit

try:
    import yaml
    from alp.skills.loader import load_skill_directory
    from alp.skills.parser import SPEC_FIELDS, SkillParser
except ImportError as error:
    raise SystemExit(
        'Use ALP_PYTHON to select an installed ALP Python environment '
        f'(could not import {error.name}).'
    ) from error

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')
COLOR = re.compile(r'#[0-9A-F]{6}\Z')
RESOURCE_DIRS = frozenset({'references', 'scripts', 'assets', 'templates'})
IGNORED_DIRS = frozenset({'tools', 'tests', 'dist', '__pycache__', '__MACOSX'})
ALP_FIELDS = frozenset({
    'version', 'author', 'tags', 'depends', 'required_capabilities',
    'user_invocable', 'disable_model_invocation', 'platforms', 'prerequisites',
})
LEGACY_BODY = re.compile(
    r'embedded-resource|id=["\']resource-[a-f0-9]{16}["\']|\.claude(?:/|\b)|CLAUDE\.md|'
    r'Claude Code|\$ARGUMENTS\b|\bTodoWrite\b|\bsubagent tool\b|collection\.sh\s+(?:materialize|reseal)',
    re.IGNORECASE,
)
LICENSE = 'MIT'


class CollectionError(ValueError):
    """Invalid skill package or stale catalog."""


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in result:
                raise CollectionError(f'Invalid or duplicate YAML key: {key!r}')
            result[key] = self.construct_object(value_node, deep=deep)
        return result


@dataclass(frozen=True)
class Skill:
    path: Path
    relative: str
    header: dict
    body: str
    raw: bytes
    resources: tuple[Path, ...]

    @property
    def name(self) -> str:
        return self.header['name']

    @property
    def category(self) -> str:
        return self.header['metadata']['category']


def vocabulary(filename: str) -> frozenset[str]:
    path = ROOT / 'tools' / filename
    return frozenset(
        line.strip() for line in path.read_text(encoding='utf-8').splitlines()
        if line.strip() and not line.lstrip().startswith('#')
    )


TOOLS = vocabulary('alp-tools.txt')
TAGS = vocabulary('alp-tags.txt')
TOOL_PREFIXES = tuple(tool[:-1] for tool in TOOLS if tool.endswith('*'))


def is_known_tool(tool: str) -> bool:
    if tool in TOOLS:
        return not tool.endswith('*')
    return (
        tool.startswith(TOOL_PREFIXES) and tool not in TOOL_PREFIXES
        and re.fullmatch(r'[a-z][a-z0-9_]*', tool) is not None
    )


def builtin_skill_names() -> set[str]:
    return {
        tomllib.loads(path.read_text(encoding='utf-8'))['skill']['name']
        for path in files('alp.skills').joinpath('data').iterdir()
        if path.name.endswith('.toml')
    }


def split_header(text: str) -> tuple[dict, str]:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0] != '---\n':
        raise CollectionError('Expected opening YAML delimiter')
    try:
        end = lines.index('---\n', 1)
    except ValueError as error:
        raise CollectionError('Expected closing YAML delimiter') from error
    header = yaml.load(''.join(lines[1:end]), Loader=UniqueLoader)
    if not isinstance(header, dict):
        raise CollectionError('Expected YAML mapping')
    return header, ''.join(lines[end + 1:])


def validate_header(header: dict, category: str, folder: str, builtin_names: set[str]) -> None:
    from alp.security.capabilities import Capability

    unknown = header.keys() - SPEC_FIELDS
    if unknown:
        raise CollectionError(f'Unsupported frontmatter fields: {sorted(unknown)}')
    manifest = SkillParser().parse_frontmatter(header)
    if manifest.name != folder or not SLUG.fullmatch(folder) or len(folder) > 58:
        raise CollectionError('Name must match its folder and use at most 58 ASCII slug characters')
    if manifest.name in builtin_names:
        raise CollectionError(f'Name collides with bundled ALP skill: {manifest.name}')
    if not manifest.description.strip():
        raise CollectionError('Description cannot be blank')
    if header.get('license') != LICENSE:
        raise CollectionError(f'Expected license {LICENSE}')

    metadata = header.get('metadata')
    if not isinstance(metadata, dict) or metadata.get('category') != category:
        raise CollectionError('metadata.category must match the category folder')
    for key in ('display-name', 'updated'):
        if not isinstance(metadata.get(key), str) or not metadata[key].strip():
            raise CollectionError(f'Expected nonempty metadata.{key}')
    if datetime.date.fromisoformat(metadata['updated']).isoformat() != metadata['updated']:
        raise CollectionError('metadata.updated must be an ISO calendar date')
    if 'color' in metadata and (
        not isinstance(metadata['color'], str) or not COLOR.fullmatch(metadata['color'])
    ):
        raise CollectionError('metadata.color must be uppercase #RRGGBB')
    if 'source-file' in metadata:
        raise CollectionError('Remove metadata.source-file')
    if 'vibe' in metadata and not isinstance(metadata['vibe'], str):
        raise CollectionError('metadata.vibe must be a string')
    relations(header)

    alp = metadata.get('alp')
    if not isinstance(alp, dict) or alp.keys() - ALP_FIELDS:
        raise CollectionError('Expected metadata.alp with supported configuration fields')
    for key in ('version', 'author'):
        if not isinstance(alp.get(key), str) or not alp[key].strip():
            raise CollectionError(f'Expected nonempty metadata.alp.{key}')
    tags = strings(alp.get('tags'), 'tags')
    if not 2 <= len(tags) <= 5 or set(tags) - TAGS:
        raise CollectionError('Use two to five unique tags from tools/alp-tags.txt')
    if set(strings(alp.get('required_capabilities'), 'required_capabilities')) - {cap.value for cap in Capability}:
        raise CollectionError('Unknown ALP capability')
    if 'depends' in alp:
        dependencies = strings(alp['depends'], 'depends')
        if any(not SLUG.fullmatch(name) for name in dependencies):
            raise CollectionError('Dependencies must be valid skill names')
    for flag in ('user_invocable', 'disable_model_invocation'):
        if flag in alp and type(alp[flag]) is not bool:
            raise CollectionError(f'{flag} must be a boolean')
    for field in ('platforms', 'prerequisites'):
        if field in alp:
            strings(alp[field], field)

    allowed = header.get('allowed-tools')
    if not isinstance(allowed, str):
        raise CollectionError('Expected a space-separated allowed-tools string')
    tools = allowed.split()
    if len(tools) != len(set(tools)) or any(not is_known_tool(tool) for tool in tools):
        raise CollectionError(f'Unknown or repeated allowed-tools entry: {allowed}')


def strings(value: object, field: str) -> list[str]:
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item or item != item.strip() for item in value
    ) or len(set(value)) != len(value):
        raise CollectionError(f'{field} must be a list of unique nonempty strings')
    return value


def relations(header: dict) -> list[str]:
    value = header['metadata'].get('relations', '')
    if not isinstance(value, str):
        raise CollectionError('Expected metadata.relations as a comma-separated string')
    names = value.split(', ') if value else []
    if names != sorted(set(names)) or any(
        name == header['name'] or not SLUG.fullmatch(name) for name in names
    ):
        raise CollectionError('Use sorted, unique relation names without self-links')
    return names


def check_tree(root: Path):
    # Check the whole source tree ALP crawls, including tools and fixtures.
    for directory, subdirs, filenames in os.walk(root, followlinks=False):
        path = Path(directory)
        if path == root and '.git' in subdirs:
            subdirs.remove('.git')
        for name in (*subdirs, *filenames):
            entry = path / name
            if entry.is_symlink():
                raise CollectionError(f'Symlink in collection: {entry.relative_to(root)}')
            if name.casefold() == 'skill.md':
                relative = entry.relative_to(root)
                if (
                    len(relative.parts) != 3 or name != 'SKILL.md' or name in subdirs
                    or relative.parts[0] in IGNORED_DIRS
                    or any(not SLUG.fullmatch(part) for part in relative.parts[:2])
                ):
                    raise CollectionError(f'Misplaced skill entrypoint: {relative}')
                yield entry


def finder_file(path: Path) -> bool:
    return path.name == '.DS_Store' or path.name.startswith('._')


def discover(root: Path) -> list[Skill]:
    if root.is_symlink() or not root.is_dir():
        raise CollectionError('Expected a real collection directory')
    entrypoints = set(check_tree(root))
    builtin_names = builtin_skill_names()
    names: set[str] = set()
    skills: list[Skill] = []
    for category in sorted(root.iterdir()):
        if not category.is_dir() or category.name.startswith('.') or category.name in IGNORED_DIRS:
            continue
        if not SLUG.fullmatch(category.name):
            raise CollectionError(f'Invalid category directory: {category.name}')
        for folder in sorted(category.iterdir()):
            if finder_file(folder):
                continue
            path = folder / 'SKILL.md'
            if path not in entrypoints:
                raise CollectionError(f'Expected a skill folder: {folder.relative_to(root)}')
            try:
                raw = path.read_bytes()
                text = raw.decode('utf-8')
                if '\r' in text or '\x00' in text or text.startswith('\ufeff') or not text.endswith('\n'):
                    raise CollectionError('Expected UTF-8 LF text with a final newline')
                header, body = split_header(text)
                validate_header(header, category.name, folder.name, builtin_names)
                if folder.name in names:
                    raise CollectionError(f'Duplicate skill name: {folder.name}')
                names.add(folder.name)
                resources = []
                for entry in sorted(folder.iterdir()):
                    if entry == path or finder_file(entry):
                        continue
                    if entry.name not in RESOURCE_DIRS or not entry.is_dir():
                        raise CollectionError(f'Unexpected package entry: {entry.name}')
                    resources.extend(
                        resource for resource in sorted(entry.rglob('*'))
                        if resource.is_file() and not finder_file(resource)
                    )
                skills.append(Skill(path, path.relative_to(root).as_posix(), header, body, raw, tuple(resources)))
            except (ValueError, yaml.YAMLError) as error:
                raise CollectionError(f'{path.relative_to(root)}: {error}') from error
    if not skills:
        raise CollectionError('No ALP skill packages found')
    return sorted(skills, key=lambda skill: skill.name)


def validate_graph(skills: list[Skill]) -> int:
    graph = {skill.name: set(relations(skill.header)) for skill in skills}
    for name, neighbors in graph.items():
        for neighbor in sorted(neighbors):
            if neighbor not in graph:
                raise CollectionError(f'{name}: unknown relation {neighbor}')
            if name not in graph[neighbor]:
                raise CollectionError(f'{name} -> {neighbor}: reverse relation missing')
    return sum(len(neighbors) for neighbors in graph.values()) // 2


def prose_lines(body: str) -> list[tuple[int, str]]:
    """Return non-fenced lines; reject unclosed fences. Do not lint embedded code as prose."""
    result = []
    fence = None
    opened = 0
    for number, line in enumerate(body.splitlines(), 1):
        candidate = re.sub(r'^(?: {0,3}> ?)+', '', line)
        match = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', candidate)
        if fence:
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence) and not match.group(2).strip():
                fence = None
            continue
        if match:
            fence, opened = match.group(1), number
            continue
        result.append((number, line))
    if fence:
        raise CollectionError(f'Unclosed Markdown fence opened at body line {opened}')
    return result


def destination_span(text: str, start: int) -> tuple[int, int] | None:
    while start < len(text) and text[start].isspace():
        start += 1
    if start >= len(text):
        return None
    if text[start] == '<':
        end = text.find('>', start + 1)
        return (start + 1, end) if end >= 0 else None
    left, depth = start, 0
    while start < len(text):
        c = text[start]
        if c == '\\' and start + 1 < len(text):
            start += 2
            continue
        if c.isspace():
            break
        if c == '(':
            depth += 1
        elif c == ')':
            if depth == 0:
                break
            depth -= 1
        start += 1
    return (left, start) if start > left else None


def markdown_links(body: str) -> list[str]:
    result = []
    for _, line in prose_lines(body):
        if line.startswith('    ') or line.startswith('\t'):
            continue
        # Mask inline code while keeping character positions stable.
        masked = re.sub(r'(`+)(.*?)\1', lambda m: ' ' * len(m.group(0)), line)
        starts = [m.end() for m in re.finditer(r'\]\(', masked)]
        starts += [m.end() for m in re.finditer(r'^ {0,3}\[(?!\^)[^\]\n]+\]:\s*', masked)]
        for start in starts:
            span = destination_span(masked, start)
            if span:
                url = html.unescape(re.sub(r'\\([()<>])', r'\1', masked[slice(*span)]))
                result.append(url)
    return result


def anchor_ids(body: str) -> set[str]:
    ids, duplicates = set(), collections.Counter()
    for _, line in prose_lines(body):
        for anchor in re.findall(r'<a\s+(?:id|name)=[\'"]([^\'"]+)[\'"]', line):
            if anchor in ids:
                raise CollectionError(f'Duplicate explicit anchor: {anchor}')
            ids.add(anchor)
        match = re.match(r'^ {0,3}#{1,6}\s+(.+?)(?:\s+#+)?$', line)
        if match:
            slug = re.sub(r'[^\w\- ]', '', match.group(1).strip().lower()).replace(' ', '-')
            suffix = duplicates[slug]
            duplicates[slug] += 1
            ids.add(slug + (f'-{suffix}' if suffix else ''))
    return ids


def validate_body(skill: Skill) -> int:
    body = skill.body
    if len(body.splitlines()) > 500:
        raise CollectionError(f'{skill.relative}: body exceeds 500 lines')
    if marker := LEGACY_BODY.search(body):
        raise CollectionError(f'{skill.relative}: legacy content {marker.group(0)!r}')
    prose = prose_lines(body)
    if not any(re.match(r'^#\s+\S', line) for _, line in prose):
        raise CollectionError(f'{skill.relative}: missing main Markdown heading')

    # Single inline identifiers with underscores denote tool calls. Other
    # inline literals can describe paths, shell commands, or data fields.
    declared = set(skill.header['allowed-tools'].split())
    used = {
        identifier for _, line in prose
        for identifier in re.findall(r'(?<!`)`([a-z][a-z0-9_]+)`(?!`)', line)
        if '_' in identifier or identifier in declared
    }
    if unknown := used - declared:
        raise CollectionError(f'{skill.relative}: unrecognized or undeclared tools {sorted(unknown)}')
    if unused := declared - used:
        raise CollectionError(f'{skill.relative}: allowed-tools missing from the workflow {sorted(unused)}')

    return validate_links(skill)


def validate_links(skill: Skill) -> int:
    targets = {skill.path, *skill.resources}
    documents = {skill.path: skill.body}
    documents.update(
        (path, path.read_text(encoding='utf-8')) for path in skill.resources if path.suffix == '.md'
    )
    anchors = {}
    count = 0
    for path, body in documents.items():
        for url in markdown_links(body):
            parsed = urlsplit(url)
            if parsed.scheme or parsed.netloc:
                continue
            relative = unquote(parsed.path)
            if relative.startswith(('/', '\\')):
                raise CollectionError(f'{path}: absolute local link {url}')
            target = (path.parent / relative).resolve() if relative else path
            if target not in targets:
                raise CollectionError(f'{path}: link must resolve inside its package: {url}')
            if parsed.fragment and target in documents:
                if target not in anchors:
                    anchors[target] = anchor_ids(documents[target])
                if unquote(parsed.fragment) not in anchors[target]:
                    raise CollectionError(f'{path}: missing link anchor: {url}')
            count += 1
    return count


def validate_alp(root: Path, skills: list[Skill], *, import_packages: bool) -> int:
    from alp.skills.dependency import validate_dependencies
    from alp.skills.importer import SkillImporter
    from alp.skills.security import TrustTier, has_dangerous_capabilities
    from alp.skills.sources.github import GitHubResolver
    from alp.skills.tool_translator import ToolTranslator

    loaded = {}
    by_name = {skill.name: skill for skill in skills}

    class WarningCollector(logging.Handler):
        def emit(self, record):
            warnings.append(f'{record.name}: {record.getMessage()}')

    warnings: list[str] = []
    logger = logging.getLogger('alp.skills')
    handler = WarningCollector(logging.WARNING)
    previous_level = logger.level
    logger.setLevel(logging.WARNING)
    logger.addHandler(handler)
    try:
        resolved = GitHubResolver(root, 'local').list_skills()
        expected = {(skill.name, skill.category, skill.path.parent) for skill in skills}
        actual = {(skill.name, skill.category, skill.path) for skill in resolved}
        if len(resolved) != len(skills) or actual != expected:
            raise CollectionError('ALP GitHub discovery differs from the collection catalog')
        for entry in resolved:
            manifest = load_skill_directory(entry.path)
            if manifest.name != entry.name or len(f'skill_{manifest.name}') > 64:
                raise CollectionError(f'{entry.path}: invalid ALP tool name')
            loaded[entry.name] = manifest

        known_dependencies = loaded.keys() | builtin_skill_names()
        for name, manifest in loaded.items():
            if missing := set(manifest.depends) - known_dependencies:
                raise CollectionError(f'{name}: dependency not found: {sorted(missing)}')
        validate_dependencies(loaded)

        if import_packages:
            from alp.agents.tool_catalog import CallToolTool, FindToolsTool
            from alp.connectors.agent_tools import ConnectorsSearchTool
            from alp.core.registry import ToolRegistry
            import alp.tools  # noqa: F401 — register built-ins

            hosted = {tool.tool_id for tool in (CallToolTool, FindToolsTool, ConnectorsSearchTool)}
            missing_tools = {
                name for name in TOOLS - hosted
                if not name.endswith('*') and not ToolRegistry.contains(name)
            }
            if missing_tools:
                raise CollectionError(f'Vocabulary contains unregistered ALP tools: {sorted(missing_tools)}')
            with tempfile.TemporaryDirectory(prefix='alp-skill-import-') as scratch:
                importer = SkillImporter(SkillParser(), ToolTranslator(), target_root=Path(scratch))
                for entry in resolved:
                    dangerous = has_dangerous_capabilities(loaded[entry.name])
                    result = importer.import_skill(entry, with_scripts=True)
                    if dangerous:
                        if result.success or not result.requires_confirmation or result.target_path.exists():
                            raise CollectionError(f'{entry.name}: ALP did not gate privileged installation')
                        result = importer.import_skill(entry, with_scripts=True, confirm_dangerous=True)
                    warnings_expected = (
                        len(result.warnings) == 1
                        and result.warnings[0].startswith('Installed with dangerous capabilities ')
                    ) if dangerous else not result.warnings
                    if (
                        not result.success or result.skipped or not warnings_expected or result.translated_tools
                        or result.untranslated_tools or result.trust_tier != TrustTier.UNREVIEWED
                        or result.dangerous_capabilities != dangerous
                    ):
                        raise CollectionError(
                            f'{entry.name}: ALP importer reported {result.warnings}, '
                            f'translations={result.translated_tools}, missing={result.untranslated_tools}'
                        )
                    installed = load_skill_directory(result.target_path)
                    if installed.markdown_content.strip() != loaded[entry.name].markdown_content.strip():
                        raise CollectionError(f'{entry.name}: ALP import changed its instructions')
                    if installed.metadata['alp'].get('source') != 'github':
                        raise CollectionError(f'{entry.name}: missing installed GitHub provenance')
                    for resource in by_name[entry.name].resources:
                        relative = resource.relative_to(entry.path)
                        if (result.target_path / relative).read_bytes() != resource.read_bytes():
                            raise CollectionError(f'{entry.name}: ALP import changed resource {relative}')
        if warnings:
            raise CollectionError('\n'.join(warnings))
    finally:
        logger.removeHandler(handler)
        logger.setLevel(previous_level)
    return len(resolved)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def make_catalog(skills: list[Skill], edges: int) -> dict:
    counts = collections.Counter(skill.category for skill in skills)
    return {
        '$schema': './catalogs.schema.json',
        'schema-version': 2,
        'format': 'alp-skill-packages',
        'updated': max(skill.header['metadata']['updated'] for skill in skills),
        'skill-count': len(skills),
        'category-count': len(counts),
        'relation-pair-count': edges,
        'categories': [{'name': category, 'count': count} for category, count in sorted(counts.items())],
        'skills': [{'path': skill.relative, **skill.header} for skill in skills],
        'integrity': {
            skill.name: {
                'sha256': sha256(skill.raw),
                'bytes': len(skill.raw),
                'resources': {
                    resource.relative_to(skill.path.parent).as_posix(): sha256(resource.read_bytes())
                    for resource in skill.resources
                },
            } for skill in skills
        },
    }


def make_catalog_md(skills: list[Skill]) -> str:
    grouped = collections.defaultdict(list)
    for skill in skills:
        grouped[skill.category].append(skill)
    lines = [
        '# ALP skills', '',
        f'{len(skills)} skills across {len(grouped)} categories.', '',
        'Generated from the skill packages by `./collection.sh update`.', '',
        '| Category | Skills |', '|---|---:|',
    ]
    for category, entries in sorted(grouped.items()):
        lines.append(f'| [{category}](#{category}) | {len(entries)} |')
    for category, entries in sorted(grouped.items()):
        lines += ['', f'## {category}', '', '| Skill | Description | Relations |', '|---|---|---:|']
        for skill in entries:
            description = skill.header['description'].replace('|', '\\|')
            lines.append(f'| [{skill.name}]({skill.relative}) | {description} | {len(relations(skill.header))} |')
    return '\n'.join(lines) + '\n'


def dump_json(value: dict) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n'


def atomic_write(path: Path, text: str) -> None:
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='\n',
                                     dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        temporary.write_text(text, encoding='utf-8')
        temporary.chmod(0o644)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def update_catalog(root: Path, skills: list[Skill], edges: int, *, write: bool) -> list[str]:
    outputs = {
        'catalogs.json': dump_json(make_catalog(skills, edges)),
        'CATALOG.md': make_catalog_md(skills),
    }
    stale = []
    for name, content in outputs.items():
        path = root / name
        if not path.exists() or path.read_bytes() != content.encode('utf-8'):
            stale.append(name)
            if write:
                atomic_write(path, content)
    if stale and not write:
        raise CollectionError(f'Stale catalogs: {", ".join(stale)}. Run ./collection.sh update.')
    return stale


def syntax_checks(root: Path, skills: list[Skill]) -> dict:
    paths = [root / 'collection.sh', root / 'tools/collection.py', root / 'catalogs.schema.json']
    paths.extend(sorted((root / 'tests').glob('test_*.py')))
    paths.extend(resource for skill in skills for resource in skill.resources)
    counts = collections.Counter()
    for path in paths:
        if path.suffix not in ('.py', '.json', '.sh'):
            continue
        try:
            if path.suffix == '.sh':
                subprocess.run(['bash', '-n', str(path)], check=True)
            elif path.suffix == '.py':
                compile(path.read_bytes(), str(path), 'exec')
            else:
                json.loads(path.read_text(encoding='utf-8'))
        except (ValueError, SyntaxError, subprocess.CalledProcessError) as error:
            raise CollectionError(f'{path.relative_to(root)}: {error}') from error
        counts[path.suffix[1:]] += 1
    return dict(counts)


def run_tests(root: Path) -> int:
    sys.path.insert(0, str(root))
    try:
        suite = unittest.defaultTestLoader.discover(str(root / 'tests'))
        result = unittest.TextTestRunner().run(suite)
    finally:
        sys.path.pop(0)
    if not result.wasSuccessful():
        raise CollectionError(f'Tests failed: {len(result.failures)} failures, {len(result.errors)} errors')
    return result.testsRun


@contextlib.contextmanager
def isolated_home():
    previous = os.environ.get('ALP_HOME')
    with tempfile.TemporaryDirectory(prefix='alp-collection-check-') as home:
        os.environ['ALP_HOME'] = home
        try:
            yield
        finally:
            if previous is None:
                os.environ.pop('ALP_HOME', None)
            else:
                os.environ['ALP_HOME'] = previous


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('command', nargs='?', default='check', choices=('check', 'syntax', 'lint', 'update', 'test'))
    parser.add_argument('--report', type=Path, help='Write a JSON validation report')
    args = parser.parse_args(argv)
    try:
        if args.root.is_symlink():
            raise CollectionError('Expected a real collection directory')
        root = args.root.resolve()
        with isolated_home():
            skills = discover(root)
            edges = validate_graph(skills)
            checks = {}
            if args.command in ('check', 'lint', 'update'):
                checks['local-links'] = sum(validate_body(skill) for skill in skills)
                checks['alp-skills'] = validate_alp(root, skills, import_packages=args.command == 'check')
            if args.command in ('check', 'syntax'):
                checks['syntax'] = syntax_checks(root, skills)
            if args.command in ('check', 'test'):
                checks['tests'] = run_tests(root)
            if args.command in ('check', 'update'):
                checks['updated-catalogs'] = update_catalog(root, skills, edges, write=args.command == 'update')

        category_count = len({skill.category for skill in skills})
        print(f'[OK] {args.command}: {len(skills)} skills, {category_count} categories, {edges} relation pairs.')
        if args.report:
            atomic_write(args.report.absolute(), dump_json({
                'status': 'passed',
                'command': args.command,
                'skill-count': len(skills),
                'category-count': category_count,
                'relation-pair-count': edges,
                'resource-count': sum(len(skill.resources) for skill in skills),
                'checks': checks,
            }))
        return 0
    except (ValueError, yaml.YAMLError, OSError, subprocess.SubprocessError) as error:
        print(f'[FAIL] {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
