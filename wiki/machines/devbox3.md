# devbox3

> Source: `ssh devbox3 'systemctl --user list-timers --all'`; `machines.json`; its checkout's `git log -1` and `covered-nightly.txt`
> Updated: 2026-12-27

A second headless T3 server (`"kind": "server"` in `machines.json`, SSH alias `devbox3`), added to the fleet like [devbox1](devbox1.md): same checkout path, patches, server build and idle-restart rules.

## Units
- `t3code-customize-server.timer`: daily 04:30 UTC (05:30 CET), runs the `server` build.
- `t3code-customize-server.path`: the same version-switch trigger as on [devbox1](devbox1.md).
- No `t3-nightly-check.timer` and no `t3code-customize-fleet` unit seen there; `fleet` drives it over SSH.

## Memory
- 15 GB RAM, 24 GB swap (16 GB of it added on 25 Dec for this build), shared with five GitHub Actions runners.
- Two `server` builds for nightly 6774 were killed by systemd-oomd (`oom-kill`); the last one in the lint of the changed files,
  at a unit peak of 6.1 GB plus 4.1 GB swap, with no CI job running at its start and its tests and typechecks passed.
- Cause, measured on devbox1 on 25 Dec: linting `apps/web/src/components/ChatView.tsx` alone peaks at 7.0 GB on the plain
  nightly and 7.2 GB with our patches; the whole changed set peaks at 7.5 GB. So it is upstream's file, and linting in
  groups, `--threads=2`, `GOMEMLIMIT` or a smaller Node heap do not lower the peak.
- Kill trigger both times: RAM and swap together above 90% (systemd-oomd); swap was completely full.
- With the extra swap, lint passed there (227 s, machine swap peak 8.8 GB). That run stopped on one timing failure in
  `MessagesTimeline.browser.test.tsx`; the file then passed 5 of 5 runs.
- The next build was killed on the other systemd-oomd limit, memory pressure above 50% for 20 s, right after the unit tests.
  Swap does not help there: the load of agents and CI does. A daytime build can also get other jobs killed, so leave it to the timer.
- 27 Dec 04:30 UTC: no memory kill (peak 776 MB); the run stopped after 24 s on the 6859 patch conflict, before any lint or test,
  so whether a night build fits in memory is still unknown.
- The daily timer retries. Until a build succeeds the server keeps running the version it runs.
