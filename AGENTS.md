# Agent instructions — weishaupt-ebus

Read this file first, then `docs/plan.md` (what to do next) and `docs/upstream-checklist.md` (what a
change must satisfy before it enters the fork, and before it is proposed upstream). A message whose
meaning comes from the vendor's software alone goes to `weishaupt` as a hypothesis, at the ebusd
user level `NOT_YET_CONFIRMED`: `docs/test-channel.md`.

## Goal

Publish proven eBUS message definitions for Weishaupt heating systems (WTC boilers, Kromschröder
WCM controllers) that any owner of such a system can use with ebusd, and keep adding what is
discovered later. Two tracks, in this order of priority:

1. **The fork is the deliverable.** The definitions are integrated on one branch of the fork of
   `ebusd-configuration` and published from it as compiled CSV releases. Work never waits for the
   upstream maintainer.
2. **Upstream in parallel.** The same definitions are kept ready as small pull requests to the
   official ebusd repositories maintained by john30, and proposed when the maintainer responds. A
   merged pull request is the best outcome, not a condition for progress.

Success is a published release that works on someone else's installation, not a working local setup.
The upstream form (rule 2) and the evidence (rule 3) apply to the fork exactly as to a pull request.

## Repositories

This repository is the workbench: plan, checks, evidence. It holds no definitions. The definitions
live in the forks, cloned under `repos/` (not versioned here, see `scripts/setup.sh`):

| Fork | Upstream | Holds |
|---|---|---|
| `aghulas/ebusd-configuration` | `john30/ebusd-configuration` | TypeSpec definitions, `src/wolf/`; integration branch and CSV releases |
| `aghulas/ebusd` | `john30/ebusd` | runtime CRC for Weishaupt messages; released builds |
| `aghulas/ebus-typespec` | `john30/ebus-typespec` | TypeSpec library: decorators, emitter |

The Home Assistant integration (`aghulas/ha-weishaupt`) is a separate project and is out of scope.
What it needs from here is one generated file per release, the metadata asset: its source is
`metadata/weishaupt.toml` on `weishaupt` in the configuration fork, its format is in
`docs/companion-contract.md` (with JSON Schemas under `schemas/`), and rules 3 and 4 apply to it
as to a definition.

## Rules

1. **TypeSpec is the only source.** Every definition is written in TypeSpec, in the fork of
   `ebusd-configuration`. CSV is a compiled output and is never edited by hand.
2. **Upstream form from the first commit.** English only. Follow `guidelines.md` of
   `ebusd-configuration` and the style guide of `ebus-typespec`. Run `scripts/check.sh` before every
   commit; a change is not ready while it reports a failure.
3. **Evidence for every definition.** A register, codec or value list enters `weishaupt` only with
   a record under `evidence/` showing how it was established (bus read, manual page, comparison
   with the vendor service tool). No evidence, no definition. One exception: a read-only
   hypothesis from the vendor's software may enter `weishaupt` at the ebusd user level
   `NOT_YET_CONFIRMED` on every line of its message, with its record in `hypotheses/`
   (`docs/test-channel.md`): no client sees it unless granted that level, and it has no write
   line. The checks refuse an unleveled message without evidence, a leveled message that is not
   a hypothesis, and a hypothesis that writes. Promotion removes the level and adds the
   evidence record. The test channel (branch `weishaupt-test`, pre-releases
   `weishaupt-<x.y.z>-test.<n>`) retired with the transition release 4.0.0, the first stable
   release that carries its hypotheses at the level. A proven, read-only second path to a value
   a public message reads or receives enters at the level `service` on every line, naming its twin,
   in its own circuit or another (`alternate` in the sidecar; `docs/test-channel.md`, "Alternate paths").
4. **Nothing site-specific.** No building, organisation or person names, no IP addresses, host names,
   credentials or serial numbers, in files, commit messages or pull request texts. Describe the test
   site only by its equipment. One exception: an outside contributor is credited by their public
   GitHub account in the "Contributors" sections of `README.md` and `docs/release-readme.md`.
5. **Small, reviewable commits.** Work lands directly on `weishaupt` (one topic per commit, useful
   on its own, never waiting for an upstream merge). Upstream pull request branches
   (`upstream/<topic>`) are cut on demand from `weishaupt` when proposed. An outside contribution
   keeps its author: review it, list its commit in `docs/outside-commits.txt`, then land that
   commit unchanged (never re-commit someone else's work under the fork's identity).
6. **Branch stays rebased** on upstream `master`, with a clean history: one topic per commit,
   message explaining what was observed and how.
7. **Read-only towards the heating system.** Work in this repository may read from a live bus. It
   never writes to a boiler or controller. Write tests belong to the operator of the installation.
8. **Ask before anything visible outside**: upstream, opening, retargeting or force-pushing a pull
   request, commenting on issues, pushing to a branch that backs an open pull request; in the forks,
   publishing a release.
9. **No mention of AI tools**: no co-author trailer, session link or tool name in commit messages,
   pull request texts, issue comments or files, in this repository and in the forks.

## Working loop

1. Pick the next open item in `docs/plan.md`, or the oldest entry in `docs/discoveries.md`.
2. Write or change the TypeSpec (and `src/fr.yaml` / `metadata/weishaupt.toml`) on `weishaupt` in
   the fork.
3. Add or update the evidence record and `evidence/fixtures.toml`.
4. Run `scripts/integrate.sh` (which runs `scripts/check.sh` with `METADATA=required` in a clean
   worktree) and `python3 -m unittest discover -s tests -v` when workbench scripts or schemas
   change. Fix until clean. `BENCH=1 scripts/integrate.sh` adds the test bench
   (`docs/bench.md`): the installations of `bench/profiles/` run end to end on a simulated bus,
   with stock and fork ebusd, those the changed CSV files can reach (`BENCH=full`: all);
   `scripts/release.sh` runs it in full on the archive before any release (runs that passed on
   the same tree are cached).
   A new installation met in the field (a contributor's scan and reads, an installation report)
   gets a profile there, its bytes cited from its evidence record.
5. Update `docs/plan.md` (and `CHANGELOG.md` on release) in the same session.
