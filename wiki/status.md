# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-26

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover the newest ported nightly: see [Current port](porting/current-port.md).

## Open
- devbox1: customized 6820 is installed (26 Dec), but the process still runs 6656 until a restart with no working thread.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
- devbox3 has had no customized build since 6627: systemd-oomd kills the build when the machine is busy, see [devbox3](machines/devbox3.md#memory).
