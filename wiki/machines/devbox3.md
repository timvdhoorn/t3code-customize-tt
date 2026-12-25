# devbox3

> Source: `ssh devbox3 'systemctl --user list-timers --all'`; `machines.json`; its checkout's `git log -1` and `covered-nightly.txt`
> Updated: 2026-12-25

A second headless T3 server (`"kind": "server"` in `machines.json`, SSH alias `devbox3`), added to the fleet like [devbox1](devbox1.md): same checkout path, patches, server build and idle-restart rules.

## Units
- `t3code-customize-server.timer`: daily 04:30 UTC (05:30 CET), runs the `server` build.
- `t3code-customize-server.path`: the same version-switch trigger as on [devbox1](devbox1.md).
- No `t3-nightly-check.timer` and no `t3code-customize-fleet` unit seen there; `fleet` drives it over SSH.

## Memory
- 15 GB RAM, 8 GB swap, shared with five GitHub Actions runners.
- Two `server` builds for nightly 6774 were killed by systemd-oomd (`oom-kill`); the last one in the lint of the changed files,
  at a unit peak of 6.1 GB plus 4.1 GB swap, with no CI job running at its start and its tests and typechecks passed.
- Cause, measured on devbox1 on 25 Dec: linting `apps/web/src/components/ChatView.tsx` alone peaks at 7.0 GB on the plain
  nightly and 7.2 GB with our patches; the whole changed set peaks at 7.5 GB. So it is upstream's file, and linting in
  groups, `--threads=2`, `GOMEMLIMIT` or a smaller Node heap do not lower the peak.
- Kill trigger both times: RAM and swap together above 90% (systemd-oomd); swap was completely full.
- The daily timer retries. Until a build succeeds the server keeps running the version it runs.
