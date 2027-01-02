import argparse
import contextlib
import json
import os
import plistlib
import importlib.machinery
import importlib.util
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader('customize_unattended', str(ROOT / 't3code-customize'))
spec = importlib.util.spec_from_loader(loader.name, loader)
customize = importlib.util.module_from_spec(spec)
loader.exec_module(customize)


def state_db(path, runs, provider_threads=()):
    """A statev2.sqlite with the projection tables the idle check reads."""
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE orchestration_v2_projection_threads (thread_id TEXT PRIMARY KEY, title TEXT,'
               ' deleted_at TEXT)')
    db.execute('CREATE TABLE orchestration_v2_projection_runs (run_id TEXT PRIMARY KEY, thread_id TEXT,'
               ' status TEXT, payload_json TEXT)')
    db.execute('CREATE TABLE orchestration_v2_projection_provider_threads (provider_thread_id TEXT PRIMARY KEY,'
               ' thread_id TEXT, status TEXT, payload_json TEXT)')
    for index, (title, status, deleted, *payload) in enumerate(runs):
        db.execute('INSERT INTO orchestration_v2_projection_threads VALUES (?, ?, ?)',
                   (f't{index}', title, '2026-10-16' if deleted else None))
        db.execute('INSERT INTO orchestration_v2_projection_runs VALUES (?, ?, ?, ?)',
                   (f'r{index}', f't{index}', status, json.dumps(payload[0] if payload else {})))
    for index, (thread, payload) in enumerate(provider_threads):
        db.execute('INSERT INTO orchestration_v2_projection_provider_threads VALUES (?, ?, ?, ?)',
                   (f'p{index}', thread, 'idle', json.dumps(payload)))
    db.commit()
    db.close()


class SeaNodeVersionTest(unittest.TestCase):
    def source(self, vite_config, package):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__('shutil').rmtree(folder, ignore_errors=True))
        (folder / 'apps/server').mkdir(parents=True)
        (folder / 'apps/server/vite.config.ts').write_text(vite_config)
        (folder / 'package.json').write_text(json.dumps(package))
        return folder

    def test_reads_the_vite_pin_of_older_nightlies(self):
        source = self.source('const SEA_NODE_VERSION = "26.8.2";\n', {'engines': {'node': '24.13.1'}})
        self.assertEqual(customize.sea_node_version(source), '26.8.2')

    def test_falls_back_to_the_exact_engines_node(self):
        source = self.source('const cliNodeVersion = rootPackageJson.engines.node;\n', {'engines': {'node': '26.12.1'}})
        self.assertEqual(customize.sea_node_version(source), '26.12.1')

    def test_a_range_is_no_pin(self):
        source = self.source('', {'engines': {'node': '>=24'}})
        self.assertIsNone(customize.sea_node_version(source))


class BusyThreadsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / 'statev2.sqlite'

    def test_every_live_run_status_counts_as_busy(self):
        statuses = customize.LIVE_RUN_STATUSES + ('queued',)
        state_db(self.db, [(status, status, False) for status in statuses])
        self.assertEqual(customize.busy_threads(self.db), sorted(statuses))

    def test_finished_runs_held_queues_and_deleted_threads_are_idle(self):
        state_db(self.db, [('done', 'completed', False), ('stopped', 'interrupted', False),
                           ('failed', 'failed', False), ('gone', 'running', True),
                           ('held', 'queued', False, {'queueHeld': True})])
        self.assertEqual(customize.busy_threads(self.db), [])

    def test_pending_background_tasks_count_as_busy(self):
        state_db(self.db, [('background', 'completed', False), ('quiet', 'completed', False)],
                 provider_threads=[('t0', {'pendingBackgroundTasks': [{'id': 'b1'}]}),
                                   ('t1', {'pendingBackgroundTasks': []})])
        self.assertEqual(customize.busy_threads(self.db), ['background'])

    def test_no_state_is_idle_only_without_a_server(self):
        self.assertEqual(customize.busy_threads(self.db, server=False), [])
        self.assertEqual(len(customize.busy_threads(self.db, server=True)), 1)
        with patch.object(customize, 'server_runtime', return_value=('1.0-nightly', Path('/x'))):
            self.assertEqual(len(customize.busy_threads(self.db)), 1)

    def test_unreadable_state_counts_as_busy(self):
        self.db.write_text('not a database')
        self.assertEqual(len(customize.busy_threads(self.db)), 1)


class WaitUntilIdleTest(unittest.TestCase):
    def clock(self):
        now = [0]
        return now, (lambda: now[0]), (lambda seconds: now.__setitem__(0, now[0] + seconds))

    def test_waits_while_a_thread_works_then_returns(self):
        now, clock, sleep = self.clock()
        answers = [['Busy thread'], ['Busy thread'], []]
        with patch.object(customize, 'say'):
            customize.wait_until_idle('restart', timeout=600, poll=60, busy=lambda: answers.pop(0),
                                      sleep=sleep, clock=clock)
        self.assertEqual(now[0], 120)
        self.assertEqual(answers, [])

    def test_gives_up_without_restarting_after_the_timeout(self):
        now, clock, sleep = self.clock()
        with patch.object(customize, 'say'), self.assertRaises(customize.Deferred) as raised:
            customize.wait_until_idle('restart', timeout=600, poll=60, busy=lambda: ['Busy thread'],
                                      sleep=sleep, clock=clock)
        self.assertIn('deferred: threads busy', str(raised.exception))
        self.assertGreaterEqual(now[0], 600)


class StageT3UpdateTest(unittest.TestCase):
    def test_t3_update_stages_without_yes_or_a_terminal(self):
        runtimes = [('1.0-nightly', Path('/x')), ('1.1-nightly', Path('/y'))]
        with patch.object(customize, 'server_runtime', side_effect=runtimes), \
                patch.object(customize.subprocess, 'run') as run, patch.object(customize, 'say'), \
                patch.object(customize, 'step'):
            run.return_value.returncode = 0
            self.assertTrue(customize.stage_t3_update())
        argv = run.call_args.args[0]
        self.assertEqual(argv, ['/x/t3', 'update'])
        self.assertIs(run.call_args.kwargs['stdin'], customize.subprocess.DEVNULL)

    def update_env(self, login):
        def run(argv, **kwargs):
            if argv[0] == 'gh':
                return login
            self.env = kwargs['env']
            return customize.subprocess.CompletedProcess(argv, 0, '', '')
        environment = {k: v for k, v in os.environ.items() if k not in ('GH_TOKEN', 'GITHUB_TOKEN')}
        with patch.object(customize, 'server_runtime', return_value=('1.0-nightly', Path('/x'))), \
                patch.dict(customize.os.environ, environment, clear=True), \
                patch.object(customize.shutil, 'which', return_value='/usr/bin/gh'), \
                patch.object(customize.subprocess, 'run', run), patch.object(customize, 'say'), \
                patch.object(customize, 'step'):
            customize.stage_t3_update()
        return self.env

    def test_t3_update_uses_the_gh_login_against_the_anonymous_rate_limit(self):
        done = customize.subprocess.CompletedProcess
        self.assertEqual(self.update_env(done([], 0, 'login-of-gh\n', '')).get('GH_TOKEN'), 'login-of-gh')
        self.assertNotIn('GH_TOKEN', self.update_env(done([], 1, '', 'not logged in')))

    def test_reports_no_change_when_already_newest(self):
        with patch.object(customize, 'server_runtime', return_value=('1.0-nightly', Path('/x'))), \
                patch.object(customize.subprocess, 'run') as run, patch.object(customize, 'say'), \
                patch.object(customize, 'step'):
            run.return_value.returncode = 0
            self.assertFalse(customize.stage_t3_update())


