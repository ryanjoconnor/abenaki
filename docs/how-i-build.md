# How I build with coding agents

The club's site has 2,489 commits and 780 pull requests in its first 86 days, and all but 6 of its 1,243 non-merge commits were co-written with Claude. Speed like that is only useful if the site stays right, so most of my work is not the code. It is the system the agents work inside. This page describes that system as the repository records it.

## My part, and theirs

I am not an engineer by training. I decide what the club needs, what the site must refuse, and which trade-off wins. The agents plan, write, test and ship. When a call is mine, they leave it for me rather than guess, and a pull request says so in plain words: "Open for Ryan", "For Ryan's veto".

The record shows the split. The pull request that reworked the desk's log, for example, opens with my review of it: "I can't filter anything on the table", "why is it all in two different font types?", "Having two buttons there is silly". Each became a change in the same pull request.

## The rulebook

- **One short file every session reads.** It holds what the site is, who uses it, the stack, the rules that are never broken, and a map of where everything else lives. A test fails the build if it grows past 200 lines, so detail has to go somewhere it belongs.
- **Twenty-three rules files, loaded by path.** Each names the files it governs and loads only when a session touches them: check-in's rules load for check-in's code, the ticket rules for ticket code. A session gets the rules for what it is changing, and not a wall of everything.
- **Rulings with names and dates.** A decision is written down with who made it, when, and the words that settled it, so a later session cannot quietly reopen it. "Four digits, no sign-in, full names: Ryan's call, made knowing the risk."
- **Features documented against the code.** Each feature has its own page, which says when it was last checked against the code.

Some of the rules that are never broken: nothing stale is presented as current; no automatic refunds anywhere; budgets, minutes, pay and tax filings never appear on a public page; every outside link is checked before a deploy, and a wrong one fails the build; a board member sees a child's name but never a family's email or phone.

## Lanes

- **One lane, one pull request, nobody on main.** Several sessions run at once, each in its own copy of the repository (a git worktree) on its own branch.
- **No two lanes on one file.** `npm run lane-check` fails if another open pull request touches a file this one does. The rule dates from the first day: a change to the home page went straight to the main branch while a pull request was editing the same file, and git merged both without a word.
- **Lanes merge, never rebase**, and bring their branch up to date with one command when the main branch moves.
- **Only the integrating session writes the agents' shared memory.** Lanes report in their pull requests, so two sessions never overwrite each other's notes.

## The gate

Every pull request runs the same job: install, lint, all 540 tests, then a production build that first checks every outside link. The main branch only accepts a pull request when that job is green and the branch is current with main. The rule has been on since 8 September 2026, with no bypass, for admins too. A pull request that changes feature code must also name the tracker feature it belongs to.

The tests run on Node's own test runner with no framework. Rules that live in SQL are tested against PGlite, a Postgres that runs inside the test process with every migration applied: no server, no Docker and no key. All 540 run offline in about eight seconds, so there is never a reason to skip them.

The database has 74 migrations, applied by hand. Each is locked by its hash once applied, and the runner refuses one that has changed since.

## Checked where it is used

Before anything is pushed: the tests and the build, and every changed button clicked in a real browser at 360, 768, 1,024, 1,280 and 1,536 pixels wide where the layout changed. Pull requests record what was checked, and at which sizes.

## Bugs, and the rules they leave

Every bug is a GitHub issue with a label and a group, fixed by a pull request that says which issue it fixes: 53 issues so far, 45 of them bugs. When a mistake could happen again, the fix comes with a rule in the right rules file, dated. The check-in feature alone left six; [docs/check-in.md](check-in.md) lists them.

## Keeping it from sprawling

- **The rule of three.** A third copy of anything must be pulled into one place before it lands. A map of what has been consolidated, and a weekly check for drift, keep that honest.
- **Read-only reviews.** A review of the whole codebase on 3 November ran as four read-only surveys in parallel, and the integrating session re-checked their main claims at the source before acting on them.
