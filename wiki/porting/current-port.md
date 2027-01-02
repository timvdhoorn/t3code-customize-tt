# Current port

> Source: `patches-port/base.txt`, `covered-nightly.txt`, `skip-shared.json`; `./t3code-customize status`
> Updated: 2027-01-02

Nightly covered and what a port must watch. Port loop: [docs/porting.md](../../docs/porting.md).

## Coverage
- Shared patches: `patches-port/` targets nightly 0.1.19-nightly.20270102.7171 (`4b9174cb5add`), the one in `covered-nightly.txt`.
- `patches/` is upstream's; untouched.
- Own patches: `patches-tt/` (34, gaps at `0001`, `0011`, `0013`, `0016`-`0019`, `0022`, `0024`, `0026`, `0028`, `0032`-`0038`, `0040`, `0043`, `0044`)
  and `patches-ios/` (19, gaps at `0004`, `0008`, `0011`-`0013`, `0015`, `0017`); a port applies 2 shared + 34 + 19 = 55 commits.
- Dropped on 2026-12-27 (Tim): per-core CPU, folder drag (#47233), pin inside folder, Activity heatmap, tok/s, and the iOS Claude and Merino themes. ios `0006` is now the Sable Matte ChatGPT theme.
- `patches-ios/0022`: the Up theme on iOS (Tim, 2026-12-30), a palette plus a gradient behind the thread list.
- `patches-ios/0023`: the iOS chat list after up.computer (Tim, 2026-12-30); an agent-set `defaultSidebarRowLayout` still wins over its one-line rows.
- `patches-ios/0024`: the thread bar's one "Open view" menu on a phone (Tim, 2026-12-30), without up.computer's side panel.
- `patches-ios/0025`: iOS symbols drawn as Lucide icons (Tim, 2027-01-02).
- `patches-tt/0030` / ios `0018`: quota left (`5h N% · wk M%`) on a small line under every model picker row's name; the window selection (`selectUsageLimitsForModel`, `toneOf`) sits in `usageLimitSelection.ts`.
- `patches-tt/0020`/`0021`: clone into a full folder, copyable paths; `0023`: non-repo folders group by home path.
- The thread list is upstream's on web and iOS (Tim, 2026-12-30): no Needs you, Pinned, Groups or Idle headings, no
  better-t3 list, no badge on a closed sidebar. On top stay the Scheduled row and `0039` (project on grouped rows).
- `patches-tt/0041`, `0042`: from better-t3, agents and side chats at work first, sliding model names.
- Back to stock (Tim, 2026-12-30): usage and load bars, step icons, status pill, loading pictures (`0035`, `0036`, `0037`, `0043` dropped); `0012` keeps the plain context bar.
- Captains are upstream's since 7157 (#67294 merged 2027-01-01), so `patches-tt/0044` is gone; off by default (Labs, T3 Captains, `captainsEnabled`).
- `patches-tt/0045` keeps the details panel on a captain's thread, with its thread list on top (Tim, 2026-12-30), on better-t3's row edges.
- `patches-tt/0046` lists captains under their own sidebar heading, two lines each, with a figure the user picks (Tim, 2026-12-30: options C + E); refit it on upstream's captain changes.
- Not taken from better-t3 (Tim, 2026-12-30): draw tools, icon picker, Usage page, transcription table, settings redesign, comment on a region.
- `patches-tt/0047`: the composer after up.computer (Tim, 2026-12-30), instead of the better-t3 one (`0038`, dropped); CSS on `data-chat-composer-*`.
- `patches-tt/0050`: upstream's captain prompt sets no working rules, Tim's own rules (ttmode) do; a captain gives advice with each question (Tim, 2026-12-30).
- `patches-tt/0051`: a captain keeps its place whatever it does (Tim, 2027-01-02); the key is the dragged one, else creation time, and settling keeps it.
- `patches-tt/0052`: a busy row shows icon and time without the word (Tim, 2027-01-02).
- `patches-tt/0053`: status lines at the end of a chat sit closer (Tim, 2027-01-02).
- `patches-tt/0054`: a captain's hover card lists its threads, no pull requests or `main` (Tim, 2027-01-02).
- `patches-tt/0055` / ios `0026`: agent steps are text that rolls to the next step, like Grok Build (Tim, 2027-01-02).
- Colored references are CSS in the Sable Matte ChatGPT theme file, not a patch.
- `patches-tt/0048`: foldable Automations in the details panel; `0049`: account tag on a captain's threads.
- `0027`: ttmode pill, text only, in the composer; state from the hook's marker via `orchestration.getThreadTtmode`.
- `patches-tt/0025` ports upstream #56959 (focused Agents view, earlier agents load on scroll), closed unmerged; Tim keeps it (`kept`). Its paging lives in the own `threadSubagentsEarlier.ts`.
- `patches-tt/0002`'s three `*.childThreads` server tests stay on the mock-soup allowlist upstream emptied for `apps/server`.
- `patches-tt/0002` is server only (delivered workers settle, `settledBy`, `openedByThreadId`); web and iOS rows use upstream's `subagents` item, with no child nesting.
- Left out (`skip-shared.json`): desktop stats line, throughput, compaction settings, subscription switch.
- Their bundle markers are replaced by `markers` in the same file.
- `skip-own.json` leaves nothing out; the limits (0030) sit on upstream's picker.
- `patches-tt/0007` is window glass only; the inset Conversation card is gone (Tim, 2026-12-27).

Per-nightly upstream changes and port habits: [Port gotchas](port-gotchas.md).
