# Status

> Source: `./t3code-customize status` on each machine; GitHub PRs of `timvdhoorn/t3code-customize-tt`
> Updated: 2026-12-30

What is live, what is in progress and what is open. Finished work leaves this page; its facts live on the owning page.

## Live
- Patches on `main` cover the newest ported nightly: see [Current port](porting/current-port.md).

## Open
- #269 (port to 7019 with better-t3's sidebar): the MacBook Pro runs it since 12:57 on 30 Dec. The MacBook Air waits for
  its app to update to 7019. devbox1 and devbox3 have the customized 7019 built and installed; their server restarts by
  itself once no thread works, until then devbox1 runs plain 6656 and devbox3 the customized 6911.
- Upstream's thread list again, and four more better-t3 details (`patches-tt/0041`-`0043`, line icons in `0036`): PR open,
  not rolled out. Until then the MacBook Pro shows better-t3's list from #269.
- The text-only ttmode control on iOS (#265) is not yet seen on a device or simulator.
- Macs: the own signed app has no passkeys (Tim accepts this, 2026-11-27); watch upstream
  t3code-customize for a new macOS hook.
- devbox3: systemd-oomd kills the build when the machine is busy, see [devbox3](machines/devbox3.md#memory).
- Captains (one thread that runs others, earlier "chiefs"): Tim wants upstream's own version now (2026-12-30), ported from
  pingdotgg/t3code#67294 (open, community PR #65060 is the older try), without the look of other forks. Port in progress.
