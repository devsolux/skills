#!/usr/bin/env python3
"""Offline maintenance for a single-file Markdown skill collection.

Only the standard library is required. Skill payloads are never executed.
Frontmatter deliberately uses a strict, JSON-quoted YAML subset rather than
silently accepting duplicate keys, YAML tags, aliases or implicit data types.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import html
import json
import os
import platform
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
TOP_KEYS = ('name', 'description', 'relations', 'metadata')
META_KEYS = ('category', 'display-name', 'source-file', 'updated', 'color', 'vibe')
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')
COLOR = re.compile(r'#[0-9A-F]{6}\Z')
RESOURCE_START = '<!-- embedded-resource: '
RESOURCE_END = ' -->'
IGNORED_DIRS = {'tools', 'tests', 'dist', '__pycache__', '__MACOSX'}
COLLECTION_VERSION = '1.0.0'
BUILDER = 'collection.py ' + COLLECTION_VERSION
UPSTREAM_REPOSITORY = 'devsolux/skills'
DB_APPLICATION_ID = 0x41534B53  # 'ASKS'
DB_USER_VERSION = 1
DB_MIN_SQLITE = (3, 37, 0)  # STRICT tables; VACUUM INTO needs 3.27
DB_SCHEMA = Path(__file__).resolve().parent / 'schema.sql'
RESOURCE_PLACEHOLDER = '[Inert resource payload: {path}; read with view="resource". Not executed.]'


class CollectionError(ValueError):
    """A deterministic format, integrity or safety failure."""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise CollectionError(f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def load_json(text: str) -> object:
    def invalid_constant(value: str) -> None:
        raise CollectionError(f'Non-finite JSON constant: {value}')
    return json.loads(text, object_pairs_hook=unique_object, parse_constant=invalid_constant)


def dump_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n'


def json_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def safe_relative(value: str) -> PurePosixPath:
    if not isinstance(value, str) or not value or '\\' in value or ':' in value:
        raise CollectionError(f'Unsafe relative path: {value!r}')
    if any(ord(c) < 32 for c in value):
        raise CollectionError('Control character in relative path')
    path = PurePosixPath(value)
    if path.is_absolute() or any(p in ('', '.', '..') for p in value.split('/')):
        raise CollectionError(f'Unsafe relative path: {value!r}')
    return path


def no_symlinks(root: Path, path: Path) -> None:
    if root.is_symlink():
        raise CollectionError(f'Symlink collection root: {root}')
    try:
        relative = path.relative_to(root)
    except ValueError as error:
        raise CollectionError(f'Path outside root: {path}') from error
    current = root
    for part in relative.parts:
        current /= part
        if current.is_symlink():
            raise CollectionError(f'Symlink is not allowed: {current}')


def parse_scalar(raw: str, key: str) -> str:
    if key == 'name' and SLUG.fullmatch(raw):
        return raw
    if not raw.startswith('"'):
        raise CollectionError(f'{key}: use a JSON-style double-quoted string')
    try:
        value = load_json(raw)
    except (ValueError, json.JSONDecodeError) as error:
        raise CollectionError(f'{key}: invalid quoted string: {error}') from error
    if not isinstance(value, str):
        raise CollectionError(f'{key}: expected a string')
    if any(ord(c) < 32 for c in value):
        raise CollectionError(f'{key}: control characters are not permitted')
    return value


def split_header(text: str) -> tuple[dict, str]:
    if not text.startswith('---\n'):
        raise CollectionError('Missing frontmatter opening delimiter; use UTF-8 and LF')
    end = text.find('\n---\n', 4)
    if end < 0:
        raise CollectionError('Missing frontmatter closing delimiter')
    data: dict = {}
    nested = False
    for line in text[4:end].splitlines():
        if line == 'metadata:':
            if 'metadata' in data:
                raise CollectionError('Duplicate metadata key')
            data['metadata'] = {}
            nested = True
            continue
        match = re.fullmatch(r'(  )?([a-z][a-z-]*): (.+)', line)
        if not match:
            raise CollectionError(f'Invalid frontmatter line: {line[:100]!r}')
        indent, key, raw = match.groups()
        if indent:
            if not nested:
                raise CollectionError('Indented field outside metadata')
            target = data['metadata']
            allowed = META_KEYS
        else:
            if nested:
                raise CollectionError('Top-level fields must precede metadata')
            target, allowed = data, TOP_KEYS[:-1]
        if key not in allowed or key in target:
            raise CollectionError(f'Unknown or duplicate frontmatter field: {key}')
        target[key] = parse_scalar(raw, key)
    if tuple(data) != TOP_KEYS or tuple(data.get('metadata', {})) != META_KEYS:
        raise CollectionError('Frontmatter keys/order must exactly match the documented header')
    return data, text[end + 5:]


def render_header(data: dict) -> str:
    lines = ['---', 'name: ' + data['name']]
    lines += [key + ': ' + json_string(data[key]) for key in ('description', 'relations')]
    lines += ['metadata:']
    lines += ['  ' + key + ': ' + json_string(data['metadata'][key]) for key in META_KEYS]
    return '\n'.join(lines + ['---', ''])


def relations(data: dict) -> list[str]:
    raw = data['relations']
    if not raw:
        return []
    items = raw.split(', ')
    if any(not SLUG.fullmatch(item) or len(item) > 64 for item in items):
        raise CollectionError(f"{data['name']}: relations must be comma-space-separated skill IDs")
    if items != sorted(set(items)):
        raise CollectionError(f"{data['name']}: relations must be sorted and unique")
    if data['name'] in items:
        raise CollectionError(f"{data['name']}: self-relation is forbidden")
    return items


def validate_header(data: dict, relative: str) -> None:
    name, meta = data['name'], data['metadata']
    if not SLUG.fullmatch(name) or len(name) > 64:
        raise CollectionError(f'Invalid skill name: {name!r}')
    category = meta['category']
    if not SLUG.fullmatch(category) or category == 'skills':
        raise CollectionError(f'Invalid category: {category!r}')
    if not name.startswith(category + '-'):
        raise CollectionError(f'{name}: missing exact category prefix')
    expected = f'{category}/{name}.md'
    if relative != expected or meta['source-file'] != expected:
        raise CollectionError(f'{name}: file and metadata.source-file must be {expected}')
    if not 1 <= len(data['description'].strip()) <= 1024:
        raise CollectionError(f'{name}: description must have 1–1024 characters')
    for field in ('display-name', 'vibe'):
        if not meta[field].strip():
            raise CollectionError(f'{name}: metadata.{field} is required')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', meta['updated']):
        raise CollectionError(f'{name}: updated must be YYYY-MM-DD')
    try:
        dt.date.fromisoformat(meta['updated'])
    except ValueError as error:
        raise CollectionError(f'{name}: invalid updated date') from error
    if not COLOR.fullmatch(meta['color']):
        raise CollectionError(f'{name}: color must be uppercase #RRGGBB')
    relations(data)


@dataclass(frozen=True)
class Resource:
    path: str
    text: str
    digest: str

    @property
    def data(self) -> bytes:
        return self.text.encode('utf-8')


def resource_anchor(path: str) -> str:
    return 'resource-' + sha256(path.encode('utf-8'))[:16]


def render_resource(path: str, text: str) -> str:
    safe_relative(path)
    data = text.encode('utf-8')
    fence = '`' * max(4, 1 + max((len(x) for x in re.findall(r'`+', text)), default=0))
    language = {'.md': 'markdown', '.py': 'python', '.json': 'json', '.sh': 'bash',
                '.yaml': 'yaml', '.yml': 'yaml', '.js': 'javascript', '.tex': 'latex',
                '.csv': 'csv', '.bib': 'bibtex', '.fasta': 'text'}.get(PurePosixPath(path).suffix, 'text')
    meta = {'path': path, 'encoding': 'utf-8', 'bytes': len(data), 'sha256': sha256(data)}
    return (f'<a id="{resource_anchor(path)}"></a>\n\n### `{path}`\n\n'
            + RESOURCE_START + json.dumps(meta, ensure_ascii=False, separators=(',', ':')) + RESOURCE_END
            + '\n' + fence + language + '\n' + text + '\n' + fence + '\n')


def resources(body: str) -> list[Resource]:
    found, seen = [], set()
    lines = body.splitlines(keepends=True)
    i = 0
    while i < len(lines):
        line = lines[i].rstrip('\n')
        if not line.startswith(RESOURCE_START):
            i += 1
            continue
        if not line.endswith(RESOURCE_END):
            raise CollectionError('Unclosed embedded resource metadata')
        meta = load_json(line[len(RESOURCE_START):-len(RESOURCE_END)])
        if not isinstance(meta, dict) or set(meta) != {'path','encoding','bytes','sha256'}:
            raise CollectionError('Invalid embedded resource metadata')
        path = meta['path']
        safe_relative(path)
        if path.casefold() in seen:
            raise CollectionError(f'Duplicate embedded resource path: {path}')
        seen.add(path.casefold())
        if meta['encoding'] != 'utf-8' or type(meta['bytes']) is not int or meta['bytes'] < 0:
            raise CollectionError(f'{path}: invalid resource encoding/length')
        i += 1
        if i >= len(lines):
            raise CollectionError(f'{path}: missing resource fence')
        match = re.fullmatch(r'(`{4,})[a-z0-9-]*\n', lines[i])
        if not match:
            raise CollectionError(f'{path}: expected a 4+-backtick fenced resource')
        fence = match.group(1)
        i += 1
        start = i
        while i < len(lines) and lines[i].rstrip('\n') != fence:
            i += 1
        if i == len(lines):
            raise CollectionError(f'{path}: unclosed resource fence')
        payload = ''.join(lines[start:i])
        if not payload.endswith('\n'):
            raise CollectionError(f'{path}: missing framing newline')
        payload = payload[:-1]
        raw = payload.encode('utf-8')
        if len(raw) != meta['bytes'] or sha256(raw) != meta['sha256']:
            raise CollectionError(f'{path}: embedded resource size/checksum mismatch; use reseal after a reviewed edit')
        found.append(Resource(path, payload, meta['sha256']))
        i += 1
    return found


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


@dataclass
class Skill:
    path: Path
    relative: str
    header: dict
    body: str
    raw: bytes
    payloads: list[Resource]


def discover(root: Path) -> list[Skill]:
    if not root.is_dir() or root.is_symlink():
        raise CollectionError('Collection root must be a real directory')
    for child in root.iterdir():
        if child.is_symlink():
            raise CollectionError(f'Symlink at collection root: {child.name}')
    if (root / 'skills').exists():
        raise CollectionError('A skills/ directory is forbidden in this single-file collection')
    skills, names = [], set()
    for directory in sorted(root.iterdir()):
        if not directory.is_dir() or directory.name.startswith('.') or directory.name in IGNORED_DIRS:
            continue
        if not SLUG.fullmatch(directory.name):
            raise CollectionError(f'Invalid category directory: {directory.name}')
        files = list(sorted(directory.iterdir()))
        if not files:
            raise CollectionError(f'Empty category: {directory.name}')
        for path in files:
            no_symlinks(root, path)
            if path.name == '.DS_Store' or path.name.startswith('._'):
                continue  # Finder/AppleDouble metadata is not a skill.
            if not path.is_file() or path.suffix != '.md':
                raise CollectionError(f'Categories may contain only direct .md skill files: {path}')
            raw = path.read_bytes()
            text = raw.decode('utf-8')
            if '\r' in text or '\x00' in text or text.startswith('\ufeff'):
                raise CollectionError(f'{path.name}: expected UTF-8 LF text without BOM/NUL')
            header, body = split_header(text)
            relative = path.relative_to(root).as_posix()
            validate_header(header, relative)
            name = header['name']
            if name.casefold() in names:
                raise CollectionError(f'Duplicate skill ID: {name}')
            names.add(name.casefold())
            skills.append(Skill(path, relative, header, body, raw, resources(body)))
    if not skills:
        raise CollectionError('No skills found')
    return sorted(skills, key=lambda s: s.header['name'])


def validate_graph(skills: list[Skill]) -> int:
    graph = {s.header['name']: set(relations(s.header)) for s in skills}
    for name, neighbors in graph.items():
        for neighbor in neighbors:
            if neighbor not in graph:
                raise CollectionError(f'{name}: unknown relation {neighbor}')
            if name not in graph[neighbor]:
                raise CollectionError(f'{name} -> {neighbor}: reverse relation missing')
    return sum(len(v) for v in graph.values()) // 2


def validate_links(root: Path, skills: list[Skill]) -> int:
    documents = {s.path: s.body for s in skills}
    anchors = {p: anchor_ids(body) for p, body in documents.items()}
    resolved_root = root.resolve()  # macOS temporary roots live under the /var -> /private/var symlink
    count = 0
    for skill in skills:
        for url in markdown_links(skill.body):
            parsed = urlsplit(url)
            if parsed.scheme or parsed.netloc:
                continue
            if parsed.path.startswith('/'):
                raise CollectionError(f'{skill.relative}: absolute local Markdown link {url}')
            if not parsed.path:
                target = skill.path
            else:
                target = (skill.path.parent / unquote(parsed.path)).resolve()
                if not target.is_relative_to(resolved_root):
                    raise CollectionError(f'{skill.relative}: local link escapes collection: {url}')
                no_symlinks(resolved_root, target)
                if not target.is_file():
                    raise CollectionError(f'{skill.relative}: broken local link: {url}')
            if parsed.fragment and target in anchors and unquote(parsed.fragment) not in anchors[target]:
                raise CollectionError(f'{skill.relative}: missing anchor: {url}')
            count += 1
    return count


def lint(skills: list[Skill]) -> None:
    for skill in skills:
        text = skill.raw.decode('utf-8')
        if not text.endswith('\n'):
            raise CollectionError(f'{skill.relative}: missing final newline')
        if not text.startswith(render_header(skill.header)):
            raise CollectionError(f'{skill.relative}: noncanonical header formatting')
        if not any(re.match(r'^#\s+\S', line) for _, line in prose_lines(skill.body)):
            raise CollectionError(f'{skill.relative}: missing main Markdown heading')
        if re.search(r'(?im)^\s*skill-author\s*:', text):
            raise CollectionError(f'{skill.relative}: skill-author fields are not allowed in skills')
        if re.search(r'(?im)^## Citing Scientific Agent Skills\s*$', text):
            raise CollectionError(f'{skill.relative}: collection attribution blocks are not allowed in skills')
        for line_no, line in prose_lines(skill.body):
            trailing = len(line) - len(line.rstrip(' \t'))
            if trailing and not (trailing == 2 and line.endswith('  ') and line.strip()):
                raise CollectionError(f'{skill.relative}:{line_no}: trailing whitespace (two-space hard breaks are allowed)')


def make_catalog(skills: list[Skill]) -> dict:
    counts = collections.Counter(s.header['metadata']['category'] for s in skills)
    return {
        '$schema': './catalogs.schema.json',
        'schema-version': 1,
        'format': 'single-file-agent-skills',
        'updated': max(s.header['metadata']['updated'] for s in skills),
        'skill-count': len(skills),
        'category-count': len(counts),
        'relation-pair-count': validate_graph(skills),
        'categories': [{'name': c, 'prefix': c + '-', 'count': counts[c]} for c in sorted(counts)],
        'skills': [s.header for s in skills],
        'integrity': {s.header['name']: {'sha256':sha256(s.raw), 'bytes':len(s.raw),
                         'embedded-resource-count':len(s.payloads)} for s in skills},
    }


def make_catalog_md(skills: list[Skill]) -> str:
    categories = collections.Counter(s.header['metadata']['category'] for s in skills)
    lines = ['# Agents Skills', '',
             f'{len(skills)} single-file skills · {len(categories)} categories.', '',
             'Generated from the skill headers. Edit the category Markdown files, then run `./collection.sh update`.', '',
             '| Category | Prefix | Skills |', '|---|---|---:|']
    for category in sorted(categories):
        lines.append(f'| [{category}](#{category}) | `{category}-` | {categories[category]} |')
    for category in sorted(categories):
        lines += ['', '## ' + category, '', '| Skill | Description | Relations |', '|---|---|---:|']
        for skill in skills:
            if skill.header['metadata']['category'] != category:
                continue
            desc = skill.header['description'].replace('|', '\\|')
            lines.append(f'| [{skill.header["name"]}]({skill.relative}) | {desc} | {len(relations(skill.header))} |')
    return '\n'.join(lines) + '\n'


def atomic_write(path: Path, text: str) -> None:
    if path.is_symlink():
        raise CollectionError(f'Refusing to replace symlink: {path}')
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',newline='\n',
                                         dir=path.parent,delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        temporary.chmod(0o644)
        os.replace(temporary,path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def update_catalog(root: Path, skills: list[Skill], write: bool) -> list[str]:
    outputs = {'catalogs.json':dump_json(make_catalog(skills)), 'CATALOG.md':make_catalog_md(skills)}
    changed = []
    for name, expected in outputs.items():
        target = root / name
        no_symlinks(root, target)
        if not target.exists() or target.read_bytes() != expected.encode('utf-8'):
            changed.append(name)
    if changed and not write:
        raise CollectionError('Stale/missing generated files: ' + ', '.join(changed) + '; run ./collection.sh update')
    if write:
        for name in changed:
            atomic_write(root / name,outputs[name])
    return changed


def syntax_checks(root: Path, skills: list[Skill]) -> dict:
    counts = {'tool-python':0,'tool-shell':0,'root-json':0,
              'embedded-python':0,'embedded-json':0,'embedded-shell':0}
    for folder in ('tools', 'tests'):
        for path in sorted((root/folder).glob('*.py')):
            no_symlinks(root,path)
            compile(path.read_text(encoding='utf-8'),str(path),'exec',dont_inherit=True)
            counts['tool-python'] += 1
    bash = shutil.which('bash')
    if not bash:
        raise CollectionError('bash is required for non-executing shell syntax checks')
    for script in sorted(root.glob('*.sh')):
        no_symlinks(root,script)
        subprocess.run([bash,'-n',str(script)],check=True,capture_output=True,text=True)
        counts['tool-shell'] += 1
    for path in sorted(root.glob('*.json')):
        no_symlinks(root,path)
        load_json(path.read_text(encoding='utf-8'))
        counts['root-json'] += 1
    for skill in skills:
        for resource in skill.payloads:
            label = skill.header['name'] + ':' + resource.path
            suffix = PurePosixPath(resource.path).suffix
            if suffix == '.py':
                compile(resource.text,label,'exec',dont_inherit=True)
                counts['embedded-python'] += 1
            elif suffix == '.json':
                try:
                    load_json(resource.text)
                except ValueError as error:
                    raise CollectionError(f'{label}: {error}') from error
                counts['embedded-json'] += 1
            elif suffix == '.sh':
                result = subprocess.run([bash,'-n'],input=resource.text,capture_output=True,text=True)
                if result.returncode:
                    raise CollectionError(f'{label}: {result.stderr.strip()}')
                counts['embedded-shell'] += 1
    return counts


def shell_lint(root: Path) -> dict:
    shellcheck = shutil.which('shellcheck')
    if shellcheck is None:
        return {'status':'not-installed','note':'Built-in structural lint and bash -n still run; ShellCheck is optional.'}
    scripts = [str(path) for path in sorted(root.glob('*.sh'))]
    result = subprocess.run([shellcheck,'--shell=bash',*scripts],capture_output=True,text=True)
    if result.returncode:
        raise CollectionError('ShellCheck failed:\n' + result.stdout + result.stderr)
    return {'status':'passed','scripts':len(scripts)}


def materialize(root: Path, skill: Skill, output: Path) -> dict:
    """Restore resources to a new external directory, without executing or installing anything."""
    output = output.expanduser()
    if output.is_symlink() or output.exists():
        raise CollectionError('Materialization destination must not exist')
    if not output.parent.is_dir():
        raise CollectionError('Materialization parent must already exist')
    output = output.parent.resolve() / output.name
    if output.is_relative_to(root.resolve()):
        raise CollectionError('Materialize outside the collection; canonical skills stay single-file')
    files = {r.path:r.text for r in skill.payloads}
    name = skill.header['name']
    if not files:
        raise CollectionError(f'{name} has no embedded runtime resources')
    seen = set()
    for path in files:
        safe_relative(path)
        if path.casefold() in seen:
            raise CollectionError(f'Case-insensitive output collision: {path}')
        seen.add(path.casefold())
    # Create the destination exclusively; never overwrite an existing file/dir.
    # On failure only remove the directory created by this invocation.
    output.mkdir(mode=0o700,exist_ok=False)
    try:
        for path,text in sorted(files.items()):
            target = output.joinpath(*safe_relative(path).parts)
            target.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
            with target.open('x',encoding='utf-8',newline='\n') as handle:
                handle.write(text)
            target.chmod(0o600)
    except BaseException:
        shutil.rmtree(output)
        raise
    return {'skill':name,'output':str(output),'files':len(files),'executed':False}


def reseal(root: Path, name: str) -> int:
    """Update embedded hashes after an explicit, reviewed resource edit; no content rewrite."""
    path_matches = list(root.glob(f'*/{name}.md'))
    if len(path_matches) != 1:
        raise CollectionError('Unknown or ambiguous skill for reseal')
    path = path_matches[0]
    no_symlinks(root,path)
    text = path.read_bytes().decode('utf-8')
    if '\r' in text or '\x00' in text:
        raise CollectionError('Reseal requires UTF-8 LF content without NUL; fix the encoding explicitly')
    header, body = split_header(text)
    validate_header(header,path.relative_to(root).as_posix())
    pattern = re.compile(r'(?m)^<!-- embedded-resource: (.+) -->\n(`{4,})[a-z0-9-]*\n')
    replacements = []
    for match in pattern.finditer(body):
        meta = load_json(match.group(1))
        safe_relative(meta['path'])
        closing = re.search(r'(?m)^' + re.escape(match.group(2)) + r'\n',body[match.end():])
        if closing is None:
            raise CollectionError('Unclosed resource fence; repair syntax before resealing')
        payload = body[match.end():match.end()+closing.start()]
        if not payload.endswith('\n'):
            raise CollectionError('Missing resource framing newline')
        raw = payload[:-1].encode('utf-8')
        meta['bytes'],meta['sha256'] = len(raw),sha256(raw)
        replacement = json.dumps(meta,ensure_ascii=False,separators=(',',':'))
        if replacement != match.group(1):
            replacements.append((match.start(1),match.end(1),replacement))
    for start,end,replacement in reversed(replacements):
        body = body[:start]+replacement+body[end:]
    resources(body)
    if replacements:
        header['metadata']['updated'] = dt.date.today().isoformat()
        atomic_write(path,render_header(header)+body)
    return len(replacements)


def canonical_json(value: object) -> bytes:
    """Sorted keys, no whitespace, raw UTF-8: byte-identical to the consumer's canonical() output."""
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode('utf-8')


