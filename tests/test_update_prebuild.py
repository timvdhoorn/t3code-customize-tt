import argparse
import importlib.machinery
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader('customize_update_prebuild', str(ROOT / 't3code-customize'))
spec = importlib.util.spec_from_loader(loader.name, loader)
customize = importlib.util.module_from_spec(spec)
loader.exec_module(customize)


class UpdatePrebuildAfterStopTest(unittest.TestCase):
    def run_update(self, failure, background=True, mac=True):
        args = argparse.Namespace(background=background, ios=False, app=None)
        with patch.object(customize, 'MAC', mac), \
                patch.object(customize, 'app_settled', return_value=True), \
                patch.object(customize, 'installed_app'), \
                patch.object(customize, 'cmd_build', side_effect=failure), \
                patch.object(customize, 'prebuild_quietly') as prebuild, \
                patch.object(customize, 'prune_stock_archives'), \
                patch.object(customize, 'notify'), \
                patch.object(customize, 'on_signed_route', return_value=False):
            with self.assertRaises(type(failure)):
                customize.cmd_update(args)
        return prebuild

    def test_a_stopped_build_still_prebuilds_the_downloaded_nightly(self):
        stop = customize.Stop('No copy of T3\'s own 1.0 is kept to rebuild from.')
        self.run_update(stop).assert_called_once()

    def test_a_platform_error_still_prebuilds_the_downloaded_nightly(self):
        self.run_update(customize.PlatformError('boom')).assert_called_once()

    def test_a_foreground_run_does_not_prebuild(self):
        self.run_update(customize.Stop('x'), background=False).assert_not_called()


if __name__ == '__main__':
    unittest.main()
