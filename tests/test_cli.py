"""Exercise public commands with isolated data projects and no example checkout."""
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote, urlsplit

TOOLKIT = Path(__file__).resolve().parents[1]
CLI = TOOLKIT / 'productscapes.py'


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        self.urls.extend(value for key, value in attrs if key in ('href', 'src') and value)


def snapshot(path):
    return {str(p.relative_to(path)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in path.rglob('*') if p.is_file()}


class ToolkitCLI(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='productscapes test ')
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name) / 'data project'
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('PRODUCTSCAPES_')}
        self.env['PYTHONDONTWRITEBYTECODE'] = '1'

    def command(self, *args, ok=True, launcher=False):
        entry = self.project / 'productscapes.py' if launcher else CLI
        extra = [] if launcher else ['--project', str(self.project)]
        result = subprocess.run([sys.executable, str(entry), *args, *extra], env=self.env,
                                cwd=self.temp.name, capture_output=True, text=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def create(self, domain='test-domain', group='sample'):
        self.command('new', domain, '--group', group, '--name', 'A "quoted" domain')
        return self.project / '_config/product-domains' / group / domain

    def test_fresh_project_validates_builds_and_has_working_static_links(self):
        domain = self.create()
        self.command('validate', 'test-domain', '--strict-ids', launcher=True)
        before = snapshot(self.project / '_config')
        self.command('build', 'test-domain', launcher=True)
        self.assertEqual(snapshot(self.project / '_config'), before)
        self.assertEqual(json.loads((domain / 'start/config.json').read_text())['name'], 'A "quoted" domain')
        self.assertEqual(json.loads((domain / 'customers/customers.json').read_text()), [])
        for section in ('start', 'customers', 'product-deployments', 'product-bricks', 'competition', 'value-growth', 'residuality'):
            self.assertTrue((self.project / 'docs/sample/test-domain' / section / 'index.html').is_file(), section)
        self.assertTrue((self.project / 'docs/evidence-explorer/index.html').is_file())
        for page in (self.project / 'docs').rglob('*.html'):
            parser = Links()
            parser.feed(page.read_text())
            for url in parser.urls:
                parsed = urlsplit(url)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                self.assertTrue((page.parent / unquote(parsed.path)).exists(), f'{page}: {url}')

    def test_hidden_group_builds_but_stays_out_of_the_site_index(self):
        self.create()
        self.create('secret-domain', group='hidden')
        self.command('build', '--all', launcher=True)
        self.assertTrue((self.project / 'docs/hidden/secret-domain/start/index.html').is_file())
        index = (self.project / 'docs/index.html').read_text()
        self.assertIn('sample/test-domain/start/index.html', index)
        self.assertNotIn('hidden/', index)
        self.assertNotIn('<h2>Hidden</h2>', index)

    def test_overview_start_package_becomes_the_site_entry(self):
        self.create()
        package = self.project / '_config/start-packages/overview/apps.json'
        package.parent.mkdir(parents=True)
        package.write_text(json.dumps({'config': {'name': 'Overview', 'description': 'All domains'}, 'apps': []}))
        self.command('build', '--all', launcher=True)
        docs = self.project / 'docs'
        self.assertIn('url=start-packages/overview/index.html', (docs / 'index.html').read_text())
        self.assertIn('sample/test-domain/start/index.html', (docs / 'overview.html').read_text())
        # Package logos are grayscale by default; "grayscaleLogos": false shows them in colour.
        page = docs / 'start-packages/overview/index.html'
        self.assertIn('filter: grayscale(100%);', page.read_text())
        self.assertNotIn('${icon_filter}', page.read_text())
        self.assertIn('sokrates-media/flags/1x1/', page.read_text())  # Optional app country flags.
        package.write_text(json.dumps({'config': {'name': 'Overview', 'description': 'All domains',
                                                  'grayscaleLogos': False}, 'apps': []}))
        self.command('build', '--all', launcher=True)
        self.assertNotIn('grayscale(100%)', page.read_text())
        # Without the overview package the catalog returns to index.html and the stale copy goes.
        package.unlink()
        package.parent.rmdir()
        package.parent.parent.rmdir()
        self.command('build', '--all', launcher=True)
        self.assertIn('sample/test-domain/start/index.html', (docs / 'index.html').read_text())
        self.assertFalse((docs / 'overview.html').exists())

    def test_domain_ids_are_unique_across_groups_and_paths_cannot_escape(self):
        self.create()
        before = snapshot(self.project)
        self.assertIn('already exists', self.command('new', 'test-domain', '--group', 'another', ok=False).stderr)
        for domain, group in (('../escape', 'sample'), ('bad-id', '../escape'), ('UPPER', 'sample'), ('other', 'start')):
            self.command('new', domain, '--group', group, ok=False)
        self.assertEqual(snapshot(self.project), before)

    def test_bad_inputs_preserve_previous_output(self):
        domain = self.create()
        target = self.project / 'docs/sample/test-domain/start/index.html'
        target.parent.mkdir(parents=True)
        target.write_text('previous build')
        (domain / 'customers/customers.json').write_text('{broken')
        self.command('build', 'test-domain', ok=False)
        self.assertEqual(target.read_text(), 'previous build')
        (domain / 'customers/customers.json').unlink()
        self.assertIn('missing required sources', self.command('build', 'test-domain', ok=False).stderr)
        self.assertEqual(target.read_text(), 'previous build')

    def test_unknown_and_unregistered_domains_fail_clearly(self):
        self.project.mkdir()
        self.assertIn('No registered domains', self.command('build', '--all', ok=False).stderr)
        self.assertIn('Unknown domain', self.command('validate', 'absent', ok=False).stderr)

    def test_images_dry_run_is_read_only_without_api_keys(self):
        self.create()
        self.env.pop('GEMINI_API_KEY', None)
        self.env.pop('OPENAI_API_KEY', None)
        before = snapshot(self.project)
        self.command('images', 'test-domain', '--dry-run', '--lightweight', '--skip-existing', launcher=True)
        self.assertEqual(snapshot(self.project), before)

    def test_start_page_shows_the_overview_image_only_when_present(self):
        domain = self.create()
        self.command('build', 'test-domain', '--sections', 'start')
        page = self.project / 'docs/sample/test-domain/start/index.html'
        self.assertNotIn('overview-figure"', page.read_text())
        self.assertNotIn('${overview_image}', page.read_text())
        media = domain / 'start/media'
        media.mkdir(parents=True)
        (media / 'domain-overview.png').write_bytes(b'\x89PNG')
        (media / 'domain-overview.alt.txt').write_text('Overview of "the" domain.\n')
        self.command('build', 'test-domain', '--sections', 'start')
        html = page.read_text()
        self.assertIn('<img src="media/domain-overview.png" alt="Overview of &quot;the&quot; domain.">', html)
        self.assertTrue((page.parent / 'media/domain-overview.png').is_file())

    def test_owners_and_dates_are_optional_checked_and_shown(self):
        domain = self.create()
        products, bricks, teams = (domain / p for p in (
            'product-deployments/products.json', 'product-bricks/product-bricks.json', 'teams/teams.json'))
        def write(**fields):
            products.write_text(json.dumps({'portfolio': {'products': [{'id': 'shop', 'name': 'Shop', 'type': 'App', **fields}]}}))
            bricks.write_text(json.dumps({'rootGroups': [{'name': 'G', 'subGroups': [{'name': 'S', 'bricks': [
                {'id': 'ordr', 'name': 'Orders', 'type': 'service', 'status': 'invest', 'layers': [], **fields}]}]}]}))
        pages = lambda: [(self.project / f'docs/sample/test-domain/{p}').read_text() for p in (
            'product-deployments/landing_pages/shop.html', 'product-bricks/landing_pages/ordr.html')]
        write()
        self.command('validate', 'test-domain', '--strict-ids')
        self.command('build', 'test-domain')
        for page in pages():
            self.assertNotIn('Owner: ', page)
            self.assertNotIn('ownership_facts', page)
        write(ownerId='sales', availableFrom='2027-Q2')
        self.assertIn('missing team sales', self.command('validate', 'test-domain', ok=False).stdout)
        teams.parent.mkdir()
        teams.write_text(json.dumps({'teams': [{'id': 'sales', 'name': "Sales 'n Service"}]}))
        self.command('validate', 'test-domain', '--strict-ids')
        self.command('build', 'test-domain')
        for page in pages():
            self.assertIn("Owner: Sales 'n Service", page)
            self.assertIn('Available from 2027-Q2', page)
        for fields, message in (({'availableFrom': 'soon'}, 'does not match pattern'),
                                ({'availableFrom': '2027-Q2', 'availableUntil': '2027-05'}, 'before it is available')):
            write(**fields)
            self.assertIn(message, self.command('validate', 'test-domain', ok=False).stdout)

    def test_two_projects_do_not_share_domain_sources(self):
        self.create()
        first = self.project
        before = snapshot(first)
        self.project = Path(self.temp.name) / 'second project'
        self.create(group='another')
        self.assertEqual(self.command('list', launcher=True).stdout.strip(), 'another/test-domain')
        self.assertEqual(snapshot(first), before)

    def test_launcher_reports_missing_toolkit_and_wrong_pin(self):
        self.create()
        config_path = self.project / 'productscapes.json'
        config = json.loads(config_path.read_text())
        config['revision'] = '0' * 40
        config_path.write_text(json.dumps(config))
        self.assertIn('requires productscapes commit', self.command('list', launcher=True, ok=False).stderr)
        config['toolkit'] = '../missing toolkit'
        config_path.write_text(json.dumps(config))
        self.assertIn('toolkit not found', self.command('list', launcher=True, ok=False).stderr)

    def test_pin_adopts_the_checked_out_toolkit_when_the_pin_is_stale(self):
        self.create()
        config_path = self.project / 'productscapes.json'
        config = json.loads(config_path.read_text())
        expected = config['revision']
        config['revision'] = '0' * 40
        config_path.write_text(json.dumps(config))
        self.assertIn('productscapes.py pin', self.command('list', launcher=True, ok=False).stderr)
        self.assertIn('Pinned toolkit', self.command('pin', launcher=True).stdout)
        self.assertEqual(json.loads(config_path.read_text())['revision'], expected)
        self.command('list', launcher=True)
        self.assertIn('Already pinned', self.command('pin', launcher=True).stdout)

    def test_skills_install_with_shared_references_without_generator_copies(self):
        self.create()
        self.command('skills', '--target', '.agents/skills', launcher=True)
        installed = self.project / '.agents/skills'
        self.assertTrue((installed / '_references/domain-model.md').is_file())
        self.assertTrue((installed / 'new-product-domain/SKILL.md').is_file())
        self.assertFalse((installed / 'scripts').exists())
        self.command('skills', launcher=True, ok=False)


if __name__ == '__main__':
    unittest.main()
