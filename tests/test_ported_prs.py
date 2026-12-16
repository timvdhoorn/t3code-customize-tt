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


if __name__ == '__main__':
    unittest.main()
