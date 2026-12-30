# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-30

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover the newest ported nightly: see [Current port](porting/current-port.md).

## Open
- devbox1 still runs plain 6656 (process from 23 Dec), devbox3 the customized 6911 (process from 28 Dec). Both have the
  plain 7005 installed, so a restart now loses the patches: the night builds of 29 and 30 Dec stopped on the Claude
  context window patch, which the port to 7019 removes. A restart that interrupts working threads waits for Tim's yes.
- The port to 7019 with better-t3's sidebar (#269, includes #267) is merged; its rollout with `fleet` started on 30 Dec.
  Both Macs ran the customized 6924 before it.
- iOS sections and the text-only ttmode control (#265) are not yet seen on a device or simulator.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
- devbox3: systemd-oomd kills the build when the machine is busy, see [devbox3](machines/devbox3.md#memory).
- Chiefs in T3 Code (one coordinator thread per project): no own patch, Tim waits for upstream (2026-12-26).
  On an update, look for Theo's version ([announcement](https://x.com/theo/status/2135905294995873813), no PR found)
  and pingdotgg/t3code#65060 (community, open), and tell Tim when either lands.