class RestartTest(unittest.TestCase):
    def test_a_thread_that_starts_just_before_the_restart_defers_it(self):
        with patch.object(customize, 'systemctl') as systemctl, self.assertRaises(customize.Deferred):
            customize.restart_service('restart', busy=lambda: ['New thread'])
        self.assertNotIn(('restart', customize.SERVICE_UNIT), [c.args for c in systemctl.call_args_list])

    def test_idle_restarts_after_reloading_the_unit(self):
        with patch.object(customize, 'systemctl') as systemctl:
            customize.restart_service('restart', busy=lambda: [])
        self.assertEqual([c.args for c in systemctl.call_args_list],
                         [('daemon-reload',), ('restart', customize.SERVICE_UNIT)])

    def test_rollback_does_not_restart_a_server_that_threads_use(self):
        restarts = []
        with patch.object(customize, 'restart_service'), patch.object(customize, 'server_healthy', return_value=False), \
                patch.object(customize, 'restore_server_stock') as restore, \
                patch.object(customize, 'systemctl', side_effect=lambda *a: restarts.append(a) or
                             argparse.Namespace(returncode=0)), \
                patch.object(customize, 'busy_threads', return_value=['Busy']), \
                patch.object(customize, 'say'), patch.object(customize, 'step'), self.assertRaises(customize.Stop):
            customize.restart_server(Path('/x'))
        restore.assert_called_once()
        self.assertNotIn(('restart', customize.SERVICE_UNIT), restarts)


