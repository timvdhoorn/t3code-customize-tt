# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-02

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches ported to nightly 0.1.14-nightly.20261201.5564 on `main` (2026-12-01, PR #171). See [Current port](porting/current-port.md).
- Port to nightly 0.1.14-nightly.20261202.5597 (GT v12 copy) on branch `port-5597` (PR open).
- MacBook Pro and Air: own signed T3 Code 5399 (customized build of 2026-11-28; the next update rebuilds it).
  MacBook Pro iOS: build 202611282253 for 5399, behind. Rollback: [Macs](machines/macs.md).

## In progress
- devbox1: runs stock 5465 with 5479 staged; the 08:36 unattended run stopped on 5479 and left `git am` in the shared checkout,
  so the rebuild with the patches is not settled.
  > **Status: Unverified** (2026-11-30): server and Macs were read mid-`fleet`. Settle: `./t3code-customize status` on devbox1 and both Macs once the run ends.

## Open
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
