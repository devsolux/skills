"""Regression tests for packaging, graph integrity and safe offline maintenance.

These tests never execute embedded scientific helpers or access external services.
"""
from __future__ import annotations
import contextlib
import io
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import collection as C


def header(name='research-alpha', other='research-beta'):
    return {'name':name,'description':'A focused research capability.', 'relations':other,
            'metadata':{'category':'research','display-name':'Research Alpha',
                        'source-file':f'research/{name}.md','updated':'2026-10-20',
                        'color':'#1B4F72','vibe':'Produces reviewable evidence.'}}


def fixture(root, payload=None):
    (root/'research').mkdir(exist_ok=True)
    for name,other in [('research-alpha','research-beta'),('research-beta','research-alpha')]:
        body='\n# '+name+'\n\nFull instructions.\n'
        if name=='research-alpha' and payload is not None:
            body+='\n'+C.render_resource('scripts/example.py',payload)
        (root/'research'/f'{name}.md').write_text(C.render_header(header(name,other))+body,encoding='utf-8')
    return C.discover(root)


class HeaderTests(unittest.TestCase):
    def test_round_trip_exact_fields(self):
        data=header();parsed,body=C.split_header(C.render_header(data)+'\n# Body\n')
        self.assertEqual(parsed,data);self.assertEqual(body,'\n# Body\n')
        self.assertEqual(tuple(parsed),C.TOP_KEYS);self.assertEqual(tuple(parsed['metadata']),C.META_KEYS)

    def test_yaml_parser_independent_quoted_hash_and_colon(self):
        data=header();data['description']='Handles # signs, colons: and "quotes".'
        self.assertEqual(C.split_header(C.render_header(data))[0],data)

    def test_unicode_survives(self):
        data=header();data['metadata']['display-name']='Analyse — 🧬'
        self.assertEqual(C.split_header(C.render_header(data))[0],data)

    def test_duplicate_top_key_rejected(self):
        text=C.render_header(header()).replace('description:', 'name: research-extra\ndescription:',1)
        with self.assertRaises(C.CollectionError):C.split_header(text)

    def test_duplicate_metadata_key_rejected(self):
        text=C.render_header(header()).replace('  color:', '  updated: "2026-10-20"\n  color:')
        with self.assertRaises(C.CollectionError):C.split_header(text)

    def test_unknown_author_key_rejected(self):
        text=C.render_header(header()).replace('  color:', '  skill-author: "Nobody"\n  color:')
        with self.assertRaises(C.CollectionError):C.split_header(text)

    def test_yaml_tags_aliases_and_implicit_types_rejected(self):
        for scalar in ('!!str text','*alias','&anchor text','2026-10-20','[one, two]','true','null','{}'):
            with self.subTest(scalar=scalar), self.assertRaises(C.CollectionError):
                C.parse_scalar(scalar,'description')

    def test_control_characters_rejected(self):
        with self.assertRaises(C.CollectionError):C.parse_scalar('"a\\nb"','description')

    def test_incorrect_key_order_rejected(self):
        text=C.render_header(header()).replace('name: research-alpha\ndescription: "A focused research capability."',
             'description: "A focused research capability."\nname: research-alpha')
        with self.assertRaises(C.CollectionError):C.split_header(text)

    def test_missing_delimiters_rejected(self):
        for text in ('# Body\n','---\nname: research-alpha\n','\ufeff'+C.render_header(header())):
            with self.subTest(text=text),self.assertRaises(C.CollectionError):C.split_header(text)

    def test_path_and_prefix_are_exact(self):
        data=header()
        for relative in ('research/alpha.md','other/research-alpha.md','research/research-beta.md'):
            with self.subTest(relative=relative),self.assertRaises(C.CollectionError):C.validate_header(data,relative)

    def test_name_length_limit(self):
        data=header();data['name']='research-'+'a'*60
        with self.assertRaises(C.CollectionError):C.validate_header(data,data['metadata']['source-file'])

    def test_invalid_names(self):
        for value in ('research--alpha','Research-alpha','-alpha','alpha-','research_alpha'):
            data=header();data['name']=value
            with self.subTest(value=value),self.assertRaises(C.CollectionError):C.validate_header(data,'research/'+value+'.md')

    def test_description_length(self):
        for value in ('','  ','x'*1025):
            data=header();data['description']=value
            with self.subTest(value=value[:20]),self.assertRaises(C.CollectionError):C.validate_header(data,data['metadata']['source-file'])

    def test_calendar_date_validity(self):
        for value in ('2026-02-29','2026-13-01','20-10-2026','2026-1-01'):
            data=header();data['metadata']['updated']=value
            with self.subTest(value=value),self.assertRaises(C.CollectionError):C.validate_header(data,data['metadata']['source-file'])
        data=header();data['metadata']['updated']='2024-02-29'
        C.validate_header(data,data['metadata']['source-file'])

    def test_hex_color_validation(self):
        for color in ('blue','#1b4f72','#FFF','#12345G'):
            data=header();data['metadata']['color']=color
            with self.subTest(color=color),self.assertRaises(C.CollectionError):C.validate_header(data,data['metadata']['source-file'])

    def test_csv_relations_format(self):
        data=header();data['relations']='research-beta, research-gamma'
        self.assertEqual(C.relations(data),['research-beta','research-gamma'])

    def test_bad_relations_rejected(self):
        for value in ('research-beta,research-gamma','research-beta, research-beta',
                      'research-gamma, research-beta','research-alpha','research-beta, '):
            data=header();data['relations']=value
            with self.subTest(value=value),self.assertRaises(C.CollectionError):C.relations(data)

    def test_empty_relations_allowed_for_genuinely_independent_new_skill(self):
        data=header();data['relations']='';self.assertEqual(C.relations(data),[])