def content_digest(catalog: dict) -> str:
    """Identity of the catalog content, independent of file names and of SQLite page layout."""
    return sha256(canonical_json({key: value for key, value in catalog.items() if key != '$schema'}))


def instruction_view(text: str) -> tuple[str, list[tuple[str, int, int]]]:
    """Mirror the consumer's instruction view over the whole file.

    Each embedded resource block (marker, fences and payload) becomes the marker line plus an inert
    placeholder. Returns the view and (path, first payload line, last payload line) per resource,
    1-based, so the database can index resources without copying payloads.
    """
    lines = text.split('\n')
    out: list[str] = []
    spans: list[tuple[str, int, int]] = []
    fence: tuple[str, int] | None = None
    i = 0
    while i < len(lines):
        line = lines[i]
        if fence is None and line.startswith(RESOURCE_START):
            if not line.endswith(RESOURCE_END):
                raise CollectionError('Unclosed embedded resource metadata')
            meta = load_json(line[len(RESOURCE_START):-len(RESOURCE_END)])
            opening = re.fullmatch(r'(`{4,})[a-z0-9-]*', lines[i + 1]) if i + 1 < len(lines) else None
            if not isinstance(meta, dict) or not isinstance(meta.get('path'), str) or opening is None:
                raise CollectionError('Invalid embedded resource block')
            start = i + 2
            end = start
            while end < len(lines) and lines[end] != opening.group(1):
                end += 1
            if end >= len(lines) or end <= start:
                raise CollectionError(f"{meta['path']}: resource closing fence or framing newline is missing")
            out.append(line)
            out.append(RESOURCE_PLACEHOLDER.format(path=meta['path']))
            spans.append((meta['path'], start + 1, end))
            i = end + 1
            continue
        match = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = (marker[0], len(marker))
            elif marker[0] == fence[0] and len(marker) >= fence[1] and not match.group(2).strip():
                fence = None
        out.append(line)
        i += 1
    if fence is not None:
        raise CollectionError('Unclosed Markdown fence')
    return '\n'.join(out), spans


