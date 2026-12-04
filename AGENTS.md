# Porting the patches to a new T3 Code nightly

The patches in `patches/` are commits made against the upstream commit in `patches/base.txt`.
Carry them onto the user's nightly with every feature still working.

## Start

Every update or port also runs the upstream check in
[docs/fork-changes.md](docs/fork-changes.md#checking-an-update), step 2, for each row that ports an
upstream PR or works around an upstream issue (`status`, `build`, `update` and `server` print the
PRs in `ported-prs.json`). The fork's loop (`port`, `continue`, `checks`): [docs/porting.md](docs/porting.md).

1. Run `python3 ./t3code-customize build` (`python` on Windows). It reads the installed app's
   upstream commit and applies the patches in the private checkout `<cache>/t3code`
   ([README.md](README.md#good-to-know)). `--app` overrides the app path.
2. A conflict leaves a stopped rebase in that checkout; a failing test or typecheck leaves the
   commits in place.

## Fix

Work only in that checkout and this repo.

- Conflicts: resolve, `git add`, `git -c core.editor=true rebase --continue`. Keep upstream's
  change and port the patch on top; when upstream moved a file, follow the new location and APIs.
- Failing checks: `git commit --fixup=<sha>`, then
  `git -c sequence.editor=true rebase -i --autosquash <nightly commit>`. One commit per patch.
- A test file that moved upstream: update its path in `checks.json`.
- Install with exactly `pnpm install --frozen-lockfile --ignore-scripts`.

Do not drop a patch, delete or weaken a test, or skip a check to get green. If a feature cannot
be ported sensibly, stop and explain why.

## Finish

If `t3code-customize` started you, stop once the checks in `checks.json` pass; it continues the
build. Otherwise run `build --resume`, which reruns the checks, builds, installs and writes the
ported commits to `patches/`. `build --resume` claims the stopped checkout, so no unattended run
cleans it up. Leave the checkout clean with no rebase in progress.

End with a short report: what changed upstream, what you changed and where, whether the build
succeeded. Separate fixture tests, native process checks and real desktop startup evidence.

## Fork changes

Tim's fork of [btsouth/t3code-customize](https://github.com/btsouth/t3code-customize). Every
update carries the fork's own changes forward and confirms upstream did not break or duplicate them.

**This repo is public.** Never commit secrets or private data: keys, tokens, passwords, `.p8` or
`.bin` contents, pairing URLs, Tailscale IPs, customer names, log excerpts with personal data.
Name where a secret lives (a 1Password item, a path under `~/.t3/userdata/secrets/`), never its
value, and check the staged diff before every commit.

### Ownership

Upstream owns, never commit changes to: `patches/*.patch`, `patches/base.txt`, `checks.json`,
the Linux, Windows and macOS build and launch paths in `t3code-customize`, `platform_support.py`,
`macos/`, `install.ps1`, `docs/macos.md`, and `tests/` except the fork's own test files.

The fork owns, commit changes to: `patches-port/`, `patches-tt/`, `patches-ios/`, `checks-tt.json`,
`checks-ios.json`, `skip-shared.json`, `skip-own.json`, `ios.json`, `ported-prs.json`,
`covered-nightly.txt` (written by the port export), `known-upstream-failures.json`, `machines.json`,
`.agents/playbooks/`, `wiki/`, `CLAUDE.md`, `docs/{fork-changes,machines,porting}.md`, this section, the
update, autoupdate, server, fleet, ios and skip code in `t3code-customize`, and the fork's
`tests/test_*.py` files.

- A port of the shared patches goes to `patches-port/` (own `base.txt`), never to `patches/`.
  Builds use it while it targets a newer nightly than `patches/base.txt`; once upstream catches up
  the tool says it is unused: delete it in a commit.
- Leave a shared patch out through `skip-shared.json`, an own patch through `skip-own.json`
  (by subject, with their check entries); never delete from `patches/` or edit `checks.json`.
  A port still applies and exports skipped own patches.
- Every change to T3 Code itself is one commit in `patches-tt/`, with tests in `checks-tt.json`
  and a row in [docs/fork-changes.md](docs/fork-changes.md); never fold it into a shared patch.
- A change only the iOS app needs is one commit in `patches-ios/`, with tests in `checks-ios.json`
  and a row in docs/fork-changes.md. Only `t3code-customize ios` applies it, after `patches-tt/`.
  Shared code moved for iOS keeps the old module as a re-export and the old test files in place,
  because `checks-tt.json` names them.

### Where the rest lives

- Porting: [docs/porting.md](docs/porting.md).
- Own patches and tool behaviour, their files and checks (a new one adds a row):
  [docs/fork-changes.md](docs/fork-changes.md).
- Machines, idle gate, the standing grant for unattended ports: [docs/machines.md](docs/machines.md).
- "update", "zijn er updates", "update alles": [.agents/playbooks/update.md](.agents/playbooks/update.md).
- After every pushed change run `./t3code-customize fleet` and report the summary per machine
  (from a T3 agent it detaches: read its journal in a later turn).
- Python stays compatible with macOS's system Python 3.9. Before reporting a script change:
  `python3 -m py_compile t3code-customize`, `python3 -m unittest discover -s tests`,
  `./t3code-customize status`.
- Merging upstream `t3code-customize` by hand: keep the fork's `update`, `autoupdate`, `server`,
  `fleet`, `port`, `continue`, `checks`, `ios`, skip code, the lock that names its holder and
  Python 3.9 compatibility, then run those checks.

## Project memory

`wiki/`: read `wiki/index.md` first, write by `wiki/RULES.md`, `python3 wiki/lint.py` exits 0 before
you finish, `wiki/DREAM.md`. Machine and harness facts outside this fork: `~/Devops/ttagent-memory`.

## Agent skills

- Issues: GitHub on `timvdhoorn/t3code-customize-tt` via `gh`: `docs/agents/issue-tracker.md`.
- Labels: `docs/agents/triage-labels.md`.
