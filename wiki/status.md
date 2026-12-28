# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-28

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover the newest ported nightly: see [Current port](porting/current-port.md).

## Open
- devbox1 still runs plain 6656 (process from 23 Dec). The customized 6911 with #266 is installed since 28 Dec 09:15; its
  restart waits for a moment without working threads and gives up after 240 minutes, then it needs a new `server` run.
- devbox3 still runs a process from 27 Dec 22:18 without the own patches; the customized 6911 is installed since 28 Dec
  and waits for the same quiet moment.
- PR #267 (a build killed by a power loss no longer blocks later updates) is ready but changes the recipe hash: merge it
  with the next nightly port, so the machines rebuild once.
- iOS sections and the text-only ttmode control (#265) are not yet seen on a device or simulator.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
- devbox3: systemd-oomd kills the build when the machine is busy, see [devbox3](machines/devbox3.md#memory).
- Chiefs in T3 Code (one coordinator thread per project): no own patch, Tim waits for upstream (2026-12-26).
  On an update, look for Theo's version ([announcement](https://x.com/theo/status/2135905294995873813), no PR found)
  and pingdotgg/t3code#65060 (community, open), and tell Tim when either lands.
