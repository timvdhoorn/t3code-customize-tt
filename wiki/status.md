# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-27

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover the newest ported nightly: see [Current port](porting/current-port.md).

## Open
- devbox1 still runs plain 6656 (no own patches, since 23 Dec). The 6885 build with the sidebar sections and one-row
  composer (#265) is installed since 27 Dec 23:34; its restart waits until no thread works.
- devbox3 runs customized 6885 without #265: systemd-oomd killed that build on memory pressure during lint (27 Dec 23:36),
  while CI and agents ran. The 04:30 UTC timer retries.
- iOS sections and the text-only ttmode control (#265) are not yet seen on a device or simulator.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
- devbox3: systemd-oomd kills the build when the machine is busy, see [devbox3](machines/devbox3.md#memory).
- Chiefs in T3 Code (one coordinator thread per project): no own patch, Tim waits for upstream (2026-12-26).
  On an update, look for Theo's version ([announcement](https://x.com/theo/status/2135905294995873813), no PR found)
  and pingdotgg/t3code#65060 (community, open), and tell Tim when either lands.
