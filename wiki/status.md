# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-30

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover the newest ported nightly: see [Current port](porting/current-port.md).

## Open
- Nightly 7019 with #270 (upstream's thread list, four better-t3 details): both Macs run it since 14:50 on 30 Dec. devbox1 and
  devbox3 have it built; their server restarts by itself once no thread works.
- The text-only ttmode control on iOS (#265) is not yet seen on a device or simulator.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
- devbox3: systemd-oomd kills the build when the machine is busy, see [devbox3](machines/devbox3.md#memory).
- Captains (`patches-tt/0044`, upstream #67294, still open there with open review reports): rollout started 2026-12-30, off by default.