def git_provenance(root: Path) -> tuple[str | None, bool]:
    """Local Git identity of the tree: (commit, dirty). (None, True) when it is not a Git checkout."""
    git = shutil.which('git')
    if git is None or not (root / '.git').exists():
        return None, True
    try:
        head = subprocess.run([git, 'rev-parse', '--verify', 'HEAD'], cwd=root, capture_output=True, text=True, check=True).stdout.strip()
        status = subprocess.run([git, 'status', '--porcelain'], cwd=root, capture_output=True, text=True, check=True).stdout
    except subprocess.SubprocessError:
        return None, True
    if not re.fullmatch(r'[0-9a-f]{40}', head):
        return None, True
    return head, bool(status.strip())


def schema_statements() -> dict[str, str]:
    """Object name -> whitespace-normalized CREATE statement from schema.sql."""
    text = DB_SCHEMA.read_text(encoding='utf-8')
    body = '\n'.join(line for line in text.splitlines() if not line.lstrip().startswith('--'))
    result: dict[str, str] = {}
    for statement in body.split(';'):
        normalized = ' '.join(statement.split())
        if not normalized:
            continue
        match = re.match(r'CREATE (?:TABLE|VIEW|INDEX|UNIQUE INDEX) (\w+)', normalized)
        if match is None or match.group(1) in result:
            raise CollectionError('schema.sql must contain uniquely named CREATE statements only')
        result[match.group(1)] = normalized
    return result


