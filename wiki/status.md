# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-21

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover nightly 0.1.18-nightly.20261221.6587 (`covered-nightly.txt`).
  See [Current port](porting/current-port.md).

## In progress
- Preview Canvas (`patches-tt/0032`, branch `feat/preview-canvas`): checks green, PR next; `update` reports new zqkra/preview-canvas commits.
- `patches-tt/0002` shrunk to its server side (draft PR, branch `shrink-child-threads`); trial build on the MacBook Air for Tim's judgement; iOS child nesting (`patches-ios/0004`) dropped there, not on TestFlight yet.

## Open
- iOS thread feed scroll fix (`patches-ios/0020`, PR open): TestFlight build 202612202205 cannot scroll the feed; ships with the next iOS build after merge.
- Topic folders in the sidebar (Tim, 2026-12-04: wait for upstream's sidebar
  redesign, port nothing): watch pingdotgg/t3code#26714 (closed by maintainers, server tables and migrations),
  #15988 (related threads as a group, open) and #45791 (agents arrange rows, open).
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
