# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2027-01-01

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover the newest ported nightly: see [Current port](porting/current-port.md).
- devbox1, devbox3 and the MacBook Pro run customized nightly 7085 since 2026-12-31; the Air still runs 7058 (offline). 7124 follows through `fleet` (`./t3code-customize status` tells the version).
- MacBook Air has `windowGlass` on since 2026-12-30 (backup `~/.t3/userdata/client-settings.json.bak-glass-20261230`).
- TestFlight has iOS build 202612311839 (nightly 7085).
- Theme "Up" (the look of up.computer, light and dark) is the environment theme `up` on devbox1 and both Macs.
- Its source is gitignored `build/up-theme/` on devbox1, `publish.sh` there sets it. Tim's older theme `sable-matte-chatgpt` stays installed on the Macs. iOS has its own copy: `patches-ios/0022`.

## Open
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
- Captains (`patches-tt/0044`, upstream #67294, still open there): in daily use on devbox1 since 2026-12-30; they follow the Chief playbook through `~/.agents/rules/t3-captain.md` and `patches-tt/0050`.
- Captains section in the sidebar (own heading, two lines, a moving bloub figure per captain; Tim chose C + E, then bloub): `patches-tt/0046`, #275, live since 2026-12-30; on iOS `patches-ios/0023`.