def database_rows(skills: list[Skill]) -> dict:
    """Deterministic row sets derived from the Markdown tree; shared by build and verify."""
    catalog = make_catalog(skills)
    pairs: set[tuple[str, str]] = set()
    skill_rows, bodies, resource_rows = [], [], []
    for skill in skills:
        head, meta = skill.header, skill.header['metadata']
        name = head['name']
        for other in relations(head):
            pairs.add((min(name, other), max(name, other)))
        view, spans = instruction_view(skill.raw.decode('utf-8'))
        if [span[0] for span in spans] != [resource.path for resource in skill.payloads]:
            raise CollectionError(f'{name}: instruction view and resource inventory disagree')
        record = catalog['integrity'][name]
        skill_rows.append((name, meta['category'], meta['display-name'], head['description'], head['relations'],
                           meta['updated'], meta['color'], meta['vibe'], meta['source-file'], record['bytes'],
                           record['sha256'], record['embedded-resource-count'], sha256(view.encode('utf-8'))))
        bodies.append((name, skill.raw))
        for position, (resource, (path, start, end)) in enumerate(zip(skill.payloads, spans), 1):
            resource_rows.append((name, position, path, len(resource.data), resource.digest, start, end))
    return {'catalog': catalog, 'digest': content_digest(catalog),
            'categories': [(c['name'], c['prefix'], c['count']) for c in catalog['categories']],
            'skills': skill_rows, 'bodies': bodies, 'relations': sorted(pairs), 'resources': resource_rows}


