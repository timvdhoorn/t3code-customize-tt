# devbox3

> Source: `ssh devbox3 'systemctl --user list-timers --all'`; `machines.json`; its `journalctl --user -u t3code-customize-server.service` and `git log -1`
> Updated: 2026-12-30

A second headless T3 server (`"kind": "server"` in `machines.json`, SSH alias `devbox3`), added to the fleet like [devbox1](devbox1.md): same checkout path, patches, server build and idle-restart rules.

## Units
- `t3code-customize-server.timer`: daily 04:30 UTC (05:30 CET), runs the `server` build.
- `t3code-customize-server.path`: the same version-switch trigger as on [devbox1](devbox1.md).
- No `t3-nightly-check.timer` and no `t3code-customize-fleet` unit seen there; `fleet` drives it over SSH.

## Memory
- 15 GB RAM, 24 GB swap, shared with GitHub Actions runners (which ones: `~/Devops/ttagent-memory`, `machines/devbox3-ci.md`).
- A `server` build fits: successful ones peak at 5.6 to 7.1 GB, with up to 6.6 GB swap (journal, 27 to 30 Dec, daytime runs).
- The peak is the lint: measured on devbox1 (25 Dec), `apps/web/src/components/ChatView.tsx` alone takes 7.0 GB on the plain
  nightly and 7.2 GB with our patches, the whole changed set 7.5 GB. It is upstream's file: linting in groups,
  `--threads=2`, `GOMEMLIMIT` or a smaller Node heap do not lower the peak.
- On a busy machine systemd-oomd can kill the build (`oom-kill`): RAM and swap together above 90%, or memory pressure
  above 50% for 20 s (swap does not help there). A daytime build can also get other jobs killed, so leave it to the timer.
- A run that fails (patch conflict or kill) leaves the server on the version it runs; the daily timer retries.
