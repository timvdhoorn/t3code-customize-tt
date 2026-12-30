# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-30

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover the newest ported nightly: see [Current port](porting/current-port.md).
- All four machines run `4e37999` (#276, nightly 7032): devbox1, devbox3, MacBook Pro, MacBook Air.
- TestFlight has iOS build 202612301831 (`4e37999`, nightly 7032).
- Theme "Up" (the look of up.computer, light and dark) is the environment theme `up` on devbox1 and both Macs.
- Its source is gitignored `build/up-theme/` on devbox1, `publish.sh` there sets it. Tim's older theme `sable-matte-chatgpt` stays installed on the Macs. iOS has its own copy: `patches-ios/0022`.

## Open
- The text-only ttmode control on iOS (#265) is not yet seen on a device or simulator.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
- Captains (`patches-tt/0044`, upstream #67294, still open there with open review reports): off by default; no real captain run or iOS screen checked yet.
- Captains section in the sidebar (own heading, two lines, figure per captain; Tim chose C + E on 2026-12-30): `patches-tt/0046`, #275, live since 2026-12-30. iOS list unchanged.
