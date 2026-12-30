# Current port

> Source: `patches-port/base.txt`, `covered-nightly.txt`, `skip-shared.json`; `./t3code-customize status`
> Updated: 2026-12-30

Nightly covered and what a port must watch. Port loop: [docs/porting.md](../../docs/porting.md).

## Coverage
- Shared patches: `patches-port/` targets nightly 0.1.19-nightly.20261230.7032 (`d40a5e9ebe`), the one in `covered-nightly.txt`.
- `patches/` is upstream's; untouched.
- Own patches: `patches-tt/` (30, gaps at `0001`, `0011`, `0013`, `0016`-`0019`, `0022`, `0032`-`0037`, `0040`, `0043`)
  and `patches-ios/` (17, gaps at `0004`, `0008`, `0011`, `0012`); a port applies 2 shared + 30 + 17 = 49 commits.
- Dropped on 2026-12-27 (Tim): per-core CPU, folder drag (#47233), pin inside folder, Activity heatmap, tok/s, and the iOS Claude and Merino themes. ios `0006` is now the Sable Matte ChatGPT theme.
- `patches-tt/0030` / ios `0018`: quota left (`5h N% · wk M%`) on a small line under every model picker row's name; the window selection (`selectUsageLimitsForModel`, `toneOf`) sits in `usageLimitSelection.ts`.
- `patches-tt/0020`/`0021`: clone into a full folder, copyable paths; `0023`: non-repo folders group by home path.
- `patches-tt/0024`: `+` in a thread group header starts a thread in the group, in place of the pull request count.
- `patches-tt/0026`-`0028` / ios `0015`-`0017`: a group's lead (launcher, or "Make/Remove group lead", `ThreadGroup.lead`, `null` = none) heads it.
- The thread list is upstream's on web and iOS (Tim, 2026-12-30): no Needs you, Pinned, Groups or Idle headings, no
  better-t3 list, no badge on a closed sidebar. On top stay the group lead, `+` in the header, Scheduled row and `0039` (project on grouped rows).
- `patches-tt/0041`, `0042`: from better-t3, agents and side chats at work first, sliding model names.
- Back to stock (Tim, 2026-12-30): usage and load bars, step icons, status pill, loading pictures (`0035`, `0036`, `0037`, `0043` dropped); `0012` keeps the plain context bar.
- `patches-tt/0044` ports upstream #67294 (captains) at `7f0c60ceda9` while it is open; off by default (Labs, Slop). Take its new commits on every port.
- `patches-tt/0045` keeps the details panel on a captain's thread, with its thread list on top (Tim, 2026-12-30), on better-t3's row edges.
- `patches-tt/0046` lists captains under their own sidebar heading, two lines each, with a figure the user picks (Tim, 2026-12-30: options C + E); refit it on every #67294 update.
- Not taken from better-t3 (Tim, 2026-12-30): draw tools, icon picker, Usage page, transcription table, settings redesign, comment on a region.
- `patches-tt/0038`: one-row composer, after better-t3 as own code (web). Colored references are CSS in the Sable Matte ChatGPT theme file, not a patch.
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
