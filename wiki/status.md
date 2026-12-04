# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-04

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches cover nightly 0.1.14-nightly.20261204.5690 on `main` (`covered-nightly.txt`, PR #186;
  `patches-port/` base 5664). See [Current port](porting/current-port.md).
- devbox1 server, MacBook Pro and Air: customized 5690 (built 2026-12-04). 
  MacBook Pro iOS: TestFlight build 202612040604 for 5690.

## In progress
- Draft PR #187 ports the patches to upstream `main` `966d23455c` (one conflict, `patches-tt/0005` `DesktopUpdates.ts`). Merge it together with the port to the next nightly;
  merged alone, a 5690 rebuild finds no patch set.

## Open
- Topic folders in the sidebar (Tim, 2026-12-04: wait for upstream's sidebar
  redesign, port nothing): watch pingdotgg/t3code#26714 (closed by maintainers, server tables and migrations),
  #15988 (related threads as a group, open) and #45791 (agents arrange rows, open).
- pingdotgg/t3code#43720 (mobile boring sidebar project folders, open) overlaps `patches-ios/0011`; drop ours if it merges.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
