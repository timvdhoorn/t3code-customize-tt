# devbox3

> Source: `ssh devbox3 'systemctl --user list-timers --all'`; `machines.json`; its checkout's `git log -1` and `covered-nightly.txt`
> Updated: 2026-12-13

A second headless T3 server (`"kind": "server"` in `machines.json`, SSH alias `devbox3`), added to the fleet like [devbox1](devbox1.md): same checkout path, patches, server build and idle-restart rules.

## Units
- `t3code-customize-server.timer`: daily 04:30 UTC (05:30 CET), runs the `server` build.
- No `t3-nightly-check.timer` and no `t3code-customize-fleet` unit seen there; `fleet` drives it over SSH.