class OwedRestartTest(unittest.TestCase):
    """A restart deferred after the files were swapped must happen on the next run."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.runtime = Path(tmp.name)
        for name, value in (('OWED_RESTART', self.runtime / '.owed'), ('T3_RESTART_PENDING', self.runtime / '.rp'),
                            ('RESTART_LOCK', self.runtime / 'restart-lock')):
            patcher = patch.object(customize, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def run_server(self, mark_version='1.1-nightly'):
        args = argparse.Namespace(no_restart=False, no_pull=True, resume=False, t3_update=False, force=False)
        with patch.object(customize, 'MAC', False), patch.object(customize, 'inside_t3_agent', return_value=False), \
                patch.object(customize, 'server_runtime', return_value=('1.1-nightly', self.runtime)), \
                patch.object(customize, 'server_installing', return_value=False), \
                patch.object(customize, 'recipe_hash', return_value='r'), \
                patch.object(customize, 'load', return_value={'version': mark_version, 'recipe': 'r'}), \
                patch.object(customize, 'wait_until_idle') as gate, \
                patch.object(customize, 'restart_server') as restart, patch.object(customize, 'say'):
            customize.cmd_server(args)
        return gate, restart

    def test_up_to_date_without_an_owed_restart_does_nothing(self):
        gate, restart = self.run_server()
        restart.assert_not_called()

    def test_a_deferred_restart_is_retried_when_the_build_is_already_installed(self):
        customize.OWED_RESTART.write_text('x')
        gate, restart = self.run_server()
        gate.assert_called_once()
        restart.assert_called_once()

    def test_a_version_t3_update_staged_is_restarted_onto(self):
        customize.T3_RESTART_PENDING.write_text('1.1-nightly\n')
        self.assertTrue(customize.restart_owed('1.1-nightly'))
        # A marker for another version is not cleared by a restart, so it does not count.
        self.assertFalse(customize.restart_owed('1.2-nightly'))

    def test_the_owed_restart_stays_until_a_restart_happened(self):
        with patch.object(customize, 'restart_service', side_effect=customize.Deferred('busy')), \
                patch.object(customize, 'step'), self.assertRaises(customize.Deferred):
            customize.restart_server(self.runtime)
        self.assertTrue(customize.OWED_RESTART.exists())
        with patch.object(customize, 'restart_service'), patch.object(customize, 'server_healthy', return_value=True), \
                patch.object(customize, 'step'):
            customize.restart_server(self.runtime)
        self.assertFalse(customize.OWED_RESTART.exists())


class RunningVersionsTest(unittest.TestCase):
    """Which version folders the service's processes execute, read from its cgroup."""

    def test_reads_the_exes_of_every_process_in_the_unit_cgroup(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            home = tmp / 'home'
            exes = {'11': home / 'runtime/versions/1.0-nightly/t3 (deleted)',
                    '12': home / 'runtime/versions/1.1-nightly/resource-monitor/t3-resource-monitor',
                    '13': tmp / 'tools/cloudflared'}
            group = tmp / 'cg/app.slice/t3code.service'
            group.mkdir(parents=True)
            (group / 'cgroup.procs').write_text('11\n12\n13\n99\n')
            shown = argparse.Namespace(returncode=0, stdout='/app.slice/t3code.service\n')
            with patch.object(customize, 'T3_HOME', home), patch.object(customize, 'CGROUP_ROOT', tmp / 'cg'), \
                    patch.object(customize, 'systemctl', return_value=shown), \
                    patch.object(customize.os, 'readlink',
                                 side_effect=lambda path: str(exes[path.split('/')[2]]) if path.split('/')[2] in exes
                                 else (_ for _ in ()).throw(OSError())):
                self.assertEqual(customize.running_versions(), {'1.0-nightly', '1.1-nightly'})
                self.assertTrue(customize.service_runs('1.0-nightly'))
                self.assertFalse(customize.service_runs('1.2-nightly'))

    def test_unreadable_means_unknown_and_counts_as_running(self):
        shown = argparse.Namespace(returncode=1, stdout='')
        with patch.object(customize, 'systemctl', return_value=shown):
            self.assertIsNone(customize.running_versions())
            self.assertTrue(customize.service_runs('1.2-nightly'))


STAGE_SERVER_BUILD = customize.stage_server_build


class ServerRunLockTest(unittest.TestCase):
    """A server run holds the checkout lock only while it uses the checkout, and of two runs that
    wait for idle threads at once only the newest staged build is swapped in."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / 'versions/1.1-nightly'
        (self.folder / 'client').mkdir(parents=True)
        (self.folder / 'client/index.js').write_text('')
        (self.folder / 't3').write_text('stock')
        self.checkout_lock = self.root / 'lock'
        self.runtime = ('1.1-nightly', self.folder)
        self.installed = []
        self.events = []
        # The service runs this folder's version unless a test says it still runs an older one.
        self.running = {'1.1-nightly'}
        patcher = patch.object(customize, 'running_versions', side_effect=lambda: self.running)
        patcher.start()
        self.addCleanup(patcher.stop)
        for name, value in (('CACHE', self.root / 'cache'), ('RESTART_LOCK', self.root / 'restart-lock'),
                            ('OWED_RESTART', self.root / '.owed'), ('T3_RESTART_PENDING', self.root / '.rp'),
                            ('MAC', False)):
            patcher = patch.object(customize, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def checkout_lock_free(self):
        return self.lock_free(self.checkout_lock)

    def stage(self, folder, version):
        (folder / 't3.customize-new').write_text('customized')
        (folder / 'client.customize-new').mkdir(exist_ok=True)
        return customize.mark_staged(folder, version)

    def lock_free(self, path):
        import fcntl
        with path.open('a+') as other:
            try:
                fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return False
            fcntl.flock(other, fcntl.LOCK_UN)
            return True

    def install(self, folder, version, commit, recipe):
        self.events.append('install')
        self.installed.append(recipe)
        (folder / customize.STAGED_MARK).unlink()
        customize.save(folder / customize.SERVER_MARK, {'version': version, 'recipe': recipe})

    def run_server(self, gate=lambda action: None, recipe='r', ported=False, restart=None, no_restart=False):
        on_restart = restart
        """One cmd_server with a fresh build, holding the checkout lock as main() does. recipe=None
        keeps the real recipe_hash."""
        import fcntl
        args = argparse.Namespace(no_restart=no_restart, no_pull=True, resume=False, t3_update=False, force=False)
        lock = self.checkout_lock.open('a+')
        self.addCleanup(lock.close)
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        customize.CHECKOUT_LOCK = lock
        self.addCleanup(setattr, customize, 'CHECKOUT_LOCK', None)
        recipes = patch.object(customize, 'recipe_hash', return_value=recipe) if recipe else contextlib.nullcontext()
        with patch.object(customize, 'inside_t3_agent', return_value=False), \
                patch.object(customize, 'server_runtime', side_effect=lambda: self.runtime), \
                patch.object(customize, 'server_installing', return_value=False), recipes, \
                patch.object(customize, 'public_config_from', return_value=dict(customize.PUBLIC_CONFIG)), \
                patch.object(customize, 'ensure_node'), patch.object(customize, 'build_env', return_value={}), \
                patch.object(customize, 'ensure_commit', return_value='abc'), \
                patch.object(customize, 'apply_patches', return_value=ported), \
                patch.object(customize, 'export_patches'), patch.object(customize, 'publish_port'), \
                patch.object(customize, 'publish_cover') as self.cover, \
                patch.object(customize, 'git', return_value='head'), \
                patch.object(customize, 'build_rewrites_discarded', contextlib.nullcontext), \
                patch.object(customize, 'build_server'), \
                patch.object(customize, 'stage_server_build', side_effect=self.stage), \
                patch.object(customize, 'wait_until_idle',
                             side_effect=lambda action: self.events.append('wait') or gate(action)), \
                patch.object(customize, 'install_server_build', side_effect=self.install), \
                patch.object(customize, 'restart_server',
                             side_effect=lambda *a: self.events.append('restart') or (on_restart and on_restart(*a))) as restart, \
                patch.object(customize, 'say'), patch.object(customize, 'step'):
            result = customize.cmd_server(args)
        return result, restart

    def test_a_version_the_service_does_not_run_yet_is_installed_before_the_idle_wait(self):
        self.running = {'1.0-nightly'}  # `t3 update` staged 1.1; the process still runs 1.0
        result, restart = self.run_server()
        self.assertTrue(result)
        self.assertEqual(self.events, ['install', 'wait', 'restart'])
        self.assertEqual(self.installed, ['r'])

    def test_the_version_the_service_runs_is_installed_only_after_the_idle_wait(self):
        result, restart = self.run_server()
        self.assertEqual(self.events, ['wait', 'install', 'restart'])

    def test_an_unreadable_service_counts_as_running_the_version(self):
        self.running = None
        self.run_server()
        self.assertEqual(self.events, ['wait', 'install', 'restart'])

    def test_a_stopped_service_installs_early(self):
        self.running = set()
        self.run_server()
        self.assertEqual(self.events, ['install', 'wait', 'restart'])

    def test_no_restart_installs_once_and_never_waits(self):
        self.running = {'1.0-nightly'}
        self.run_server(no_restart=True)
        self.assertEqual(self.events, ['install'])

    def test_a_crash_restart_during_the_wait_already_runs_the_early_install(self):
        self.running = {'1.0-nightly'}
        result, restart = self.run_server(gate=lambda action: setattr(self, 'running', {'1.1-nightly'}))
        self.assertFalse(result and 'restart' in self.events)
        self.assertEqual(self.events, ['install', 'wait'])

    def test_server_off_during_the_wait_is_not_undone_by_an_early_install(self):
        self.running = {'1.0-nightly'}

        def off(action):
            with customize.restart_lock():
                customize.discard_staged(self.folder)
                (self.folder / customize.SERVER_MARK).unlink()

        result, restart = self.run_server(gate=off)
        self.assertFalse(result)
        self.assertEqual(self.events, ['install', 'wait'])

    def test_a_newer_run_replacing_the_early_install_restarts_instead(self):
        self.running = {'1.0-nightly'}
        newer = []

        def gate(action):
            if not newer:
                newer.append(self.run_server(recipe='newer'))

        result, restart = self.run_server(gate=gate, recipe='older')
        # The newer run installed and restarted; the older one finds a recipe that is not its own.
        self.assertFalse(result)
        self.assertEqual(self.events.count('restart'), 1)

    def test_t3_moving_on_during_the_wait_skips_the_restart(self):
        self.running = {'1.0-nightly'}

        def moved(action):
            self.runtime = ('1.2-nightly', self.root / 'versions/1.2-nightly')

        result, restart = self.run_server(gate=moved)
        self.assertFalse(result)
        self.assertEqual(self.events, ['install', 'wait'])

    def test_a_newer_t3_before_staging_installs_nothing_early(self):
        self.running = {'1.0-nightly'}
        with patch.object(customize, 'still_newest', return_value=False):
            result, restart = self.run_server()
        self.assertEqual(self.events, ['wait'])
        self.assertEqual(self.installed, [])

    def test_a_port_can_take_the_checkout_lock_while_the_server_run_waits_for_idle(self):
        free = []
        result, restart = self.run_server(gate=lambda action: free.append(self.checkout_lock_free()))
        self.assertEqual(free, [True])
        self.assertTrue(result)
        self.assertEqual(self.installed, ['r'])
        restart.assert_called_once()

    def test_a_clean_apply_advances_the_covered_nightly(self):
        self.run_server()
        self.cover.assert_called_once()
        self.assertEqual(self.cover.call_args.args[1], '1.1-nightly')

    def test_a_port_publishes_itself_and_does_not_cover(self):
        self.run_server(ported=True)  # the port PR carries covered-nightly.txt
        self.cover.assert_not_called()

    def test_the_restart_lock_is_free_while_the_server_run_waits_for_idle(self):
        free = []
        self.run_server(gate=lambda action: free.append(self.lock_free(customize.RESTART_LOCK)))
        self.assertEqual(free, [True])

    def test_the_recorded_recipe_is_the_one_built_even_if_a_port_changes_the_patches_meanwhile(self):
        repo = self.root / 'repo'
        for folder in ('patches', 'patches-tt'):
            (repo / folder).mkdir(parents=True)
        for name in ('checks.json', 'checks-tt.json', customize.NAME, 'platform_support.py'):
            (repo / name).write_text(name)
        (repo / 'patches-tt/0001-a.patch').write_text('ported')
        with patch.object(customize, 'REPO', repo), patch.object(customize, 'WITH_IOS', False):
            built = customize.recipe_hash()

            def gate(action):
                # A port that got the checkout lock during the wait commits newer patches.
                (repo / 'patches-tt/0002-b.patch').write_text('newer port')

            self.run_server(gate=gate, recipe=None, ported=True)
            self.assertNotEqual(customize.recipe_hash(), built)
        self.assertEqual(self.installed, [built])

    def test_a_deferred_restart_in_the_swap_releases_the_restart_lock_and_leaves_the_owed_marker(self):
        def deferred(folder, action):
            customize.OWED_RESTART.write_text('x')
            raise customize.Deferred('busy')

        with self.assertRaises(customize.Deferred):
            self.run_server(restart=deferred)
        self.assertEqual(self.installed, ['r'])
        self.assertTrue(self.lock_free(customize.RESTART_LOCK))
        self.assertTrue(customize.OWED_RESTART.exists())

    def real_stage(self, version='1.1-nightly', probe_ok=True, copy_fails=False):
        """stage_server_build itself, from a fake build in a fake checkout."""
        source = self.root / 'source'
        (source / 'apps/server/dist-exe').mkdir(parents=True, exist_ok=True)
        (source / 'apps/server/dist/client').mkdir(parents=True, exist_ok=True)
        (source / 'apps/server/dist-exe/t3').write_text('newer build')
        probe = argparse.Namespace(returncode=0 if probe_ok else 1, stdout=version if probe_ok else '', stderr='crash')

        def copytree(*args, **kwargs):
            raise OSError('disk full')

        with patch.object(customize, 'SOURCE', source), patch.object(customize.subprocess, 'run', return_value=probe), \
                patch.object(customize.shutil, 'copytree', copytree) if copy_fails else contextlib.nullcontext(), \
                customize.restart_lock():
            # The real one, also while run_server has patched it for the waiting run.
            return STAGE_SERVER_BUILD(self.folder, version)

    def test_a_waiter_does_not_install_files_a_newer_run_failed_to_stage(self):
        result, restart = self.run_server(gate=lambda action: self.assertRaises(customize.Stop, self.real_stage,
                                                                                 probe_ok=False))
        self.assertFalse(result)
        restart.assert_not_called()
        self.assertEqual(self.installed, [])

    def test_a_waiter_does_not_install_files_a_newer_run_copied_only_half(self):
        result, restart = self.run_server(gate=lambda action: self.assertRaises(OSError, self.real_stage,
                                                                                 copy_fails=True))
        self.assertFalse(result)
        restart.assert_not_called()
        self.assertEqual(self.installed, [])
        # The half-copied binary is there, but nothing marks it as anyone's to install.
        self.assertEqual((self.folder / 't3.customize-new').read_text(), 'newer build')
        self.assertFalse((self.folder / customize.STAGED_MARK).exists())

    def test_a_staged_build_is_marked_only_once_its_probe_passed(self):
        token = self.real_stage()
        self.assertEqual(customize.load(self.folder / customize.STAGED_MARK, {}).get('token'), token)
        with self.assertRaises(customize.Stop):
            self.real_stage(probe_ok=False)
        self.assertFalse((self.folder / customize.STAGED_MARK).exists())

    def test_yield_messages_name_the_actual_cause(self):
        cases = []
        with patch.object(customize, 'say', cases.append):
            token = self.stage(self.folder, '1.1-nightly')
            with patch.object(customize, 'server_runtime', return_value=None):
                self.assertFalse(customize.still_newest(self.folder, '1.1-nightly', token))
            token = self.stage(self.folder, '1.1-nightly')
            with patch.object(customize, 'server_runtime', return_value=self.runtime):
                customize.discard_staged(self.folder)
                self.assertFalse(customize.still_newest(self.folder, '1.1-nightly', token))
                self.stage(self.folder, '1.1-nightly')
                self.assertFalse(customize.still_newest(self.folder, '1.1-nightly', token))
        self.assertIn('Could not read the service state', cases[0])
        self.assertIn('server-off or a failed run', cases[1])
        self.assertIn('A newer run staged', cases[2])

    def test_the_checkout_lock_is_held_while_the_build_runs(self):
        held = []
        original = self.stage
        # Staging copies the build out of the checkout, the last step that reads it.
        self.stage = lambda folder, version: held.append(not self.checkout_lock_free()) or original(folder, version)
        self.run_server()
        self.assertEqual(held, [True])

    def test_of_two_waiters_only_the_newest_staged_build_is_swapped_in(self):
        newer = []

        def gate(action):
            # While the older run waits for idle, a newer one builds, stages, waits and swaps.
            if not newer:
                newer.append(self.run_server(recipe='newer'))

        result, restart = self.run_server(gate=gate, recipe='older')
        self.assertFalse(result)
        restart.assert_not_called()
        self.assertTrue(newer[0][0])
        self.assertEqual(self.installed, ['newer'])

    def test_an_older_waiter_yields_to_a_build_staged_over_it(self):
        def gate(action):
            customize.mark_staged(self.folder, '1.1-nightly')

        result, restart = self.run_server(gate=gate)
        self.assertFalse(result)
        restart.assert_not_called()
        self.assertEqual(self.installed, [])

    def test_a_waiter_yields_and_cleans_up_when_t3_moved_to_another_version(self):
        other = self.root / 'versions/1.2-nightly'
        other.mkdir(parents=True)

        def gate(action):
            self.runtime = ('1.2-nightly', other)

        result, restart = self.run_server(gate=gate)
        self.assertFalse(result)
        restart.assert_not_called()
        self.assertEqual(self.installed, [])
        self.assertFalse((self.folder / 't3.customize-new').exists())
        self.assertFalse((self.folder / customize.STAGED_MARK).exists())

    def test_server_off_drops_a_staged_build_so_a_waiter_cannot_swap_it_in(self):
        self.stage(self.folder, '1.1-nightly')
        token = customize.mark_staged(self.folder, '1.1-nightly')
        args = argparse.Namespace(no_restart=True)
        with patch.object(customize, 'server_runtime', return_value=self.runtime), \
                patch.object(customize, 'restore_server_stock'), patch.object(customize, 'say'):
            customize.cmd_server_off(args)
            self.assertFalse(customize.still_newest(self.folder, '1.1-nightly', token))
        self.assertFalse((self.folder / 't3.customize-new').exists())

    def test_the_owed_restart_waits_for_idle_without_the_checkout_lock(self):
        import fcntl
        customize.OWED_RESTART.write_text('x')
        lock = self.checkout_lock.open('a+')
        self.addCleanup(lock.close)
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        customize.CHECKOUT_LOCK = lock
        self.addCleanup(setattr, customize, 'CHECKOUT_LOCK', None)
        free = []
        args = argparse.Namespace(no_restart=False, no_pull=True, resume=False, t3_update=False, force=False)
        with patch.object(customize, 'inside_t3_agent', return_value=False), \
                patch.object(customize, 'server_runtime', return_value=self.runtime), \
                patch.object(customize, 'server_installing', return_value=False), \
                patch.object(customize, 'recipe_hash', return_value='r'), \
                patch.object(customize, 'load', return_value={'version': '1.1-nightly', 'recipe': 'r'}), \
                patch.object(customize, 'wait_until_idle', side_effect=lambda a: free.append(self.checkout_lock_free())), \
                patch.object(customize, 'restart_server') as restart, patch.object(customize, 'say'):
            customize.cmd_server(args)
        self.assertEqual(free, [True])
        restart.assert_called_once()


class InsideT3AgentTest(unittest.TestCase):
    """A run that waits for idle threads must notice it is part of a T3 agent's turn."""

    def inside(self, cgroup, env=None):
        with tempfile.NamedTemporaryFile('w') as proc:
            proc.write(cgroup)
            proc.flush()
            with patch.object(customize, 'PROC_CGROUP', Path(proc.name)), patch.dict(customize.os.environ, env or {}):
                if not env:
                    customize.os.environ.pop('T3_BOOT_SERVICE_UNIT', None)
                return customize.inside_t3_agent()

    def test_an_agent_scope_in_the_t3_agents_slice_is_inside(self):
        self.assertTrue(self.inside('0::/user.slice/user-1000.slice/user@1000.service/app.slice/app-t3code.slice/'
                                    'app-t3code-agents.slice/app-t3code-agents-0123456789ab.slice/t3code-claude-1.scope\n'))

    def test_the_t3_service_itself_is_inside(self):
        self.assertTrue(self.inside('0::/user.slice/user-1000.slice/user@1000.service/app.slice/t3code.service\n'))

    def test_the_service_environment_is_inside_whatever_the_cgroup(self):
        self.assertTrue(self.inside('0::/user.slice/session-3.scope\n', {'T3_BOOT_SERVICE_UNIT': 't3code.service'}))

    def test_a_transient_unit_of_this_tool_and_a_terminal_are_outside(self):
        # What publish_port's detached fleet and the detached fleet itself run in.
        self.assertFalse(self.inside('0::/user.slice/user-1000.slice/user@1000.service/app.slice/'
                                     't3code-customize-fleet.service\n'))
        self.assertFalse(self.inside('0::/user.slice/user-1000.slice/session-3.scope\n'))


class FleetDetachTest(unittest.TestCase):
    def fleet(self, inside=True, mac=False, active=False, started=0, foreground=False, interactive=True, env=None):
        args = argparse.Namespace(foreground=foreground, no_pull=True, only=None)
        calls, lines = [], []

        def run(argv, **kwargs):
            calls.append(argv)
            return argparse.Namespace(returncode=started, stderr='no bus', stdout='')

        with patch.object(customize, 'MAC', mac), patch.object(customize, 'inside_t3_agent', return_value=inside), \
                patch.object(customize, 'interactive', return_value=interactive), \
                patch.object(customize.shutil, 'which', return_value='/usr/bin/systemd-run'), \
                patch.object(customize, 'systemctl', return_value=argparse.Namespace(returncode=0 if active else 3)), \
                patch.object(customize.subprocess, 'run', run), patch.object(customize, 'say', lines.append), \
                patch.object(customize.sys, 'argv', ['t3code-customize', 'fleet', '--only', 'devbox1']), \
                patch.dict(customize.os.environ, env or {}), \
                patch.object(customize, 'load', side_effect=customize.Stop('ran inline')) as inline:
            try:
                customize.cmd_fleet(args)
            except customize.Stop:
                pass
        return calls, lines, inline.called

    def test_inside_an_agent_fleet_reruns_itself_in_its_own_unit_and_returns(self):
        calls, lines, inline = self.fleet()
        self.assertFalse(inline)
        argv = calls[0]
        self.assertEqual(argv[:5], ['systemd-run', '--user', '--collect', '--unit', 't3code-customize-fleet'])
        self.assertEqual(argv[-5:], [str(customize.REPO / customize.NAME), 'fleet', '--only', 'devbox1', '--foreground'])
        self.assertIn('journalctl --user -u t3code-customize-fleet', lines[-1])

    def test_an_active_fleet_unit_is_pointed_at_instead_of_started_twice(self):
        calls, lines, inline = self.fleet(active=True)
        self.assertEqual(calls, [])
        self.assertFalse(inline)
        self.assertIn('already going', lines[-1])

    def test_outside_an_agent_or_in_the_foreground_it_runs_inline(self):
        for options in ({'inside': False}, {'foreground': True}, {'env': {'T3CODE_CUSTOMIZE_FOREGROUND': '1'}}):
            calls, lines, inline = self.fleet(**options)
            self.assertEqual(calls, [], options)
            self.assertTrue(inline, options)

    def test_when_systemd_run_fails_it_runs_inline_and_warns(self):
        calls, lines, inline = self.fleet(started=1)
        self.assertTrue(inline)
        self.assertIn('Do not wait on it in this turn', lines[-1])

    def test_on_macos_it_runs_inline_with_the_warning(self):
        calls, lines, inline = self.fleet(mac=True, inside=False, interactive=False)
        self.assertEqual(calls, [])
        self.assertTrue(inline)
        self.assertIn('do not wait on this fleet', lines[0])
        calls, lines, inline = self.fleet(mac=True, inside=False, interactive=True)
        self.assertEqual(lines, [])


class AcquireLockTest(unittest.TestCase):
    def test_waits_for_a_held_lock_and_names_the_holder(self):
        now = [0]
        calls = []

        def flock(lock, mode):
            calls.append(now[0])
            if now[0] < 60:
                raise BlockingIOError

        lines = []
        with tempfile.TemporaryFile('a+') as lock, patch('fcntl.flock', flock), \
                patch.object(customize, 'say', lines.append):
            lock.write('pid 1, t3code-customize ios, since 21:43:36\n')
            self.assertTrue(customize.acquire_lock(lock, wait=1800, sleep=lambda s: now.__setitem__(0, now[0] + s),
                                                   clock=lambda: now[0]))
        self.assertEqual(calls[-1], 60)
        self.assertIn('t3code-customize ios', lines[0])

    def test_gives_up_after_the_wait(self):
        now = [0]

        def flock(lock, mode):
            raise BlockingIOError

        with tempfile.TemporaryFile('a+') as lock, patch('fcntl.flock', flock), patch.object(customize, 'say'):
            self.assertFalse(customize.acquire_lock(lock, wait=1800, sleep=lambda s: now.__setitem__(0, now[0] + s),
                                                    clock=lambda: now[0]))
        self.assertGreaterEqual(now[0], 1800)


PATCH = '''From 0000000000000000000000000000000000000000 Mon Sep 17 00:00:00 2001
Subject: [PATCH 1/2] feat: thing

---
 a.ts | 2 ++
diff --git a/a.ts b/a.ts
index 1111111..2222222 100644
--- a/a.ts
+++ b/a.ts
@@ -{line},3 +{line},5 @@ {context}
 const before = 1;
+// {comment}
+const added = {value};
-const removed = 2;
 const after = 3;
'''

SECOND_FILE = '''diff --git a/b.ts b/b.ts
index 3333333..4444444 100644
--- a/b.ts
+++ b/b.ts
@@ -1,1 +1,2 @@
 keep();
+other();
'''


def patch_text(line=10, context='function f() {', comment='why', value=1):
    return PATCH.format(line=line, context=context, comment=comment, value=value)


class MergeDecisionTest(unittest.TestCase):
    def sets(self, text, extra=None):
        sets = {('patches-tt', '0001'): text}
        sets.update(extra or {})
        return sets

    def same(self, before, after):
        return customize.code_unchanged(self.sets(before), self.sets(after))

    def test_moved_context_and_comments_keep_the_code(self):
        self.assertTrue(self.same(patch_text(), patch_text(line=42, context='function g() {', comment='reworded')))

    def test_a_changed_code_line_is_not_merged(self):
        self.assertFalse(self.same(patch_text(), patch_text(value=2)))

    def test_an_added_or_dropped_patch_is_not_merged(self):
        before = self.sets(patch_text())
        after = self.sets(patch_text(), {('patches-tt', '0002'): patch_text()})
        self.assertFalse(customize.code_unchanged(before, after))
        self.assertFalse(customize.code_unchanged(after, before))

    def test_reordered_lines_or_files_are_not_merged(self):
        swapped = patch_text().replace('+const added = 1;\n-const removed = 2;\n', '-const removed = 2;\n+const added = 1;\n')
        self.assertFalse(self.same(patch_text(), swapped))
        self.assertFalse(self.same(patch_text() + SECOND_FILE, SECOND_FILE + patch_text()))
        # The same lines moved to another file are another change.
        self.assertFalse(self.same(patch_text(), patch_text().replace('a.ts', 'c.ts')))

    def test_hash_lines_are_code(self):
        self.assertFalse(self.same(patch_text(comment='x'), patch_text(comment='x').replace('+// x', '+#private = 1;')))

    def test_code_lines_starting_with_plus_plus_or_minus_minus_count(self):
        before = patch_text().replace('+const added = 1;', '++count;')
        self.assertIn('++count;', [line for _, lines in customize.code_lines(before) for line in lines])
        self.assertFalse(self.same(before, patch_text().replace('+const added = 1;', '+--count;')))

    def test_code_after_a_closed_comment_counts(self):
        self.assertFalse(self.same(patch_text(comment='x'), patch_text(comment='x').replace('+// x', '+/* x */ run();')))
        self.assertTrue(self.same(patch_text(comment='x').replace('+// x', '+/** x */'),
                                  patch_text(comment='x').replace('+// x', '+/* y */')))

    def test_star_lines_are_comments_only_inside_a_block(self):
        block = patch_text(comment='x').replace('+// x', '+/**\n+ * x\n+ */')
        reworded = patch_text(comment='x').replace('+// x', '+/**\n+ * y\n+ */')
        self.assertTrue(self.same(block, reworded))
        self.assertFalse(self.same(patch_text(comment='x'), patch_text(comment='x').replace('+// x', '+* ptr;')))

    def test_binary_or_mode_changes_are_not_merged(self):
        binary = patch_text() + 'diff --git a/i.png b/i.png\nindex 1..2 100644\nGIT binary patch\nliteral 1\n'
        mode = patch_text() + 'diff --git a/run.sh b/run.sh\nold mode 100644\nnew mode 100755\n'
        self.assertFalse(self.same(binary, binary))
        self.assertFalse(self.same(mode, mode))

    def test_shared_patches_compare_against_patches_when_there_was_no_port(self):
        folders = {'patches': {'0001-a.patch': 'x', 'base.txt': 'b'}, 'patches-port': {}, 'patches-tt': {},
                   'patches-ios': {}}
        self.assertEqual(customize.patch_sets(folders.get), {('shared', '0001'): 'x'})

    def test_merges_only_when_checks_ran_and_code_is_unchanged(self):
        calls = []

        def repo_run(*args, check=True):
            calls.append(args[:3])
            return 'https://github.com/o/r/pull/9' if args[:3] == ('gh', 'pr', 'view') else ''

        cases = ((True, True, [], True), (True, False, [], False), (False, True, [], False),
                 (True, True, ['checks-tt.json'], False), (True, True, ['t3code-customize'], False))
        for checked, code_same, other, merged in cases:
            calls.clear()
            with tempfile.TemporaryDirectory() as cache, \
                    patch.object(customize, 'CACHE', Path(cache)), \
                    patch.object(customize, 'patch_sets', return_value={}), \
                    patch.object(customize, 'port_changes', return_value=(['patches-tt/0001-a.patch'], other)), \
                    patch.object(customize, 'port_branch', return_value='port/nightly-1.0-nightly'), \
                    patch.object(customize, 'code_unchanged', return_value=code_same), \
                    patch.object(customize, 'repo_run', repo_run), \
                    patch.object(customize.subprocess, 'run') as run, \
                    patch.object(customize.shutil, 'copy2'), \
                    patch.object(customize.shutil, 'which', return_value='/usr/bin/gh'), \
                    patch.object(customize, 'spawn_detached') as spawn, \
                    patch.object(customize, 'REPO', Path(cache)):
                for path in ['.git/HEAD', 'patches-tt/0001-a.patch'] + other:
                    (Path(cache) / path).parent.mkdir(parents=True, exist_ok=True)
                    (Path(cache) / path).write_text('x')
                url, did_merge = customize._publish_port('1.0-nightly', checked=checked)
            self.assertEqual(url, 'https://github.com/o/r/pull/9')
            self.assertEqual(did_merge, merged, (checked, code_same, other))
            self.assertEqual(('gh', 'pr', 'merge') in calls, merged)
            self.assertEqual(spawn.called, merged)
            staged = [c.args[0][-1] for c in run.call_args_list if c.args[0][:2] == ['git', 'add']]
            self.assertEqual(staged, ['patches-tt/0001-a.patch'] + [p for p in other if p in customize.CHECK_FILES])
            if merged:
                self.assertIn('--wait-lock', spawn.call_args.args[0])

    def test_untracked_files_outside_the_patch_folders_do_not_block_a_merge(self):
        with tempfile.TemporaryDirectory() as repo:
            def git(*args):
                subprocess.run(['git', *args], cwd=repo, check=True, capture_output=True)
            git('init', '-q')
            (Path(repo) / 'patches-tt').mkdir()
            (Path(repo) / 'patches-tt/0001-a.patch').write_text('a')
            (Path(repo) / 'checks-tt.json').write_text('[]')
            git('add', '.')
            git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'init')
            (Path(repo) / 'patches-tt/0001-a.patch').write_text('b')
            (Path(repo) / 'patches-tt/0002-b.patch').write_text('new')
            (Path(repo) / 'patches-tt/.syncthing.0002-b.patch.tmp').write_text('tmp')
            (Path(repo) / 'skills-lock.json').write_text('{}')
            (Path(repo) / '.agents/skills/x').mkdir(parents=True)
            (Path(repo) / '.agents/skills/x/SKILL.md').write_text('x')
            with patch.object(customize, 'REPO', Path(repo)):
                self.assertEqual(customize.port_changes(),
                                 (['patches-tt/0001-a.patch', 'patches-tt/0002-b.patch'], []))
                (Path(repo) / 'checks-tt.json').write_text('["x"]')
                (Path(repo) / 'patches-tt/notes.md').write_text('n')
                self.assertEqual(customize.port_changes()[1], ['checks-tt.json', 'patches-tt/notes.md'])

    def test_a_merge_the_repo_cannot_follow_says_it_merged(self):
        notes = []
        with patch.object(customize, '_publish_port', side_effect=customize.MergedButStuck('pull/9 is merged, but')), \
                patch.object(customize, 'notify', lambda title, text: notes.append(text)):
            customize.publish_port(argparse.Namespace(agent_ported=True, skip_checks=False), '1.0-nightly')
        self.assertIn('is merged', notes[0])
        self.assertNotIn('opening the PR failed', notes[0])

    def test_only_patch_files_are_port_files(self):
        self.assertTrue(customize.is_port_file('patches-tt/0001-a.patch'))
        self.assertTrue(customize.is_port_file('patches-port/base.txt'))
        for path in ('patches-tt/.syncthing.0001-a.patch.tmp', 'patches-tt/notes.md', 'checks-tt.json', 'x/0001.patch'):
            self.assertFalse(customize.is_port_file(path) and '.syncthing.' not in path, path)

    def test_a_branch_with_someone_elses_commits_gets_a_fresh_name(self):
        def repo_run(*args, check=True):
            if args[:2] == ('git', 'ls-remote'):
                return 'sha\trefs/heads/x' if args[-1] == 'port/nightly-1' else ''
            if args[:2] == ('git', 'log'):
                return 'fix: by hand'
            return ''
        with patch.object(customize, 'repo_run', repo_run):
            self.assertEqual(customize.port_branch('1', 'chore: port patches to nightly 1'), 'port/nightly-1-2')

    def test_the_tools_own_branch_is_reused(self):
        def repo_run(*args, check=True):
            if args[:2] == ('git', 'ls-remote'):
                return 'sha\trefs/heads/x'
            return 'chore: port patches to nightly 1' if args[:2] == ('git', 'log') else ''
        with patch.object(customize, 'repo_run', repo_run):
            self.assertEqual(customize.port_branch('1', 'chore: port patches to nightly 1'), 'port/nightly-1')

    def test_a_port_made_by_hand_is_left_to_commit(self):
        with patch.object(customize, '_publish_port') as publish, patch.object(customize, 'say'):
            customize.publish_port(argparse.Namespace(skip_checks=False), '1.0-nightly')
        publish.assert_not_called()