class ResourceTests(unittest.TestCase):
    def test_roundtrip_literal_utf8_and_nested_fences(self):
        for text in ('hello','hello\n','hello\n\n','', '# Nested\n```python\nprint("🧬")\n```\n', '``````\nend'):
            with self.subTest(text=text):
                item=C.resources(C.render_resource('references/guide.md',text))[0]
                self.assertEqual(item.text,text)
                self.assertEqual(item.digest,C.sha256(text.encode('utf-8')))

    def test_tampered_content_rejected(self):
        text=C.render_resource('a.txt','original')
        with self.assertRaises(C.CollectionError):C.resources(text.replace('\noriginal\n','\nmodified\n'))

    def test_tampered_size_rejected(self):
        text=C.render_resource('a.txt','abc').replace('"bytes":3','"bytes":4')
        with self.assertRaises(C.CollectionError):C.resources(text)

    def test_duplicate_resource_rejected_case_insensitive(self):
        text=C.render_resource('A.txt','one')+C.render_resource('a.txt','two')
        with self.assertRaises(C.CollectionError):C.resources(text)

    def test_unsafe_paths(self):
        for path in ('../secret','/etc/passwd','a/../b','a//b','./a','a\\b','C:/x','a\x00b',''):
            with self.subTest(path=path),self.assertRaises(C.CollectionError):C.safe_relative(path)

    def test_unknown_resource_metadata_key_rejected(self):
        text=C.render_resource('a.txt','abc').replace('"sha256"','"notice-prefix":true,"sha256"')
        with self.assertRaises(C.CollectionError):C.resources(text)

    def test_resource_path_must_be_a_string(self):
        text=C.render_resource('a.txt','abc').replace('"path":"a.txt"','"path":["a.txt"]')
        with self.assertRaises(C.CollectionError):C.resources(text)

    def test_unclosed_resource_fence_rejected(self):
        text=C.render_resource('a.txt','abc')
        with self.assertRaises(C.CollectionError):C.resources(text.rsplit('````',1)[0])

    def test_resource_anchor_is_stable_and_path_specific(self):
        self.assertEqual(C.resource_anchor('scripts/a.py'),C.resource_anchor('scripts/a.py'))
        self.assertNotEqual(C.resource_anchor('scripts/a.py'),C.resource_anchor('references/a.py'))

    def test_no_resource_code_is_executed_on_parse(self):
        text='raise RuntimeError("must never run")\n'
        self.assertEqual(C.resources(C.render_resource('a.py',text))[0].text,text)


