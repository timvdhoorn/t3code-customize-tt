from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ROOT / 'AGENTS.md'
BUDGET_BYTES = 6000
LINK = re.compile(r'\]\((?!https?://|#)([^)#]+)')
CODE_PATH = re.compile(r'`((?:docs|wiki|\.agents)/[A-Za-z0-9_./-]+\.(?:md|py))`')


class AgentsDocTest(unittest.TestCase):
    def test_it_stays_within_the_size_budget(self):
        self.assertLessEqual(len(AGENTS.read_bytes()), BUDGET_BYTES)

    def test_every_linked_path_exists(self):
        text = AGENTS.read_text()
        paths = LINK.findall(text) + CODE_PATH.findall(text)
        self.assertTrue(paths)
        for path in paths:
            self.assertTrue((ROOT / path).exists(), path)


if __name__ == '__main__':
    unittest.main()