class FleetCommandTest(unittest.TestCase):
    def args(self, **values):
        return argparse.Namespace(**{'fix': None, 'force': False, **values})

    def test_servers_update_t3_first_and_everyone_waits_for_the_lock(self):
        self.assertEqual(customize.fleet_command({'kind': 'server'}, self.args(wait_lock=30)),
                         ['server', '--no-pull', '--wait-lock', '30', '--t3-update', '--leave-clean'])
        self.assertEqual(customize.fleet_command({'kind': 'mac'}, self.args(fix='claude', wait_lock=180)),
                         ['update', '--no-pull', '--wait-lock', '180', '--fix', 'claude', '--leave-clean'])

    def test_autoupdate_uses_each_machines_own_settings(self):
        machines = {m['name']: m for m in customize.load(customize.MACHINES)['machines']}
        # No machine ports unattended (Tim, 2026-11-06); the MacBook Pro builds iOS.
        self.assertEqual(customize.autoupdate_command(machines['devbox1']), ['autoupdate', 'on'])
        self.assertEqual(customize.autoupdate_command(machines['mbp']), ['autoupdate', 'on', '--ios'])
        self.assertIsNone(customize.porter_machine(list(machines.values())))
        self.assertEqual(customize.autoupdate_command({'name': 'x', 'fix': 'claude'}), ['autoupdate', 'on', '--fix', 'claude'])
        self.assertEqual(customize.autoupdate_command(machines['mba']), ['autoupdate', 'on'])