SKILL_COLUMNS = ('id', 'category', 'display_name', 'description', 'relations', 'updated', 'color', 'vibe',
                 'source_file', 'bytes', 'sha256', 'embedded_resource_count', 'instructions_sha256')
MANIFEST_COLUMNS = ('schema_version', 'format', 'collection_version', 'updated', 'upstream_repository',
                    'upstream_commit', 'build_dirty', 'skill_count', 'category_count', 'relation_pair_count',
                    'resource_count', 'content_digest', 'builder', 'sqlite_version')


def open_readonly(path: Path) -> sqlite3.Connection:
    if path.is_symlink() or not path.is_file():
        raise CollectionError('Database artifact must be a regular file')
    return sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)


def verify_database(root: Path, skills: list[Skill], path: Path) -> dict:
    """Re-read an artifact and prove it equals the current Markdown tree. The file is never trusted."""
    rows = database_rows(skills)
    connection = open_readonly(path)
    try:
        def query(sql: str) -> list:
            return connection.execute(sql).fetchall()
        if query('PRAGMA application_id')[0][0] != DB_APPLICATION_ID or query('PRAGMA user_version')[0][0] != DB_USER_VERSION:
            raise CollectionError('Unsupported database identity or schema version')
        if query('PRAGMA journal_mode')[0][0] != 'delete':
            raise CollectionError('Artifact must use the single-file DELETE journal mode')
        if query('PRAGMA integrity_check') != [('ok',)] or query('PRAGMA foreign_key_check'):
            raise CollectionError('Database integrity or foreign-key check failed')
        actual = {name: ' '.join(sql.split()) for name, sql in query('SELECT name, sql FROM sqlite_master WHERE sql IS NOT NULL')}
        if actual != schema_statements() or query("SELECT count(*) FROM sqlite_master WHERE type = 'trigger'")[0][0]:
            raise CollectionError('Database schema differs from schema.sql')
        expectations = [
            ('categories', 'SELECT name, prefix, skill_count FROM category ORDER BY name', rows['categories']),
            ('skills', 'SELECT ' + ', '.join(SKILL_COLUMNS) + ' FROM skill ORDER BY id', rows['skills']),
            ('skill bodies', 'SELECT skill_id, raw FROM skill_body ORDER BY skill_id', rows['bodies']),
            ('relations', 'SELECT a, b FROM relation ORDER BY a, b', rows['relations']),
            ('resources', 'SELECT skill_id, position, path, bytes, sha256, start_line, end_line FROM resource ORDER BY skill_id, position', rows['resources']),
        ]
        for label, sql, expected in expectations:
            if query(sql) != expected:
                raise CollectionError(f'Database {label} differ from the Markdown tree')
        manifests = query('SELECT ' + ', '.join(MANIFEST_COLUMNS) + ' FROM manifest')
        if len(manifests) != 1:
            raise CollectionError('Database manifest must contain exactly one row')
        manifest = dict(zip(MANIFEST_COLUMNS, manifests[0]))
        catalog = rows['catalog']
        expected_manifest = {'schema_version': catalog['schema-version'], 'format': catalog['format'],
                             'collection_version': COLLECTION_VERSION, 'updated': catalog['updated'],
                             'upstream_repository': UPSTREAM_REPOSITORY, 'skill_count': catalog['skill-count'],
                             'category_count': catalog['category-count'], 'relation_pair_count': catalog['relation-pair-count'],
                             'resource_count': len(rows['resources']), 'content_digest': rows['digest']}
        if {key: manifest[key] for key in expected_manifest} != expected_manifest:
            raise CollectionError('Database manifest differs from the Markdown tree')
    finally:
        connection.close()
    return {'artifact': str(path), 'db_sha256': sha256(path.read_bytes()), 'content_digest': manifest['content_digest'],
            'upstream_repository': manifest['upstream_repository'], 'upstream_commit': manifest['upstream_commit'],
            'build_dirty': bool(manifest['build_dirty']),
            'counts': {'skills': manifest['skill_count'], 'categories': manifest['category_count'],
                       'relation_pairs': manifest['relation_pair_count'], 'resources': manifest['resource_count']},
            'sqlite_version': manifest['sqlite_version'], 'builder': manifest['builder'], 'verified_against_markdown': True}


