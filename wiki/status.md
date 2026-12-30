# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-30

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover the newest ported nightly: see [Current port](porting/current-port.md).
- `main` `fb5c0fe` (#270, #271 captains) runs on both Macs, devbox1 and devbox3; TestFlight has iOS build 202612301525.

## Open
- The text-only ttmode control on iOS (#265) is not yet seen on a device or simulator.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
- Captains (`patches-tt/0044`, upstream #67294, still open there with open review reports): off by default; no real captain run or iOS screen checked yet.
- Thread details on a captain's thread (`patches-tt/0045`, #272): merged 2026-12-30; devbox1 and devbox3 get it with the port to nightly 7032.
- Captains section in the sidebar (own heading, two lines, figure per captain; Tim chose C + E on 2026-12-30): built as `patches-tt/0046`, its own PR waits for Tim's approval. iOS list unchanged.
