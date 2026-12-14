# Current port

> Source: `patches-port/base.txt`, `covered-nightly.txt`, `skip-shared.json`; `./t3code-customize status`
> Updated: 2026-12-14

Nightly covered and what a port must watch. Port loop: [docs/porting.md](../../docs/porting.md).

## Coverage
- Shared patches: `patches-port/` targets nightly 0.1.17-nightly.20261214.6233 (`81a4626be1`).
- `patches/` is upstream's; untouched.
- Own patches: `patches-tt/` (23) and `patches-ios/` (13, gap at `0004`); a port applies 2 shared + 23 + 13 = 38 commits.
- `patches-tt/0019`: Activity heatmap; `0020`/`0021`: clone into a full folder, copyable paths; `0022`/ios `0012`: Pi tok/s; `0023`: non-repo folders group by home path.
- `patches-tt/0024`: `+` in a thread group header starts a thread in the group, in place of the pull request count.
- `patches-tt/0017` ports upstream #47233 (`ported-prs.json`).
- `patches-tt/0002` is server only (delivered workers settle, `settledBy`, `openedByThreadId`); the sidebar uses upstream's `subagents` item.
- Branch `shrink-child-threads`: iOS child nesting (`patches-ios/0004`) dropped with it; iOS rows use upstream's `subagents` item.
- `covered-nightly.txt`: 0.1.17-nightly.20261214.6233.
- Left out (`skip-shared.json`): desktop stats line, throughput, compaction settings, subscription switch.
- Their bundle markers are replaced by `markers` in the same file.
- `skip-own.json` leaves nothing out. `patches-ios/0011` keeps pinned threads inside upstream's mobile folders (#49717).

Per-nightly upstream changes and port habits: [Port gotchas](port-gotchas.md).
