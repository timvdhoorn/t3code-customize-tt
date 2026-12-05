# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-05

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches cover nightly 0.1.14-nightly.20261205.5748 on `main` (`covered-nightly.txt`, PR #190,
  with the simplified own patches of #192). See [Current port](porting/current-port.md).
- devbox1 server: plain 0.1.14-nightly.20261205.5766, not customized (2026-12-05); the
  patches did not apply to it unattended.

## In progress
- Port to nightly 5766 (`t3/port-patches-nightly-5766`): upstream deleted 21k tests (#49319);
  patch tests that lived in deleted tests or files moved to patch-owned spots; Tim reviews and merges, then `fleet`.

## Open
- Topic folders in the sidebar (Tim, 2026-12-04: wait for upstream's sidebar
  redesign, port nothing): watch pingdotgg/t3code#26714 (closed by maintainers, server tables and migrations),
  #15988 (related threads as a group, open) and #45791 (agents arrange rows, open).
- pingdotgg/t3code#43720 (mobile boring sidebar project folders, open) overlaps `patches-ios/0011`; drop ours if it merges.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
