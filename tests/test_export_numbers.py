import importlib.machinery
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader('customize_export_numbers', str(ROOT / 't3code-customize'))
spec = importlib.util.spec_from_loader(loader.name, loader)
customize = importlib.util.module_from_spec(spec)
loader.exec_module(customize)


class ExportNumbersTest(unittest.TestCase):
    """The docs name a patch by its number, so an export keeps the numbers a deleted patch left behind."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name) / 'source'
        self.repo = Path(self.tmp.name) / 'repo'
        self.source.mkdir()
        self.git('init', '-q')
        self.commit('nightly')
        self.target = self.git('rev-parse', 'HEAD').strip()

    def git(self, *args, **kwargs):
        return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *args], cwd=self.source,
                              check=True, capture_output=True, text=True).stdout

    def commit(self, name):
        (self.source / name).write_text(name)
        self.git('add', '.')
        self.git('commit', '-qm', name)

    def export(self, tt, ios, root=None):
        for folder, names in (('patches-tt', tt), ('patches-ios', ios)):
            (self.repo / folder).mkdir(parents=True)
            for name in names:
                (self.repo / folder / name).write_text('old')
        with patch.object(customize, 'REPO', self.repo), \
                patch.object(customize, 'PORT', self.repo / 'patches-port'), \
                patch.object(customize, 'git', self.git), \
                patch.object(customize, 'patches', lambda: []), \
                patch.object(customize, 'own_layers', lambda: [self.repo / 'patches-tt', self.repo / 'patches-ios']), \
                patch.object(customize, 'layer_patches', lambda folder: sorted(folder.glob('*.patch'))), \
                patch.object(customize, 'skipped_own_subjects', lambda: []):
            customize.export_patches(self.target, root=root)

    def names(self, folder, root=None):
        return [p.name for p in sorted(((root or self.repo) / folder).glob('*.patch'))]

    def test_a_gap_stays_and_an_extra_commit_gets_the_next_number(self):
        for name in ('a', 'b', 'c', 'd', 'e', 'f'):
            self.commit(name)
        self.export(['0001-a.patch', '0003-b.patch', '0004-c.patch'], ['0002-d.patch', '0005-e.patch'])
        self.assertEqual(self.names('patches-tt'), ['0001-a.patch', '0003-b.patch', '0004-c.patch'])
        self.assertEqual(self.names('patches-ios'), ['0002-d.patch', '0005-e.patch', '0006-f.patch'])
        self.assertIn('Subject: [PATCH', (self.repo / 'patches-ios/0005-e.patch').read_text())

    def test_a_dry_run_uses_the_numbers_of_the_repo(self):
        for name in ('a', 'b'):
            self.commit(name)
        root = Path(self.tmp.name) / 'dry'
        self.export(['0004-a.patch'], ['0007-b.patch'], root=root)
        self.assertEqual(self.names('patches-tt', root), ['0004-a.patch'])
        self.assertEqual(self.names('patches-ios', root), ['0007-b.patch'])
        self.assertEqual((self.repo / 'patches-tt/0004-a.patch').read_text(), 'old')


if __name__ == '__main__':
    unittest.main()
