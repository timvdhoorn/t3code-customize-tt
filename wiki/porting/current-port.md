# Current port

> Source: `patches-port/base.txt`, `covered-nightly.txt`, `skip-shared.json`; `./t3code-customize status`
> Updated: 2026-12-06

Which nightly the patches cover and what a port of them has to watch for. The port loop itself is in [docs/porting.md](../../docs/porting.md).

## Coverage
- Shared patches: `patches-port/` targets nightly 0.1.15-nightly.20261206.5812 (`f418582c7f85`).
- `patches/` is upstream's and stays untouched.
- Own patches: `patches-tt/` (18) and `patches-ios/` (11); a port applies 2 shared commits (`patches-port/`, minus the skips) + 18 + 11 = 31 commits. `patches-tt/0017` ports upstream #47233 (`ported-prs.json`).
- `covered-nightly.txt`: 0.1.15-nightly.20261206.5812.
- Left out (`skip-shared.json`): desktop stats line and throughput, compaction settings, subscription switch.
- Their bundle markers are replaced by `markers` in the same file.
- `skip-own.json` leaves nothing out. `patches-ios/0011` keeps pinned threads inside upstream's mobile folders (#49717).

## Gotchas
- 5812: upstream's mobile folders (#49717) use `projectFolders` (`groups`, `buildProjectFolderSections`, `v2-project-folder` rows).
- 5812: `patches-ios/0004` builds folder ranges over family rows; `patches-ios/0011` wraps `buildProjectFolderSections` (`threadListV2.folderPins.ts`) and puts the pinned rows in front of each folder.
- 5812: the iOS stack must typecheck without a skipped own patch: `checks` stops on it, so fix leftovers in the patch that adds them (0004 kept `savedConnectionsById` and a double import until 2026-12-06).
- 5812: `formatContextWindowTokens(value, locale?)` takes the formatting locale (#49654); `patches-ios/0003` carries it into client-runtime.
- 5812: `readRuntimeFields` in `ServerEnvironment.ts` holds `agentActivityPublishing` (and `alwaysOn`); `patches-tt/0003` folds the direct-push check into it.
- 5812: the folder preview count is `PROJECT_FOLDER_PREVIEW_COUNT` from `@t3tools/client-runtime/state/thread-list`; `patches-tt/0018` passes it to `previewFolderThreads`.
- 5812: iOS rows read labels from `useSavedEnvironmentLabels()` (a Map), not `savedConnectionsById`; searching reads `searchThreadShellsAtom`, otherwise `steadyRosterThreadShellsAtom`.
- 5799: quiet shells hold through recorded opens (#49475, `sameQuietThreadShell`, was `sameApartFromStreaming`); `patches-tt/0013`'s `quietShell` uses it and passes `remoteWorkAtom` like upstream's per-thread atom.
- 5799: web search reads live shells (`useQuietThreadShells(isSearchingThreads)`, #49475); `patches-tt/0002` keeps `resolveSidebarRowThreadKey` for `routeRowThreadKey` beside it.
- 5799: iOS lists read `steadyRosterThreadShellsAtom` (`patches-ios/0004`) for search too; upstream's `steadyLiveNavigationThreadShellsAtom` stays exported but unused there.
- 5799: row subagent badges count `thread.runningSubagentCount` (#48852, provider subagents); `patches-ios/0004` keeps `workerChips` beside it.
- 5766: upstream deleted about 21k tests (#49319), whole files and single tests; a patch's edit to a deleted upstream test goes with it, a patch's own test stays.
- 5766: an own test from a deleted file or test moves to a patch-owned file: `ProviderModelPicker.singleColumn.browser.test.tsx` (`patches-tt/0016`).
- 5766: the compaction case of `patches-ios/0003` moved to `apps/web/src/lib/contextWindow.composerStats.test.ts`.
- 5766: deleted upstream files leave the check lists: `modelPickerKeys.test.ts`, `Sidebar.drag.browser.test.tsx`, `Sidebar.folderRow.browser.test.tsx`, `mobileThemeRuntime.test.ts`, `generate-uniwind-themes.test.ts`.
- 5766: `checks` stops on a listed file that no longer exists; `checks.json` still names the skipped stats tests, which it ignores.
- 5766: `formatContextWindowTokens` rounds with `Math.round` (#49207); `patches-ios/0003` moved it to `packages/client-runtime/src/state/contextWindow.ts` and carries that change there.
- 5766: `PendingBackgroundWorkTurnItem` gained `origin?: string` and `subagentId` (f9785f114f); `patches-tt/0006` narrows `origin` to the subagent union.
- 5766: iOS thread search is `useThreadListSearchMatches({ threads, projects, ... })` (#47191); `ThreadNavigationSidebar` no longer imports `useThreadSearch`.
- 5748: upstream moved the sidebar's listing and partition rules to `packages/client-runtime/src/state/threadList.ts`; iOS builds its list from them too.
- 5748: its entry points are `filterVisibleThreadListThreads`, `partitionThreadList` and `deriveThreadListShelves`.
- 5748: `patches-tt/0002` adds two options there: `subthreadKeys` (a thread shown as a subthread lists) and `openerKeyOf` (runs `placeChildThreadSections` before sorting).
- 5748: web and iOS pass both, and the own copies in `Sidebar.logic.ts` and `threadListV2.ts` are gone.
- 5748: `delegatedUnderParent` keys are `threadKey()` (`env\u0000thread`), family keys `env:thread`; `threadListV2UnderParentKeys` (`patches-ios/0004`) adds the unlisted threads to upstream's set.
- 5748: the status helpers are `hasUnseenCompletion` and `resolveThreadListStatus` in `@t3tools/client-runtime/state/thread-status`; `Sidebar.logic.ts` no longer exports them.
- 5748: `apps/mobile/src/lib/mobileTheme.ts` re-exports `packages/shared/src/mobileTheme.ts`; `threadActivity.ts` became `packages/client-runtime/src/work-log/threadFeed.ts`.
- 5748: `formatBytes` is `@t3tools/shared/formatBytes`. The iOS theme and label patches edit the shared files.
- 5748: a formatter fixup on a line several patches sit beside conflicts once in its own commit and once in each later patch; resolve both to the wrapped line.
- `checks` reads the patch commits by position (`HEAD~<ios count>`): squash fixups (`rebase -i --autosquash`) before running it, or it tests the wrong commit.
- 5664: the route reveal's `findThread` scans the list only for the open row (`key === routeRowThreadKey`; an unsent draft names no thread, e9461c1012); `patches-tt/0002` keeps passing `subthreadKeys` beside it.
- 5651: `ChildProcessSpawner.makeHandle` needs `exitStatus` (upstream); `patches-tt/0011`'s sysctl fake in `HostResources.test.ts` sets it.
- 5651: side chats run `SIDE_CHAT_OWN_COMMANDS` (#47633); `patches-tt/0015` adds `chat.citeSelection` to that set.
- 5651: desktop updates poll hourly and on resume (#47132); `patches-tt/0005` keeps its services beside upstream's `powerMonitor`.
- 5597: upstream moved to General Translation v12 (#46460). `gt` and `msg` take tagged templates: ``gt`Open ${{ title }}` ``, ``gt({ context: "…" })`Cite` ``.
- 5597: `gt("…", vars)` no longer typechecks, and an ICU string in `msg("{count, plural, …}")` renders literally; plurals are ``msg`${plural({ count }, { one: part`…`, other: part`…` })}` ``.
- 5597: `msg` with values or context returns `string | Msg`; resolve it with `m()` before an `aria-label`. The resolver type is `M` from `gt-i18n` (`gt-i18n/types` is gone).
- 5597: `managedProvider` gained a `published` gate and the Claude and Codex drivers `awaitEnrichmentOnRefresh`; the usage-limits patch keeps both beside `pollUsageLimits`.
- 5597: the lineage group in `ThreadRelationshipsControl` is controlled (`onExpandedChange`); `patches-tt/0002` keeps its `GroupIcon` and reads the row's `childThread`.
- 5564: upstream removed `packages/provider-grok` (Grok Build SDK, #46363); its account read is `grokUsageResponseToLimits` in `cliproxyApi.ts`.
- 5564: the usage-limits patch sets `source: "account"` there; `checks` skips the typecheck of the removed package that `checks.json` still names.
- 5564: `readServerCpu(cgroup)` (#46267) replaces the inline cgroup and CPU reads in `HostResources.sample`; `patches-tt/0011` reads `perCpu` from it and keeps only its sibling and `darwinNoSmt` reads there.
- 5564: the opening-session socket subscription (#46295) sends only true flags; `shell-sync.test.ts` compares it with `SUBSCRIBE_FLAGS` (no `omitIdleSubagents`), the HTTP loads with `FAMILY_FLAGS`.
- 5564: upstream's boring folder rows offer Snooze in the time's place (#46765).
- 5479: upstream's Continue on another machine (#44775) hides moved copies after listing in `filterVisibleThreadListThreads` and adds its thread menu entry; `patches-tt/0002` keeps both.
- 5479: iOS swipe actions render in upstream's `SwipeActionSlot` (no element cache); `iconOnly` rides on it. `ThreadNavigationSidebar` keeps the patch's `resolveThreadListV2RowKey`, not `useSidebarRowThreadKey`.
- 5332: upstream's shared tooltip (#42671) replaced `Tooltip`/`TooltipProvider` with `SharedTooltipTrigger` (`label`) and `ThreadHoverCardTrigger`.
- 5332: the sidebar's `delay={150}` providers are gone; re-indent conflicts apply with `git apply --ignore-whitespace --reject`, then `vp fmt` the patch's files.
- 5332: tests that mock `ui/tooltip` also need a `ui/shared-tooltip` mock (`ThreadRelationshipsControl.kind.browser.test.tsx`).
- 5332: upstream made mobile fonts configurable (#43840); `patches-ios/0002` adds `jetbrains-sans`/`jetbrains-mono` as the iOS defaults.
- 5332: mobile theme tests mock `react-native`, since `mobileThemeRuntime` imports `fontFamilies`.
- 5332: the settled "Show more" label clamps to the page size upstream (`threadListV2ShowMoreAccessibilityLabel`); `patches-ios/0004` uses its own `threadListV2ShowMoreFamiliesAccessibilityLabel` for whole families.
- `git-guard` blocks `git add -A`/`git add .`, also inside a port worktree; stage each resolved file by name.
- A blocked command runs nothing at all: check for conflict markers (`rg -n '^(<<<<<<<|>>>>>>>) '`) before `continue`.
- `git checkout --merge <file>` re-creates a conflict; a misaligned conflict in a test file is easiest to resolve from the nightly's file plus the patch's added hunks, then compare the `+`/`-` lines with the patch.
- `checks` runs the desktop/server stack (`HEAD~<ios count>`) first; a failure there is fixed in the shared or `patches-tt/` commit, never in `patches-ios/`.
- `port --resume --dry-run` saying the patches do not keep the same code lines means the PR waits for review; expected whenever conflicts changed code.
- `port --resume` writes the patch folders and `covered-nightly.txt` here but opens no PR.
- Commit them as `chore: port patches to nightly <version>` on a branch and open the PR yourself.
- 4749 conflict: upstream sized the swipe actions from the measured row (`compactActions`, `rowHeight`, label constants) in `thread-swipe-actions.tsx`; `patches-ios/0004` keeps both and adds `iconOnlyActions`.
- Upstream PRs named in `docs/fork-changes.md`: #16699 closed unmerged 2026-11-27 and upstream has no opener provenance; the child-threads patch stays (Tim, 2026-11-27).
- 4838: upstream dropped `resolveSidebarRowThreadId`; `patches-tt/0002` keeps `resolveSidebarRowThreadKey`, iOS keeps `resolveThreadListV2RowKey` over upstream's `useSidebarRowThreadKey`.
- 4838: upstream refreshes the update check before a download (#37476, `downloadAvailableUpdate(refresh)`); the automatic covered download in `patches-tt/0005` passes `false` so it never fetches an uncovered nightly.
- 5009: upstream translated the app with gt-react (#37893); the `no-untranslated-copy` lint in `checks` fails on bare copy.
- Patch copy goes through `msg()` (resolved with `m`/a `MessageResolver`), `useGT()` (`gt("…")`) or `<T>`/`<Var>`. Call `useGT()` before an early return.
- A web unit test rendering a `useGT` component needs `initializeGT` from `gt-react` plus `<GTProvider locale="en">`.
- `initializeGTSPA` throws under Node; see `V2LifecycleRow.kind.test.tsx`.
- 5009: patch strings are not in the GT catalogs, so other locales show English; upstream's `i18n:check` is not part of our checks.
- 5258: `GhosttyTerminalSurface.create` subscribes to i18n and wraps the rest in `try` (#42872); `patches-tt/0007` keeps its `transparentBackground` guard around the canvas fill above `subscribeI18n`.
- 5230: the thread menu is `readMenu()` returning `{ items, run }` (`useThreadActionMenu.ts`); `patches-tt/0002` adds the subthread hooks above it and its two menu fields.
- 5230: settle and snooze go through `applySettle`/`applySnooze` and the offline triage queue (`threadCommands.ts`); `patches-tt/0002` keeps `withoutSettledBy` in `applySettle` and `lastSnoozeWakeAt` in unsnooze.
- 5230: the iOS row guard is `canSwipe`, not `canOperateThread`; `patches-ios/0004` keeps its family guide there.
- 5204: the server renamed `latestUserAuthoredMessageAt` to `latestResumingMessageAt` in `ProjectionSettlementCandidate`; `settlesWithOpener` (`patches-tt/0002`) omits the new name.
- 5204: upstream's new parent-divider test expects "Subagent of"; `patches-tt/0006` lowercases it to "subagent of" and its test.
- 5204: Background work's Open subagent is a `Button`, not an `InlineButton` (#38317); `patches-tt/0006` keeps the agent/subagent label inside it.
- 5138: upstream wraps the subagent divider label in `relation?.label ?? (...)`; `patches-tt/0006` needs the extra `)`.
- 5138: `workflowRun` sits next to the opener fields (`models.ts`, `orchestrationV2.ts`), the workflow RPCs next to the APNs ones.
- Browser tests on a fake clock: vitest-browser advances it 50 ms per 50 ms of real time a command (`userEvent.hover`, `click`) is pending.
- So a check that something has not happened yet after such a command holds the clock during it (`hoverWithClockHeld` in `SidebarThreadRow.workers.browser.test.tsx`); the Macs' hovers take 50 to 160 ms, devbox1's less.
- 5138: a browser test file that fails with `Failed to fetch dynamically imported module` right after a fresh install is a Vite flake; rerun `checks`.
- 5098: the server's `typecheck` is a `vite.config.ts` task (#30879), not a `package.json` script; `typechecker()` reads both, else `checks` falls back to `tsc` and fails in `effect-tsgo patch`.
- 5098: the sidebar meta line shows the environment, not the branch (#40736); row fixtures pass `environmentLabel`.
- 5098: `departingThreadKey`/`shelfRouteThreadKey` (#26661) also keep a departing child thread's family on the settled shelf (`useSidebarChildThreads` takes `shelfRouteThreadKey`).
- 5009: `ProviderHost` needs `compatibility` (`noCompatibilityPolicy` in test fixtures); Codex reads `config/read` before `thread/start`.
