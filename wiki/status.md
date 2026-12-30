# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-30

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover the newest ported nightly: see [Current port](porting/current-port.md).
- MacBook Pro runs `0f6e390` (#274, nightly 7032); devbox1 and devbox3 have it built and restart into it once no thread works.
- MacBook Air has #272, offline at 17:45 on 2026-12-30.
- TestFlight has iOS build 202612301648 (#272, nightly 7019), the 7032 build was uploading.

## Open
- The text-only ttmode control on iOS (#265) is not yet seen on a device or simulator.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
- Captains (`patches-tt/0044`, upstream #67294, still open there with open review reports): off by default; no real captain run or iOS screen checked yet.
- Captains section in the sidebar (own heading, two lines, figure per captain; Tim chose C + E on 2026-12-30): `patches-tt/0046`, #275 merged, rolls out together with the group lead removal. iOS list unchanged.
