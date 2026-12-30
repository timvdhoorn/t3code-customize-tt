"""Files the own patches add must not differ from each other by letter case alone.

macOS ignores case, so `ThreadList.tsx` and `threadList.ts` import as the same module there and the
typecheck fails only on the Macs (iOS build of 2026-12-30)."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODULE = re.compile(r'\.(tsx?|jsx?|mjs|cjs)$')


def clashes(paths):
    seen = {}
    for path in sorted(set(paths)):
        seen.setdefault(MODULE.sub('', path).lower(), set()).add(MODULE.sub('', path))
    return sorted(sorted(names) for names in seen.values() if len(names) > 1)


def touched():
    for folder in ('patches-tt', 'patches-ios'):
        for patch in sorted((ROOT / folder).glob('*.patch')):
            for path in re.findall(r'^\+\+\+ b/(.+)$', patch.read_text(encoding='utf-8'), re.M):
                if MODULE.search(path):
                    yield path


class PatchFileNamesTest(unittest.TestCase):
    def test_finds_a_clash(self):
        self.assertEqual(clashes(['a/ListRow.tsx', 'a/listRow.ts', 'b/listRow.ts']), [['a/ListRow', 'a/listRow']])

    def test_own_patches_have_no_clash(self):
        self.assertEqual(clashes(touched()), [])


if __name__ == '__main__':
    unittest.main()
