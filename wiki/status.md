# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-06

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover nightly 0.1.15-nightly.20261206.5799 (`covered-nightly.txt`).
  See [Current port](porting/current-port.md).
- devbox1 server: plain 0.1.15-nightly.20261206.5799, not customized (2026-12-06); the
  05:30 rebuild stopped on a `patches-tt/` conflict in `Sidebar.tsx`.

## In progress
- Port to nightly 5812 (`t3/port-patches-nightly-5812`): open PR, Tim reviews and merges, then `fleet`.
  `patches-ios/0011` is left out of builds (`skip-own.json`); upstream's mobile folders (#49717) replace it.

## Open
- Topic folders in the sidebar (Tim, 2026-12-04: wait for upstream's sidebar
  redesign, port nothing): watch pingdotgg/t3code#26714 (closed by maintainers, server tables and migrations),
  #15988 (related threads as a group, open) and #45791 (agents arrange rows, open).
- Follow-up patch: pins in their own folder on top of upstream's mobile folders (#49717, merged); then drop `patches-ios/0011`.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
