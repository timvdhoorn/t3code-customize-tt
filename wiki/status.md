# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-05

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches cover nightly 0.1.14-nightly.20261204.5706 on `main` (`covered-nightly.txt`, PR #189).
  See [Current port](porting/current-port.md).
- devbox1 server: plain 0.1.14-nightly.20261204.5734, not customized (`status`, 2026-12-05); the
  patches did not apply to it unattended.

## In progress
- Port to nightly 5748 (`chore/port-5748`): upstream moved the thread list rules to
  `threadList.ts`, so `patches-tt/0002` and `patches-ios/0004` changed code; Tim reviews and merges, then `fleet`.
- Simplified own patches (`chore/simplify-patches`, stacked on the 5748 port): no own comments,
  window glass styles in `windowGlass.css`, the iOS roster leaves tag-hidden threads out; Tim checks
  the glass on the MacBook Pro after the build.

## Open
- Topic folders in the sidebar (Tim, 2026-12-04: wait for upstream's sidebar
  redesign, port nothing): watch pingdotgg/t3code#26714 (closed by maintainers, server tables and migrations),
  #15988 (related threads as a group, open) and #45791 (agents arrange rows, open).
- pingdotgg/t3code#43720 (mobile boring sidebar project folders, open) overlaps `patches-ios/0011`; drop ours if it merges.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