class MarkdownTests(unittest.TestCase):
    def test_fences_and_inline_code_are_not_links(self):
        body='# H\n\n`[x](missing.md)`\n\n```text\n[x](missing.md)\n```\n\n[x](#h)\n'
        self.assertEqual(C.markdown_links(body),['#h'])

    def test_footnotes_are_not_link_definitions(self):
        body='[^1]: GitHub. Reference text.\n\n[real]: https://example.com\n'
        self.assertEqual(C.markdown_links(body),['https://example.com'])

    def test_parentheses_in_link_destination(self):
        self.assertEqual(C.markdown_links('[a](https://example.org/a_(b))'),['https://example.org/a_(b)'])

    def test_angle_destination_spaces(self):
        self.assertEqual(C.markdown_links('[a](<some file.md>)'),['some file.md'])

    def test_unclosed_markdown_fence_rejected(self):
        with self.assertRaises(C.CollectionError):C.prose_lines('# H\n```python\npass\n')

    def test_nested_shorter_fence_stays_inside_resource(self):
        self.assertEqual(C.markdown_links('`````markdown\n```text\n[x](missing)\n```\n`````\n'),[])

    def test_duplicate_headings_get_numbered_anchors(self):
        self.assertEqual(C.anchor_ids('# Same\n\n## Same\n'),{'same','same-1'})

    def test_duplicate_explicit_anchor_rejected(self):
        with self.assertRaises(C.CollectionError):C.anchor_ids('<a id="same"></a>\n<a id="same"></a>')


class FilesystemAndGraphTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.skills=fixture(self.root)
    def tearDown(self):self.temp.cleanup()

    def test_graph_is_reciprocal(self):self.assertEqual(C.validate_graph(self.skills),1)

    def test_dangling_relation_rejected(self):
        self.skills[0].header['relations']='research-missing'
        with self.assertRaises(C.CollectionError):C.validate_graph(self.skills)

    def test_nonreciprocal_relation_rejected(self):
        self.skills[1].header['relations']=''
        with self.assertRaises(C.CollectionError):C.validate_graph(self.skills)

    def test_category_directories_cannot_contain_nonmarkdown(self):
        (self.root/'research/data.json').write_text('{}')
        with self.assertRaises(C.CollectionError):C.discover(self.root)

    def test_finder_metadata_does_not_become_a_skill(self):
        (self.root/'research/.DS_Store').write_bytes(b'Finder metadata')
        (self.root/'research/._research-alpha.md').write_bytes(b'AppleDouble metadata')
        self.assertEqual(len(C.discover(self.root)),2)

    def test_no_skills_directory(self):
        (self.root/'skills').mkdir()
        with self.assertRaises(C.CollectionError):C.discover(self.root)

    def test_nested_category_bundle_rejected(self):
        (self.root/'research/nested').mkdir()
        with self.assertRaises(C.CollectionError):C.discover(self.root)

    def test_symlink_skill_rejected(self):
        original=self.root/'research/research-alpha.md';target=self.root/'outside.md'
        original.rename(target);original.symlink_to(target)
        with self.assertRaises(C.CollectionError):C.discover(self.root)

    def test_symlink_category_rejected(self):
        d=self.root/'research';target=self.root/'other';d.rename(target);d.symlink_to(target,target_is_directory=True)
        with self.assertRaises(C.CollectionError):C.discover(self.root)

    def test_stale_source_file_metadata_rejected(self):
        p=self.root/'research/research-alpha.md';p.write_text(p.read_text().replace('research/research-alpha.md','old/research-alpha.md'))
        with self.assertRaises(C.CollectionError):C.discover(self.root)

    def test_local_link_fragment_checked(self):
        self.skills[0].body+='\n[other](research-beta.md#research-beta)\n'
        self.assertEqual(C.validate_links(self.root,self.skills),1)
        self.skills[0].body+='\n[bad](#absent)\n'
        with self.assertRaises(C.CollectionError):C.validate_links(self.root,self.skills)

    def test_local_link_escape_rejected(self):
        self.skills[0].body+='\n[bad](../../outside.md)\n'
        with self.assertRaises(C.CollectionError):C.validate_links(self.root,self.skills)

    def test_external_links_do_not_trigger_network(self):
        self.skills[0].body+='\n[remote](https://invalid.example/not-fetched)\n'
        self.assertEqual(C.validate_links(self.root,self.skills),0)

    def test_hard_line_breaks_are_allowed(self):
        s=self.skills[0];s.body+='\nA hard break.  \nSecond line.\n';s.raw=(C.render_header(s.header)+s.body).encode()
        C.lint([s])

    def test_bad_trailing_whitespace_rejected(self):
        s=self.skills[0];s.body+='\nBad space. \n';s.raw=(C.render_header(s.header)+s.body).encode()
        with self.assertRaises(C.CollectionError):C.lint([s])

    def test_duplicate_json_keys_rejected(self):
        with self.assertRaises(C.CollectionError):C.load_json('{"name":1,"name":2}')

    def test_nonfinite_json_rejected(self):
        for value in ('NaN','Infinity','-Infinity'):
            with self.subTest(value=value),self.assertRaises(C.CollectionError):C.load_json(value)


class CatalogAndMaterializeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.parent=Path(self.temp.name)
        self.root=self.parent/'collection';self.root.mkdir()
        self.skills=fixture(self.root,'print("review before execution")\n')
    def tearDown(self):self.temp.cleanup()

    def test_python_compilation_rejects_return_outside_function(self):
        (self.root/'collection.sh').write_text('#!/bin/bash\ntrue\n')
        bad='return 1\n'
        self.skills[0].payloads.append(C.Resource('scripts/bad.py',bad,C.sha256(bad.encode())))
        with self.assertRaises(SyntaxError):C.syntax_checks(self.root,self.skills)

    def test_catalog_headers_are_the_authority(self):
        catalog=C.make_catalog(self.skills)
        self.assertEqual(catalog['skills'],[s.header for s in self.skills])
        self.assertEqual(catalog['relation-pair-count'],1)

    def test_update_is_deterministic_and_does_not_edit_skills(self):
        before={s.relative:s.path.read_bytes() for s in self.skills}
        self.assertEqual(C.update_catalog(self.root,self.skills,True),['catalogs.json','CATALOG.md'])
        current=(self.root/'catalogs.json').read_bytes()
        self.assertEqual(C.update_catalog(self.root,self.skills,True),[])
        self.assertEqual((self.root/'catalogs.json').read_bytes(),current)
        self.assertEqual({s.relative:s.path.read_bytes() for s in self.skills},before)

    def test_check_is_read_only_and_detects_stale_catalog(self):
        with self.assertRaises(C.CollectionError):C.update_catalog(self.root,self.skills,False)
        self.assertFalse((self.root/'catalogs.json').exists())
        C.update_catalog(self.root,self.skills,True)
        (self.root/'catalogs.json').write_text('{}\n')
        with self.assertRaises(C.CollectionError):C.update_catalog(self.root,self.skills,False)
        self.assertEqual((self.root/'catalogs.json').read_text(),'{}\n')

    def test_atomic_write_refuses_symlink(self):
        target=self.parent/'user-file';target.write_text('preserve')
        link=self.root/'catalogs.json';link.symlink_to(target)
        with self.assertRaises(C.CollectionError):C.atomic_write(link,'replace')
        self.assertEqual(target.read_text(),'preserve')

    def test_materialization_preserves_literal_resources(self):
        out=self.parent/'scratch';result=C.materialize(self.root,self.skills[0],out)
        self.assertEqual((out/'scripts/example.py').read_text(),'print("review before execution")\n')
        self.assertEqual(sorted(p.name for p in out.iterdir()),['scripts'])
        self.assertFalse(result['executed'])
        self.assertEqual((out/'scripts/example.py').stat().st_mode & 0o777,0o600)

    def test_materialization_never_overwrites_existing_directory(self):
        out=self.parent/'scratch';out.mkdir();(out/'keep').write_text('keep')
        with self.assertRaises(C.CollectionError):C.materialize(self.root,self.skills[0],out)
        self.assertEqual((out/'keep').read_text(),'keep')

    def test_materialization_cannot_create_parallel_layout_in_collection(self):
        with self.assertRaises(C.CollectionError):C.materialize(self.root,self.skills[0],self.root/'runtime')
        self.assertFalse((self.root/'runtime').exists())

    def test_materialization_refuses_symlink_destination(self):
        out=self.parent/'scratch';out.symlink_to(self.parent/'elsewhere')
        with self.assertRaises(C.CollectionError):C.materialize(self.root,self.skills[0],out)

    def test_reseal_does_not_silently_normalize_crlf(self):
        s=self.skills[0];raw=s.path.read_bytes().replace(b'\n',b'\r\n');s.path.write_bytes(raw)
        with self.assertRaises(C.CollectionError):C.reseal(self.root,'research-alpha')
        self.assertEqual(s.path.read_bytes(),raw)

    def test_reseal_only_after_explicit_resource_edit(self):
        s=self.skills[0];s.path.write_text(s.path.read_text().replace('print("review before execution")','print("reviewed edit")'))
        with self.assertRaises(C.CollectionError):C.discover(self.root)
        self.assertEqual(C.reseal(self.root,'research-alpha'),1)
        updated=C.discover(self.root)
        self.assertIn('reviewed edit',updated[0].payloads[0].text)
        self.assertEqual(C.reseal(self.root,'research-alpha'),0)


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.parent=Path(self.temp.name)
        self.root=self.parent/'collection';self.root.mkdir()
        self.skills=fixture(self.root,'print("review before execution")\n')
        self.out=self.parent/'dist'/'skills.db'
    def tearDown(self):self.temp.cleanup()
    def query(self,sql,path=None):
        db=sqlite3.connect(path or self.out)
        try:return db.execute(sql).fetchall()
        finally:db.close()
    def tamper(self,sql):
        db=sqlite3.connect(self.out)
        try:db.execute(sql);db.commit()
        finally:db.close()

    def test_build_writes_verified_artifact_and_provenance(self):
        report=C.build_database(self.root,self.skills,self.out)
        self.assertEqual(report['status'],'CANDIDATE_REQUIRES_HUMAN_REVIEW')
        self.assertEqual(report['counts'],{'skills':2,'categories':1,'relation_pairs':1,'resources':1})
        self.assertEqual(report['content_digest'],C.content_digest(C.make_catalog(self.skills)))
        self.assertEqual(report['db_sha256'],C.sha256(self.out.read_bytes()))
        self.assertIsNone(report['upstream_commit']);self.assertTrue(report['build_dirty'])
        provenance=json.loads((self.parent/'dist'/'skills.provenance.json').read_text(encoding='utf-8'))
        self.assertEqual(provenance,report)
        self.assertEqual(self.query('PRAGMA application_id')[0][0],C.DB_APPLICATION_ID)
        self.assertEqual(self.query('PRAGMA user_version')[0][0],C.DB_USER_VERSION)
        self.assertEqual(self.query('PRAGMA journal_mode')[0][0],'delete')
        self.assertEqual(self.query('PRAGMA integrity_check'),[('ok',)])
        self.assertEqual(self.query('SELECT a,b FROM relation'),[('research-alpha','research-beta')])
        self.assertEqual(self.query('SELECT skill_id,related_id FROM relation_edge ORDER BY 1'),
                         [('research-alpha','research-beta'),('research-beta','research-alpha')])
        self.assertEqual(self.query("SELECT raw FROM skill_body WHERE skill_id='research-alpha'")[0][0],self.skills[0].raw)
        self.assertEqual(self.query('SELECT skill_id,position,path,bytes FROM resource'),
                         [('research-alpha',1,'scripts/example.py',len('print("review before execution")\n'))])
        self.assertFalse(list(self.out.parent.glob('.skills-db-*')))
        self.assertEqual(C.verify_database(self.root,self.skills,self.out)['content_digest'],report['content_digest'])

    def test_build_is_deterministic(self):
        first=C.build_database(self.root,self.skills,self.out)
        second=C.build_database(self.root,self.skills,self.parent/'again'/'skills.db')
        self.assertEqual(first['content_digest'],second['content_digest'])
        self.assertEqual(first['db_sha256'],second['db_sha256'])

    def test_content_digest_matches_cross_language_vector(self):
        vector=json.loads((Path(__file__).resolve().parent/'fixtures'/'digest-vector.json').read_text(encoding='utf-8'))
        semantic={k:v for k,v in vector['catalog'].items() if k!='$schema'}
        self.assertEqual(C.canonical_json(semantic).decode('utf-8'),vector['canonical'])
        self.assertEqual(C.content_digest(vector['catalog']),vector['sha256'])
        self.assertNotEqual(C.content_digest({**vector['catalog'],'updated':'2026-10-21'}),vector['sha256'])

    def test_verify_detects_tampering(self):
        statements=["UPDATE skill_body SET raw=CAST('x' AS BLOB) WHERE skill_id='research-alpha'",
                    "UPDATE skill SET description='changed' WHERE id='research-alpha'",
                    'DELETE FROM relation','CREATE TABLE extra (x TEXT) STRICT',
                    'UPDATE manifest SET skill_count=99','PRAGMA user_version=2',
                    'UPDATE resource SET end_line=end_line+1']
        for sql in statements:
            with self.subTest(sql=sql):
                C.build_database(self.root,self.skills,self.out);self.tamper(sql)
                with self.assertRaises(C.CollectionError):C.verify_database(self.root,self.skills,self.out)

    def test_schema_constraints_reject_invalid_rows(self):
        C.build_database(self.root,self.skills,self.out)
        db=sqlite3.connect(self.out);db.execute('PRAGMA foreign_keys=ON');zeros='0'*64
        bad=["INSERT INTO category VALUES ('Bad','Bad-',1)",
             "INSERT INTO category VALUES ('other','wrong-',1)",
             f"INSERT INTO skill VALUES ('other-x','research','X','d','','2026-10-20','#1B4F72','v','research/other-x.md',1,'{zeros}',0,'{zeros}')",
             f"INSERT INTO skill VALUES ('research-x','research','X','d','','2026-10-20','#1b4f72','v','research/research-x.md',1,'{zeros}',0,'{zeros}')",
             "INSERT INTO relation VALUES ('research-beta','research-alpha')",
             "INSERT INTO skill_body VALUES ('research-missing',X'00')",
             f"INSERT INTO resource VALUES ('research-alpha',2,'SCRIPTS/EXAMPLE.PY',1,'{zeros}',1,1)",
             'INSERT INTO manifest SELECT 2,'+','.join(C.MANIFEST_COLUMNS)+' FROM manifest']
        try:
            for sql in bad:
                with self.subTest(sql=sql),self.assertRaises(sqlite3.IntegrityError):db.execute(sql)
        finally:db.close()

    def test_instruction_view_mirrors_consumer_reader(self):
        text=self.skills[0].raw.decode('utf-8');view,spans=C.instruction_view(text)
        self.assertIn('[Inert resource payload: scripts/example.py; read with view="resource". Not executed.]',view)
        self.assertNotIn('review before execution',view);self.assertTrue(view.endswith('\n'))
        path,start,end=spans[0];lines=text.split('\n')
        # end_line is the last line before the closing fence: the framing newline line, as in the consumer reader.
        self.assertEqual((path,lines[start-1:end]),('scripts/example.py',['print("review before execution")','']))
        fenced=C.render_header(header())+'\n# T\n\n```text\n<!-- embedded-resource: {"path":"x"} -->\n```\n'
        self.assertEqual(C.instruction_view(fenced),(fenced,[]))
        with self.assertRaises(C.CollectionError):C.instruction_view('# T\n\n```python\nunclosed\n')
        with self.assertRaises(C.CollectionError):C.instruction_view(text.rsplit('````',1)[0])

    def test_no_resource_code_is_executed_on_build(self):
        s=self.skills[0];payload='raise SystemExit(99)\n'
        s.path.write_text(C.render_header(s.header)+'\n# Alpha\n\n'+C.render_resource('scripts/example.py',payload),encoding='utf-8')
        C.build_database(self.root,C.discover(self.root),self.out)
        self.assertEqual(self.query('SELECT bytes FROM resource')[0][0],len(payload))

    def test_output_refuses_symlink_and_wrong_suffix(self):
        link=self.parent/'link.db';link.symlink_to(self.parent/'elsewhere.db')
        with self.assertRaises(C.CollectionError):C.build_database(self.root,self.skills,link)
        with self.assertRaises(C.CollectionError):C.build_database(self.root,self.skills,self.parent/'skills.sqlite')

    def test_db_command_requires_fresh_catalog(self):
        out=self.parent/'cli'/'skills.db';quiet=io.StringIO()
        with contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
            self.assertEqual(C.main(['--root',str(self.root),'db','--output',str(out)]),1)
            self.assertFalse(out.exists())
            C.update_catalog(self.root,self.skills,True)
            self.assertEqual(C.main(['--root',str(self.root),'db','--output',str(out)]),0)
            self.assertEqual(C.main(['--root',str(self.root),'db','--verify',str(out)]),0)
        self.assertIn('VERIFIED_AGAINST_MARKDOWN',quiet.getvalue())


class ActualCollectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=Path(__file__).resolve().parents[1];cls.skills=C.discover(cls.root)

    def test_full_collection_headers_resources_and_graph(self):
        self.assertGreater(len(self.skills),0)
        C.validate_graph(self.skills)

    def test_full_collection_database_rows_and_digest(self):
        rows=C.database_rows(self.skills)
        self.assertEqual(len(rows['skills']),len(self.skills))
        self.assertEqual(len(rows['resources']),sum(len(s.payloads) for s in self.skills))
        self.assertEqual(len(rows['relations']),C.validate_graph(self.skills))
        self.assertEqual(rows['digest'],C.content_digest(C.load_json((self.root/'catalogs.json').read_text(encoding='utf-8'))))

    def test_full_collection_structural_lint_and_links(self):
        C.lint(self.skills);self.assertGreater(C.validate_links(self.root,self.skills),0)

    def test_no_skill_author_or_collection_attribution_in_skills(self):
        for skill in self.skills:
            self.assertNotIn('skill-author:',skill.raw.decode())
            self.assertNotIn('## Citing Scientific Agent Skills',skill.body)

    def test_one_markdown_per_unique_id(self):
        self.assertEqual(len(self.skills),len({s.header['name'] for s in self.skills}))
        self.assertFalse((self.root/'skills').exists())
        self.assertTrue(all(s.path.name==s.header['name']+'.md' for s in self.skills))

    def test_generated_catalog_matches_current_headers(self):
        C.update_catalog(self.root,self.skills,False)

    def test_schema_keys_match_header_contract(self):
        schema=C.load_json((self.root/'catalogs.schema.json').read_text())
        self.assertEqual(tuple(schema['$defs']['skill']['required']),C.TOP_KEYS)
        self.assertEqual(tuple(schema['$defs']['metadata']['required']),C.META_KEYS)
        self.assertFalse(schema['$defs']['skill']['additionalProperties'])
        self.assertFalse(schema['$defs']['metadata']['additionalProperties'])


if __name__=='__main__':
    unittest.main()
