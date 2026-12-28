import importlib.machinery
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader('customize_cache_cleanup', str(ROOT / 't3code-customize'))
spec = importlib.util.spec_from_loader(loader.name, loader)
customize = importlib.util.module_from_spec(spec)
loader.exec_module(customize)

DAY = 24 * 3600


class CacheCleanupTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cache = Path(tmp.name) / 'cache'
        self.cache.mkdir()
        patcher = patch.object(customize, 'CACHE', self.cache)
        patcher.start()
        self.addCleanup(patcher.stop)

    def age(self, path, days):
        stamp = time.time() - days * DAY
        os.utime(path, (stamp, stamp))

    def test_work_folders_of_failed_runs_are_removed(self):
        job = self.cache / 'work' / '20261204-101010'
        (job / 'signed').mkdir(parents=True)
        (job / 'signed' / 'app.bin').write_text('x')
        self.age(job, 2)
        customize.clear_cache_leftovers()
        self.assertFalse(job.exists())

    def test_a_work_folder_of_a_run_beside_this_one_stays(self):
        job = self.cache / 'work' / 'ios-20261205-101010'
        job.mkdir(parents=True)
        customize.clear_cache_leftovers()
        self.assertTrue(job.is_dir())

    def test_a_build_that_stops_leaves_no_work_folder(self):
        with self.assertRaises(customize.Stop):
            with customize.work_folder('ios-') as job:
                (job / 'app.bin').write_text('x')
                raise customize.Stop('The checks failed')
        self.assertEqual(list((self.cache / 'work').iterdir()), [])

    def test_nothing_to_clean_is_quiet(self):
        customize.clear_cache_leftovers()
        self.assertEqual(list(self.cache.iterdir()), [])

    def test_old_logs_go_and_recent_logs_stay(self):
        logs = self.cache / 'logs'
        logs.mkdir()
        old, fresh, edge = logs / 'old.log', logs / 'fresh.log', logs / 'edge.log'
        for log, days in ((old, 15), (fresh, 1), (edge, 13)):
            log.write_text('x')
            self.age(log, days)
        folder = logs / 'nested'
        folder.mkdir()
        self.age(folder, 30)
        customize.clear_cache_leftovers()
        self.assertFalse(old.exists())
        self.assertTrue(fresh.exists() and edge.exists())
        self.assertTrue(folder.is_dir())

    def test_a_log_still_written_stays(self):
        logs = self.cache / 'logs'
        logs.mkdir()
        running = logs / 'running.log'
        running.write_text('started')
        self.age(running, 20)
        running.write_text('started, still going')
        customize.clear_cache_leftovers()
        self.assertTrue(running.exists())

    def test_a_run_that_holds_the_lock_keeps_its_work_folder(self):
        job = self.cache / 'work' / '20261204-101010'
        job.mkdir(parents=True)
        with patch.object(customize, 'SOURCE', self.cache / 't3code'), patch.object(customize, 'SYSTEM', 'linux'), \
                patch.object(customize, 'cmd_build', lambda args: None), \
                patch.object(customize, 'acquire_lock', lambda lock, wait=0: False), \
                patch.object(sys, 'argv', ['t3code-customize', 'build']):
            with self.assertRaises(customize.Stop):
                customize.main()
        self.assertTrue(job.is_dir())

    def test_the_run_that_gets_the_lock_clears_old_folders(self):
        job = self.cache / 'work' / '20261204-101010'
        job.mkdir(parents=True)
        self.age(job, 2)
        seen = []
        with patch.object(customize, 'SOURCE', self.cache / 't3code'), patch.object(customize, 'SYSTEM', 'linux'), \
                patch.object(customize, 'MAC', False), \
                patch.object(customize, 'cmd_build', lambda args: seen.append(job.exists())), \
                patch.object(customize, 'report_ported_prs', lambda: None), \
                patch.object(sys, 'argv', ['t3code-customize', 'build']):
            customize.main()
        self.assertEqual(seen, [False])


if __name__ == '__main__':
    unittest.main()
