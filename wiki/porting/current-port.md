# Current port

> Source: `patches-port/base.txt`, `covered-nightly.txt`, `skip-shared.json`; `./t3code-customize status`
> Updated: 2026-12-16

Nightly covered and what a port must watch. Port loop: [docs/porting.md](../../docs/porting.md).

## Coverage
- Shared patches: `patches-port/` targets nightly 0.1.17-nightly.20261216.6316 (`d0f809d4fd`).
- `patches/` is upstream's; untouched.
- Own patches: `patches-tt/` (28, gap at `0013`) and `patches-ios/` (16, gap at `0004`); a port applies 2 shared + 28 + 16 = 46 commits.
- `patches-tt/0019`: Activity heatmap; `0020`/`0021`: clone into a full folder, copyable paths; `0022`/ios `0012`: Pi tok/s; `0023`: non-repo folders group by home path.
- `patches-tt/0024`: `+` in a thread group header starts a thread in the group, in place of the pull request count.
- `patches-tt/0027`-`0029` / ios `0015`-`0017`: a group's lead thread (launched the others, or promoted via "Make group lead", `ThreadGroup.lead`) is its heading; ttmode pill in the composer.
- `patches-tt/0017` ports upstream #47233, closed unmerged; Tim keeps it (`kept` in `ported-prs.json`). `0025` ports open upstream #56956 (Agents bubble and `…` menu item back on iOS; split from closed #56913).
- `patches-tt/0026` ports open #56959 at head `319544a1df5d` with merged #57411 (its split-off first commit) (focused Agents view, paged earlier agents); its base #56954, #56986, #56985 are in 6316.
- `patches-tt/0002`'s three `*.childThreads` server tests stay on the mock-soup allowlist upstream emptied for `apps/server`.
- `patches-tt/0002` is server only (delivered workers settle, `settledBy`, `openedByThreadId`); the sidebar uses upstream's `subagents` item.
- Branch `shrink-child-threads`: iOS child nesting (`patches-ios/0004`) dropped with it; iOS rows use upstream's `subagents` item.
- `covered-nightly.txt`: 0.1.17-nightly.20261216.6316.
- Left out (`skip-shared.json`): desktop stats line, throughput, compaction settings, subscription switch.
- Their bundle markers are replaced by `markers` in the same file.
- `skip-own.json` leaves nothing out. `patches-ios/0011` keeps pinned threads inside upstream's mobile folders (#49717).

Per-nightly upstream changes and port habits: [Port gotchas](port-gotchas.md).
