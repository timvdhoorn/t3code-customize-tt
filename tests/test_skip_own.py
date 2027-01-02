import importlib.machinery
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader('customize_skip_own', str(ROOT / 't3code-customize'))
spec = importlib.util.spec_from_loader(loader.name, loader)
customize = importlib.util.module_from_spec(spec)
loader.exec_module(customize)

SIDEBAR = 'feat(web): status in the gutter and snooze on boring sidebar rows'


def git(cwd, *args):
    return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *args], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout


class SkipOwnTest(unittest.TestCase):
    """skip-own.json leaves own patches and their checks out of builds; a port keeps every one."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.recipe = self.root / 'recipe'
        source = self.root / 'source'
        source.mkdir()
        git(source, 'init', '-q')
        (source / 'app.ts').write_text('base\n')
        git(source, 'add', '.')
        git(source, 'commit', '-qm', 'base')
        base = git(source, 'rev-parse', 'HEAD').strip()
        for name, subject in (('a.ts', 'feat: child threads'), ('row.ts', SIDEBAR), ('c.ts', 'feat: cite')):
            (source / name).write_text(name + '\n')
            git(source, 'add', name)
            git(source, 'commit', '-qm', subject)
        git(source, 'format-patch', '--quiet', '--no-signature', '--zero-commit', '-o',
            str(self.recipe / 'patches-tt'), base + '..HEAD')
        (self.recipe / 'patches-ios').mkdir()
        (self.recipe / 'patches').mkdir()
        (self.recipe / 'checks.json').write_text(json.dumps({'tests': ['up.test.ts'], 'typecheck': ['apps/web']}))
        (self.recipe / 'checks-tt.json').write_text(json.dumps({'tests': ['own.test.ts', 'row.test.ts']}))
        for name, value in (('RECIPE', self.recipe), ('SHARED', self.recipe / 'patches'),
                            ('OWN_PATCHES', self.recipe / 'patches-tt'), ('IOS_PATCHES', self.recipe / 'patches-ios'),
                            ('OWN_CHECKS', self.recipe / 'checks-tt.json'), ('WITH_IOS', False),
                            ('ALL_OWN', False)):
            patcher = patch.object(customize, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def skip(self, subjects, checks=()):
        (self.recipe / customize.SKIP_OWN).write_text(json.dumps({
            'patches': [{'subject': s, 'reason': 'test'} for s in subjects], 'checks': list(checks)}))

    def subjects(self):
        return [customize.patch_subject(p) for p in customize.own_patches()]

    def test_without_a_skip_file_every_own_patch_applies(self):
        self.assertEqual(self.subjects(), ['feat: child threads', SIDEBAR, 'feat: cite'])

    def test_a_build_leaves_the_skipped_patch_and_its_checks_out(self):
        self.skip([SIDEBAR], checks=['row.test.ts'])
        self.assertEqual(self.subjects(), ['feat: child threads', 'feat: cite'])
        self.assertEqual(customize.check_spec()['tests'], ['up.test.ts', 'own.test.ts'])

    def test_a_port_keeps_every_own_patch_and_check(self):
        self.skip([SIDEBAR], checks=['row.test.ts'])
        with patch.object(customize, 'ALL_OWN', True):
            self.assertEqual(len(customize.own_patches()), 3)
            self.assertEqual(customize.check_spec()['tests'], ['up.test.ts', 'own.test.ts', 'row.test.ts'])

    def test_a_build_that_left_patches_out_never_exports(self):
        # Exporting would rewrite patches-tt/ without the skipped patch.
        self.skip([SIDEBAR])
        with self.assertRaises(customize.Stop):
            customize.export_patches('HEAD', root=self.root / 'out')

    def test_the_marker_carries_port_mode_to_continue_and_checks(self):
        marker = {'target': 'abc', 'allOwn': True}
        with patch.object(customize, 'run_marker', return_value=marker), \
                patch.object(customize, 'git', return_value='abc\n'):
            customize.follow_marker(object())
            self.assertTrue(customize.ALL_OWN)

    def test_an_unmatched_subject_is_reported(self):
        self.skip(['feat: gone'])
        self.assertEqual(customize.unmatched_own_skips(), ['feat: gone'])

    def test_the_skip_file_changes_the_check_lists_and_the_recipe(self):
        self.assertIn(customize.SKIP_OWN, customize.RECIPE_FILES)
        before = customize.check_lists_hash()
        self.skip([SIDEBAR])
        self.assertNotEqual(customize.check_lists_hash(), before)

    def test_an_empty_skip_file_lets_a_port_reuse_the_checks(self):
        self.skip([])
        by_checks = customize.check_lists_hash()
        with patch.object(customize, 'ALL_OWN', True):
            self.assertEqual(customize.check_lists_hash(), by_checks)


    def test_status_names_a_build_older_than_the_covered_nightly(self):
        (self.root / 'covered-nightly.txt').write_text('0.1.14-nightly.20261203.5651\n')
        state = self.root / 'state.json'
        with patch.object(customize, 'REPO', self.root), patch.object(customize, 'STATE', state), \
                patch.object(customize, 'MAC', True), patch.object(customize, 'server_runtime', lambda: None):
            state.write_text(json.dumps({'version': '0.1.14-nightly.20261201.5564'}))
            self.assertEqual(customize.older_builds(), ['the app build (0.1.14-nightly.20261201.5564)'])
            state.write_text(json.dumps({'version': '0.1.14-nightly.20261203.5651'}))
            self.assertEqual(customize.older_builds(), [])

if __name__ == '__main__':
    unittest.main()
