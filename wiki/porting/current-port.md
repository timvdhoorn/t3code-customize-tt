# Current port

> Source: `patches-port/base.txt`, `covered-nightly.txt`, `skip-shared.json`; `./t3code-customize status`
> Updated: 2026-12-28

Nightly covered and what a port must watch. Port loop: [docs/porting.md](../../docs/porting.md).

## Coverage
- Shared patches: `patches-port/` targets nightly 0.1.19-nightly.20261228.6911 (`1be7e267b4`), the one in `covered-nightly.txt`.
- `patches/` is upstream's; untouched.
- Own patches: `patches-tt/` (31, gaps at `0011`, `0013`, `0016`-`0019`, `0022`, `0032`) and `patches-ios/` (18, gaps at `0004`, `0008`, `0011`, `0012`); a port applies 2 shared + 31 + 18 = 51 commits.
- Dropped on 2026-12-27 (Tim): per-core CPU, folder drag (#47233), pin inside folder, Activity heatmap, tok/s, and the iOS Claude and Merino themes. ios `0006` is now the Sable Matte ChatGPT theme.
- `patches-tt/0030` / ios `0018`: quota left (`5h N% · wk M%`) on a small line under every model picker row's name; the window selection (`selectUsageLimitsForModel`, `toneOf`) sits in `usageLimitSelection.ts`.
- `patches-tt/0020`/`0021`: clone into a full folder, copyable paths; `0023`: non-repo folders group by home path.
- `patches-tt/0024`: `+` in a thread group header starts a thread in the group, in place of the pull request count.
- `patches-tt/0026`-`0028` / ios `0015`-`0017`: a group's lead (launcher, or "Make/Remove group lead", `ThreadGroup.lead`, `null` = none) heads it.
- `patches-tt/0033`, `0034` / ios `0022`: sidebar sections (Needs you, Pinned, Groups, Working, Idle) after better-t3, written as own code; they show only while the Working section setting is on.
- `patches-tt/0035`-`0038`: pixel bars, work marks, status pill, square pictures, one-row composer, after better-t3 as own code (web). Colored references are CSS in the Sable Matte ChatGPT theme file, not a patch.
- `patches-tt/0039` / ios `0014`: grouped rows show project icon and name under the title when the row layout has them there.
- `0027`: ttmode pill, text only, in the composer; state from the hook's marker via `orchestration.getThreadTtmode`.
- `patches-tt/0025` ports upstream #56959 (focused Agents view, earlier agents load on scroll), closed unmerged; Tim keeps it (`kept`). Its paging lives in the own `threadSubagentsEarlier.ts`.
- `patches-tt/0002`'s three `*.childThreads` server tests stay on the mock-soup allowlist upstream emptied for `apps/server`.
- `patches-tt/0002` is server only (delivered workers settle, `settledBy`, `openedByThreadId`); web and iOS rows use upstream's `subagents` item, with no child nesting.
- Left out (`skip-shared.json`): desktop stats line, throughput, compaction settings, subscription switch.
- Their bundle markers are replaced by `markers` in the same file.
- `skip-own.json` leaves nothing out; the limits (0030) sit on upstream's picker.
- `patches-tt/0007` is window glass only; the inset Conversation card is gone (Tim, 2026-12-27).
- `patches-ios/0013` is only the `+` button in a group heading: upstream (#65495) owns starting a thread in a group on mobile.

Per-nightly upstream changes and port habits: [Port gotchas](port-gotchas.md).
