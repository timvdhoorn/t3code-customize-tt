import importlib.machinery
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader('customize_typechecker', str(ROOT / 't3code-customize'))
spec = importlib.util.spec_from_loader(loader.name, loader)
customize = importlib.util.module_from_spec(spec)
loader.exec_module(customize)


class TypecheckerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name)
        self.bin = self.source / 'node_modules' / '.bin'
        self.bin.mkdir(parents=True)
        (self.bin / 'tsc').write_text('')
        patcher = patch.object(customize, 'SOURCE', self.source)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_uses_tsc_rs_when_installed(self):
        (self.bin / 'tsc-rs').write_text('')
        log = io.StringIO()
        self.assertEqual(customize.typechecker(log), ['tsc-rs'])
        self.assertEqual(log.getvalue(), '')

    def test_windows_shim_counts(self):
        (self.bin / 'tsc-rs.cmd').write_text('')
        self.assertEqual(customize.typechecker(), ['tsc-rs'])

    def test_falls_back_to_tsc_and_logs_it(self):
        log = io.StringIO()
        self.assertEqual(customize.typechecker(log), ['tsc'])
        self.assertIn('typechecking with tsc', log.getvalue())

    def server_typecheck(self, script):
        server = self.source / 'apps' / 'server'
        server.mkdir(parents=True)
        (server / 'package.json').write_text(json.dumps({'scripts': {'typecheck': script}}))

    def test_follows_upstream_to_effect_tsgo_tsrs(self):
        self.server_typecheck('effect-tsgo tsrs --noEmit')
        (self.bin / 'effect-tsgo').write_text('')
        (self.bin / 'tsc-rs').write_text('')
        self.assertEqual(customize.typechecker(), ['effect-tsgo', 'tsrs'])

    def test_effect_tsgo_without_tsrs_script_keeps_tsc_rs(self):
        self.server_typecheck('tsc --noEmit')
        (self.bin / 'effect-tsgo').write_text('')
        (self.bin / 'tsc-rs').write_text('')
        self.assertEqual(customize.typechecker(), ['tsc-rs'])

    def test_follows_the_vite_typecheck_task(self):
        server = self.source / 'apps' / 'server'
        server.mkdir(parents=True)
        (server / 'package.json').write_text(json.dumps({'scripts': {}}))
        (server / 'vite.config.ts').write_text(
            'typecheck: {\n  command: "effect-tsgo tsrs --noEmit",\n},\n')
        (self.bin / 'effect-tsgo').write_text('')
        self.assertEqual(customize.typechecker(), ['effect-tsgo', 'tsrs'])

    def test_follows_the_root_check_script(self):
        (self.source / 'package.json').write_text(
            json.dumps({'scripts': {'check': 'vp run --filter @t3tools/marketing typecheck && effect-tsgo vp check'}}))
        (self.bin / 'effect-tsgo').write_text('')
        (self.bin / 'tsc-rs').write_text('')
        self.assertEqual(customize.typechecker(), ['effect-tsgo', 'tsrs'])

    def test_lint_runs_through_effect_tsgo_like_the_root_check(self):
        self.assertEqual(customize.lint_command(), ['vp', 'lint'])
        (self.source / 'package.json').write_text(
            json.dumps({'scripts': {'check': 'vp run --filter @t3tools/marketing typecheck && effect-tsgo vp check'}}))
        self.assertEqual(customize.lint_command(), ['vp', 'lint'])
        (self.bin / 'effect-tsgo').write_text('')
        self.assertEqual(customize.lint_command(), ['effect-tsgo', 'vp', 'lint'])


if __name__ == '__main__':
    unittest.main()
