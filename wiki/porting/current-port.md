# Current port

> Source: `patches-port/base.txt`, `covered-nightly.txt`, `skip-shared.json`; `./t3code-customize status`
> Updated: 2026-12-26

Nightly covered and what a port must watch. Port loop: [docs/porting.md](../../docs/porting.md).

## Coverage
- Shared patches: `patches-port/` targets nightly 0.1.19-nightly.20261226.6820 (`1cb8aa630f`), the one in `covered-nightly.txt`.
- `patches/` is upstream's; untouched.
- Own patches: `patches-tt/` (30, gaps at `0013` and `0016`) and `patches-ios/` (20, gap at `0004`); a port applies 2 shared + 30 + 20 = 52 commits.
- `patches-tt/0030` / ios `0018`: quota left (`5h N% · wk M%`) on a small line under every model picker row's name; the window selection (`selectUsageLimitsForModel`, `toneOf`) sits in `usageLimitSelection.ts`.
- `patches-tt/0019`: Activity heatmap; `0020`/`0021`: clone into a full folder, copyable paths; `0022`/ios `0012`: tok/s per provider with a history chart; `0023`: non-repo folders group by home path.
- `patches-tt/0024`: `+` in a thread group header starts a thread in the group, in place of the pull request count.
- `patches-tt/0026`-`0028` / ios `0015`-`0017`: a group's lead (launcher, or "Make/Remove group lead", `ThreadGroup.lead`, `null` = none) heads it.
- `0027`: ttmode pill in the composer; state from the hook's marker via `orchestration.getThreadTtmode`.
- `patches-tt/0017` ports upstream #47233, closed unmerged; Tim keeps it (`kept` in `ported-prs.json`).
- `patches-tt/0025` ports upstream #56959 (focused Agents view, earlier agents load on scroll), closed unmerged; Tim keeps it (`kept`). Its paging lives in the own `threadSubagentsEarlier.ts`.
- `patches-tt/0002`'s three `*.childThreads` server tests stay on the mock-soup allowlist upstream emptied for `apps/server`.
- `patches-tt/0002` is server only (delivered workers settle, `settledBy`, `openedByThreadId`); web and iOS rows use upstream's `subagents` item, with no child nesting.
- Left out (`skip-shared.json`): desktop stats line, throughput, compaction settings, subscription switch.
- Their bundle markers are replaced by `markers` in the same file.
- `skip-own.json` leaves nothing out; the limits (0030) sit on upstream's picker.
- `patches-tt/0032` adds `ES2024.Collection` to the web app's `lib`: upstream's Wrapped report fails the separate `apps/web` typecheck without it.
- `patches-ios/0013` is only the `+` button in a group heading: upstream (#65495) owns starting a thread in a group on mobile.
- `patches-ios/0011` keeps pinned threads inside upstream's mobile folders (#49717).

Per-nightly upstream changes and port habits: [Port gotchas](port-gotchas.md).