class ServerUnitPathTest(unittest.TestCase):
    """fleet runs autoupdate from whatever checkout it started in, often a T3 worktree removed later."""

    def test_the_server_unit_runs_the_main_checkout(self):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__('shutil').rmtree(folder, ignore_errors=True))
        units = {suffix: folder / f'unit{suffix}' for suffix in ('.service', '.path', '.timer')}
        main = folder / 'main-checkout'
        with patch.object(customize, 'SERVER_UNITS', units), patch.object(customize, 'SYSTEMD_USER', folder), \
                patch.object(customize, 'REPO', folder / 'worktree'), \
                patch.object(customize, 'checkout_root', lambda: main), \
                patch.object(customize, 'systemctl', lambda *a: subprocess.CompletedProcess(a, 0, '', '')), \
                contextlib.redirect_stdout(__import__('io').StringIO()):
            customize.server_autoupdate(argparse.Namespace(state='on', fix=None))
        service = units['.service'].read_text()
        self.assertIn(f'"{main / customize.NAME}" "server"', service)
        self.assertNotIn('worktree', service)


class AutoupdateReloadTest(unittest.TestCase):
    """autoupdate on (fleet runs it after every merge) must not kill a build the agent is running."""

    def setUp(self):
        self.home = Path(tempfile.mkdtemp())

    def run_autoupdate(self, existing, loaded, bootstrap_codes=(0,)):
        home = self.home
        plist = home / 'Library/LaunchAgents/agent.plist'
        if existing is not None:
            plist.parent.mkdir(parents=True, exist_ok=True)
            plist.write_bytes(existing)
        calls, codes = [], list(bootstrap_codes)

        def launchctl(command, **kwargs):
            calls.append(command[1])
            code = 0
            if command[1] == 'print':
                code = 0 if loaded else 113
            elif command[1] == 'bootstrap':
                code = codes.pop(0)
            return subprocess.CompletedProcess(command, code)

        app = argparse.Namespace(path=home / 'T3.app', resources=home / 'T3.app/Contents/Resources')
        args = argparse.Namespace(state='on', fix=None, ios=True, every=60)
        with patch.object(customize, 'MAC', True), patch.object(customize, 'AUTOUPDATE_PLIST', plist), \
                patch.object(customize, 'CACHE', home / 'cache'), patch.object(customize, 'installed_app', return_value=app), \
                patch.object(customize.subprocess, 'run', side_effect=launchctl), patch.object(customize, 'run'), \
                patch.object(customize.time, 'sleep'), patch.object(customize, 'say'):
            customize.cmd_autoupdate(args)
        return calls, plist

    def test_an_unchanged_loaded_agent_is_left_running(self):
        _, plist = self.run_autoupdate(None, loaded=False)
        calls, _ = self.run_autoupdate(plist.read_bytes(), loaded=True)
        self.assertEqual(calls, ['enable', 'print'])

    def test_a_changed_or_unloaded_agent_is_enabled_and_reloaded(self):
        calls, plist = self.run_autoupdate(b'old', loaded=True)
        self.assertEqual(calls, ['enable', 'print', 'bootout', 'bootstrap'])
        self.assertIn(b'--ios', plist.read_bytes())
        _, plist = self.run_autoupdate(None, loaded=False)
        calls, _ = self.run_autoupdate(plist.read_bytes(), loaded=False)
        self.assertEqual(calls, ['enable', 'print', 'bootout', 'bootstrap'])

    def test_the_agent_runs_at_normal_priority_with_nice(self):
        # Background jobs stay on the efficiency cores and Standard jobs run at priority 20 instead
        # of 31; under load the browser tests then miss their animation frames and fail.
        _, plist = self.run_autoupdate(None, loaded=False)
        agent = plistlib.loads(plist.read_bytes())
        self.assertEqual(agent['ProcessType'], 'Interactive')
        self.assertEqual(agent['Nice'], 10)
        self.assertTrue(agent['LowPriorityIO'])

    def test_bootstrap_is_retried_while_launchd_removes_the_old_job(self):
        calls, _ = self.run_autoupdate(b'old', loaded=True, bootstrap_codes=(5, 5, 0))
        self.assertEqual(calls, ['enable', 'print', 'bootout', 'bootstrap', 'bootstrap', 'bootstrap'])