def build_database(root: Path, skills: list[Skill], output: Path) -> dict:
    """Write the read-only skills.db artifact. It is derived from Markdown and never a source of truth."""
    if sqlite3.sqlite_version_info < DB_MIN_SQLITE:
        raise CollectionError(f'SQLite {".".join(map(str, DB_MIN_SQLITE))}+ is required; found {sqlite3.sqlite_version}')
    output = output.expanduser()
    if output.is_symlink() or output.suffix != '.db':
        raise CollectionError('Database output must be a non-symlink path ending in .db')
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.parent.is_symlink():
        raise CollectionError('Database output directory must not be a symlink')
    rows = database_rows(skills)
    commit, dirty = git_provenance(root)
    catalog = rows['catalog']
    work = Path(tempfile.mkdtemp(prefix='.skills-db-', dir=output.parent))
    try:
        build, final = work / 'build.db', work / 'final.db'
        connection = sqlite3.connect(build, isolation_level=None)
        try:
            connection.execute('PRAGMA page_size = 4096')
            connection.execute(f'PRAGMA application_id = {DB_APPLICATION_ID}')
            connection.execute(f'PRAGMA user_version = {DB_USER_VERSION}')
            connection.execute('PRAGMA journal_mode = DELETE')
            connection.execute('PRAGMA foreign_keys = ON')
            connection.executescript(DB_SCHEMA.read_text(encoding='utf-8'))
            connection.execute('BEGIN')
            connection.executemany('INSERT INTO category (name, prefix, skill_count) VALUES (?, ?, ?)', rows['categories'])
            connection.executemany('INSERT INTO skill (' + ', '.join(SKILL_COLUMNS) + ') VALUES (' + ', '.join('?' * len(SKILL_COLUMNS)) + ')', rows['skills'])
            connection.executemany('INSERT INTO skill_body (skill_id, raw) VALUES (?, ?)', rows['bodies'])
            connection.executemany('INSERT INTO relation (a, b) VALUES (?, ?)', rows['relations'])
            connection.executemany('INSERT INTO resource (skill_id, position, path, bytes, sha256, start_line, end_line) VALUES (?, ?, ?, ?, ?, ?, ?)', rows['resources'])
            connection.execute('INSERT INTO manifest (id, ' + ', '.join(MANIFEST_COLUMNS) + ') VALUES (1, ' + ', '.join('?' * len(MANIFEST_COLUMNS)) + ')',
                               (catalog['schema-version'], catalog['format'], COLLECTION_VERSION, catalog['updated'], UPSTREAM_REPOSITORY,
                                commit, int(dirty), catalog['skill-count'], catalog['category-count'], catalog['relation-pair-count'],
                                len(rows['resources']), rows['digest'], BUILDER, sqlite3.sqlite_version))
            connection.execute('COMMIT')
            if connection.execute('PRAGMA integrity_check').fetchall() != [('ok',)] or connection.execute('PRAGMA foreign_key_check').fetchall():
                raise CollectionError('Database integrity or foreign-key check failed')
            connection.execute('VACUUM INTO ?', (str(final),))
        finally:
            connection.close()
        final.chmod(0o644)
        os.replace(final, output)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    report = {'status': 'CANDIDATE_REQUIRES_HUMAN_REVIEW', **verify_database(root, skills, output)}
    atomic_write(output.with_name(output.stem + '.provenance.json'), dump_json(report))
    return report


