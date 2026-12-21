import importlib.machinery
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader('customize_ported_prs', str(ROOT / 't3code-customize'))
spec = importlib.util.spec_from_loader(loader.name, loader)
customize = importlib.util.module_from_spec(spec)
loader.exec_module(customize)


class PortedPrsTest(unittest.TestCase):
    def report(self, entry, state):
        with tempfile.TemporaryDirectory() as tmp:
            listed = Path(tmp) / 'ported-prs.json'
            listed.write_text(json.dumps({'repo': 'owner/repo', 'prs': [entry]}))
            gh = subprocess.CompletedProcess([], 0, json.dumps(
                {'state': state, 'headRefOid': 'abc123def456', 'mergeCommit': None}), '')
            lines = []
            with patch.object(customize, 'PORTED_PRS', listed), \
                    patch.object(customize, 'STATE', Path(tmp) / 'state.json'), \
                    patch.object(customize.shutil, 'which', lambda name: '/usr/bin/gh'), \
                    patch.object(customize.subprocess, 'run', lambda *a, **k: gh), \
                    patch.object(customize, 'say', lambda text='': lines.append(text)):
                customize._report_ported_prs()
            return '\n'.join(lines)

    def test_closed_pr_asks_tim(self):
        out = self.report({'patch': 'patches-tt/0017-x.patch', 'pr': 1, 'head': 'abc123def456'}, 'CLOSED')
        self.assertIn('#1 (0017): closed without merging: ask Tim whether to keep the patch', out)

    def test_closed_pr_tim_kept_stops_asking(self):
        entry = {'patch': 'patches-tt/0017-x.patch', 'pr': 1, 'head': 'abc123def456', 'kept': 'Tim, 2026-12-16'}
        out = self.report(entry, 'CLOSED')
        self.assertIn('#1 (0017): closed without merging: kept as our own patch (Tim, 2026-12-16)', out)
        self.assertNotIn('ask Tim', out)

    def test_open_pr_with_current_head(self):
        out = self.report({'patch': 'patches-tt/0025-x.patch', 'pr': 2, 'head': 'abc123def456'}, 'OPEN')
        self.assertIn('#2 (0025): open, ported head is current: keep the patch', out)


class PortedReposTest(unittest.TestCase):
    ENTRY = {'patch': 'patches-tt/0031-feat-web-preview-canvas.patch', 'repo': 'zqkra/preview-canvas',
             'branch': 'main', 'head': '39dac91161a5'}

    def report(self, compare):
        def gh(command, **_):
            if command[:2] == ['gh', 'api'] and '/compare/' in command[2]:
                if compare is None:
                    return subprocess.CompletedProcess(command, 1, '', 'Not Found')
                return subprocess.CompletedProcess(command, 0, json.dumps(compare), '')
            return subprocess.CompletedProcess(command, 0, json.dumps({'name': 'preview-canvas'}), '')
        with tempfile.TemporaryDirectory() as tmp:
            listed = Path(tmp) / 'ported-prs.json'
            listed.write_text(json.dumps({'repo': 'owner/repo', 'prs': [], 'repos': [self.ENTRY]}))
            lines = []
            with patch.object(customize, 'PORTED_PRS', listed), \
                    patch.object(customize.shutil, 'which', lambda name: '/usr/bin/gh'), \
                    patch.object(customize.subprocess, 'run', gh), \
                    patch.object(customize, 'say', lambda text='': lines.append(text)):
                customize._report_ported_prs()
            return '\n'.join(lines)

    def test_current_head_has_nothing_new(self):
        out = self.report({'status': 'identical', 'ahead_by': 0, 'commits': []})
        self.assertIn('zqkra/preview-canvas (0031): ported head is current: nothing new', out)

    def test_new_commits_are_listed(self):
        commits = [{'sha': 'aaaaaaaa1111', 'message': 'Add zoom presets\n\nbody'},
                   {'sha': 'bbbbbbbb2222', 'message': 'Fix pins on scroll'}]
        out = self.report({'status': 'ahead', 'ahead_by': 2, 'commits': commits})
        self.assertIn('zqkra/preview-canvas (0031): 2 new commits on main since 39dac91161a5: port them', out)
        self.assertIn('aaaaaaaa Add zoom presets', out)
        self.assertIn('bbbbbbbb Fix pins on scroll', out)

    def test_rewritten_history_asks_for_a_re_port(self):
        out = self.report(None)
        self.assertIn('ported head 39dac91161a5 is no longer on main (history rewritten): re-port the repo', out)


if __name__ == '__main__':
    unittest.main()