class IosAfterUpdateTest(unittest.TestCase):
    def needs_build(self, state, ios_state, recipe='r1'):
        with patch.object(customize, 'load', side_effect=lambda path, default=None:
                          state if path == customize.STATE else ios_state), \
                patch.object(customize, 'ios_recipe_hash', return_value=recipe):
            return customize.ios_needs_build()

    def test_ios_builds_when_the_nightly_changed(self):
        self.assertTrue(self.needs_build({'version': 'n2'}, {'version': 'n1', 'recipe': 'r1'}))

    def test_ios_builds_when_the_patches_changed_under_the_same_nightly(self):
        # A change to patches-ios/ (or patches-tt/, patches/, patches-port/) alone, as in PR #95.
        self.assertTrue(self.needs_build({'version': 'n2'}, {'version': 'n2', 'recipe': 'r1'}, recipe='r2'))

    def test_ios_does_not_build_when_nightly_and_patches_are_unchanged(self):
        self.assertFalse(self.needs_build({'version': 'n2'}, {'version': 'n2', 'recipe': 'r1'}))

    def test_ios_does_not_build_before_the_desktop_build(self):
        self.assertFalse(self.needs_build({}, {'version': 'n1', 'recipe': 'r1'}, recipe='r2'))

    def run_update_ios(self, attempt, recipe='r2'):
        stores = {customize.IOS_ATTEMPT: attempt, customize.STATE: {'version': 'n2'}}
        with patch.object(customize, 'ios_needs_build', return_value=True), \
                patch.object(customize, 'load', side_effect=lambda path, default=None: stores.get(path, {})), \
                patch.object(customize, 'ios_recipe_hash', return_value=recipe), \
                patch.object(customize, 'cmd_ios', return_value=False) as ios, patch.object(customize, 'notify'):
            customize.update_ios(argparse.Namespace(app=None, fix=None))
        return ios.called

    def test_one_attempt_per_nightly_and_patch_set(self):
        self.assertFalse(self.run_update_ios({'version': 'n2', 'recipe': 'r2'}))
        # An upload that failed for the old patches does not hold back a build for the new ones.
        self.assertTrue(self.run_update_ios({'version': 'n2', 'recipe': 'r1'}))
        self.assertTrue(self.run_update_ios({'version': 'n1', 'recipe': 'r2'}))

    def test_a_build_that_fails_before_the_upload_is_tried_again(self):
        saved = []
        with patch.object(customize, 'ios_needs_build', return_value=True), \
                patch.object(customize, 'load', side_effect=lambda path, default=None:
                             {} if path == customize.IOS_ATTEMPT else {'version': 'n2'}), \
                patch.object(customize, 'save', lambda path, value: saved.append(path)), \
                patch.object(customize, 'cmd_ios', side_effect=customize.Stop('xcodebuild failed')) as ios, \
                patch.object(customize, 'notify'):
            customize.update_ios(argparse.Namespace(app=None, fix=None))
        self.assertEqual(saved, [])
        self.assertIs(ios.call_args.args[0].attempt, customize.IOS_ATTEMPT)

    def test_an_up_to_date_desktop_still_checks_ios_without_rebuilding(self):
        # cmd_build answers "Already up to date" (False); the iOS check runs anyway, the desktop is untouched.
        args = argparse.Namespace(app=None, fix=None, background=True, ios=True)
        with patch.object(customize, 'MAC', True), patch.object(customize, 'app_settled', return_value=True), \
                patch.object(customize, 'installed_app'), \
                patch.object(customize, 'cmd_build', return_value=False) as build, \
                patch.object(customize, 'prebuild_quietly', return_value=False) as prebuild, \
                patch.object(customize, 'notify') as notify, patch.object(customize, 'update_ios') as ios:
            customize.cmd_update(args)
        build.assert_called_once()
        prebuild.assert_called_once_with(args)
        notify.assert_not_called()
        ios.assert_called_once_with(args)


    def test_an_installed_nightly_older_than_the_patches_still_builds_the_download_ahead(self):
        # cmd_build waits (no patch set for the installed nightly); the covered download is built anyway.
        args = argparse.Namespace(app=None, fix=None, background=True, ios=True)
        with patch.object(customize, 'MAC', True), patch.object(customize, 'app_settled', return_value=True), \
                patch.object(customize, 'installed_app'), \
                patch.object(customize, 'cmd_build', side_effect=customize.Waiting('older than the patches')), \
                patch.object(customize, 'prebuild_quietly', return_value=True) as prebuild, \
                patch.object(customize, 'say'), patch.object(customize, 'update_ios') as ios:
            customize.cmd_update(args)
        prebuild.assert_called_once_with(args)
        ios.assert_not_called()

