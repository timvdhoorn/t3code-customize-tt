# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-27

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover the newest ported nightly: see [Current port](porting/current-port.md).

## Open
- Nightly 6859 is not ported (27 Dec): `patches-tt/0011` conflicts in `ThreadDetailsMachineLoad.tsx` with upstream #66110,
  so both servers' nightly builds stopped while applying the patches.
- devbox1 has run plain 6656 (no own patches) since 23 Dec. Customized 6820 was built on 26 Dec, but its restart was
  deferred: threads stayed busy for 240 minutes.
- devbox3 still runs customized 6627. `service-state.json` on both servers now names the staged plain 6859, so a restart
  before the port starts T3 without our patches.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
- devbox3 has had no customized build since 6627: systemd-oomd kills the build when the machine is busy, see [devbox3](machines/devbox3.md#memory).
- Chiefs in T3 Code (one coordinator thread per project): no own patch, Tim waits for upstream (2026-12-26).
  On an update, look for Theo's version ([announcement](https://x.com/theo/status/2135905294995873813), no PR found)
  and pingdotgg/t3code#65060 (community, open), and tell Tim when either lands.