def run_tests(root: Path) -> dict:
    # Only our maintenance tests, never embedded skill tests or scripts.
    suite = unittest.defaultTestLoader.discover(str(root/'tests'),pattern='test_*.py')
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    if not result.wasSuccessful():
        raise CollectionError(f'Maintenance tests failed: {len(result.failures)} failures, {len(result.errors)} errors')
    return {'run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('command',nargs='?',default='check',choices=('check','syntax','lint','update','test','materialize','reseal','db'))
    parser.add_argument('skill',nargs='?')
    parser.add_argument('--output',type=Path)
    parser.add_argument('--report',type=Path,help='Explicitly write a machine-readable report; checks otherwise are read-only')
    parser.add_argument('--verify',type=Path,help='db: verify an existing artifact against the Markdown tree instead of building one')
    args = parser.parse_args(argv)
    try:
        root = args.root.absolute()
        if args.command == 'reseal':
            if not args.skill:
                raise CollectionError('reseal requires a skill ID')
            if not SLUG.fullmatch(args.skill):
                raise CollectionError('Invalid skill ID')
            changed = reseal(root,args.skill)
            print(f'[OK] Resealed {changed} resource records. Review the diff, then run update and check.')
            return 0
        skills = discover(root)
        edges = validate_graph(skills)
        report = {'status':'passed','command':args.command,'platform':platform.platform(),'machine':platform.machine(),
                  'python':platform.python_version(),'skill-count':len(skills),
                  'category-count':len({s.header['metadata']['category'] for s in skills}),
                  'relation-pair-count':edges,'embedded-resource-count':sum(len(s.payloads) for s in skills),
                  'skill-code-executed':False,'network-used':False,'checks':{}}
        if args.command == 'materialize':
            if not args.skill or args.output is None:
                raise CollectionError('materialize requires a skill ID and --output /new/external/directory')
            selected = next((s for s in skills if s.header['name']==args.skill),None)
            if selected is None:
                raise CollectionError(f'Unknown skill: {args.skill}')
            print(dump_json(materialize(root,selected,args.output)),end='')
            return 0
        if args.command == 'db':
            lint(skills)
            validate_links(root,skills)
            update_catalog(root,skills,write=False)  # never build from a stale catalog
            if args.verify is not None:
                result = {'status':'VERIFIED_AGAINST_MARKDOWN',**verify_database(root,skills,args.verify.absolute())}
            else:
                result = build_database(root,skills,(args.output or root/'dist'/'skills.db').absolute())
            print(dump_json(result),end='')
            return 0
        if args.command in ('check','lint','update'):
            lint(skills)
            links = validate_links(root,skills)
            report['checks']['structural-lint'] = {'status':'passed','local-links-and-fragments':links}
            report['checks']['optional-shellcheck'] = shell_lint(root)
        if args.command in ('check','syntax'):
            report['checks']['syntax'] = syntax_checks(root,skills)
        if args.command in ('check','update'):
            changed = update_catalog(root,skills,write=args.command=='update')
            report['checks']['catalog'] = {'status':'passed','updated-files':changed}
        if args.command in ('check','test'):
            report['checks']['tests'] = run_tests(root)
        if args.report is not None:
            path = args.report.absolute()
            if path.parent.resolve() != root.resolve() or path.name != 'validation-report.json':
                raise CollectionError('--report must point to the collection root validation-report.json')
            atomic_write(path,dump_json(report))
        print(f"[OK] {args.command}: {len(skills)} skills; {report['category-count']} categories; "
              f"{edges} relation pairs; {report['embedded-resource-count']} embedded resources.")
        if args.command == 'check' and report['checks']['optional-shellcheck']['status']=='not-installed':
            print('[INFO] Optional ShellCheck not installed; bash syntax and built-in lint passed.')
        return 0
    except (CollectionError,OSError,UnicodeError,SyntaxError,ValueError,subprocess.SubprocessError) as error:
        print(f'[FAIL] {error}',file=sys.stderr)
        return 1


if __name__ == '__main__':
    if sys.version_info < (3,10):
        raise SystemExit('Python 3.10+ is required; no dependencies are installed automatically.')
    raise SystemExit(main())