class IosStatusTest(unittest.TestCase):
    def status_line(self, ios_state, recipe, bundle='n2'):
        with patch.object(customize, 'ios_recipe_hash', return_value=recipe):
            return customize.ios_status_line(ios_state, bundle, staged=None)

    def test_status_says_behind_when_the_patches_changed(self):
        line = self.status_line({'version': 'n2', 'recipe': 'r1', 'buildNumber': '1'}, 'r2')
        self.assertIn('(behind; run t3code-customize ios)', line)

    def test_status_says_behind_for_another_nightly(self):
        line = self.status_line({'version': 'n1', 'recipe': 'r1', 'buildNumber': '1'}, 'r1')
        self.assertIn('behind', line)

    def test_status_is_quiet_when_ios_is_current(self):
        line = self.status_line({'version': 'n2', 'recipe': 'r1', 'buildNumber': '1'}, 'r1')
        self.assertNotIn('behind', line)

if __name__ == '__main__':
    unittest.main()


class BuildMarkerTest(unittest.TestCase):
    def test_server_marker_counts_inside_the_executable(self):
        # Since nightly 4262 dist-exe holds a loader bin.mjs and the server code only in the executable.
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'bin.mjs').write_bytes(b'import * as NodeSea from "node:sea";')
            (folder / 't3').write_bytes(b'\x7fELF ... claude_observed ...')
            self.assertFalse(customize.contains(folder, b'claude_observed'))
            self.assertTrue(customize.contains(folder, b'claude_observed', scripts_only=False))
