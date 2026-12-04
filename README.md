<img src="assets/hero.svg" width="100%" alt="Abenaki: a real ski club runs on it, and I built it with coding agents. A phone shows a parent's check-in confirmation as the club's site draws it, with invented skiers: a band reading Checked in, Saturday, January 9, a clock ticking to the second and today's word, SUMMIT, on today's colour. The band breathes to white and back every three seconds. Below it: two skiers checked in with a season pass on file, the phone's last four digits, a six-character code, and Show this screen at the lodge desk by 10:38am for your pass.">

Abenaki is the website of a youth ski club in New Hampshire, and the system the club runs on: [abenakiskiteam.org](https://www.abenakiskiteam.org). Families sign up, register, buy tickets, volunteer and give on it. The board runs events, tickets, volunteers, programs and members from its admin pages, and the lodge desk runs check-in. It replaced the club's Wix site on 20 October 2026, 43 days after the first commit. I built it with Claude Code: I decided what it must do and what it must refuse, and coding agents wrote the code, in parallel, through one gate.

This write-up is about one feature above all: **parents checking their kids in from the parking lot.** It is the clearest example of how the whole site was built: a real problem, a fast first version, and every lesson turned into a rule.

> **Published as a write-up, with excerpts.** The club's code stays private, because it holds the club's accounts and its families' data. [excerpts/](excerpts/) has the check-in screen's rules, copied with every line unchanged, and 11 tests you can run with Node and nothing installed.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ryanjoconnor/abenaki/raw/main/assets/stats-dark.svg">
  <img src="assets/stats-light.svg" alt="43 days from first commit to the live site. 780 pull requests, 770 merged. 1,243 changes, all but 6 co-written with Claude. 540 automated tests, run offline in 8 seconds. 4 digits: all a parent types to check in." width="100%">
</picture>

<details>
<summary><b>The systems, and the rest of the numbers</b></summary>

| | |
|---|---|
| **Live** | [abenakiskiteam.org](https://www.abenakiskiteam.org) since 20 October 2026, replacing a Wix site. Parent check-in since 2 November |
| **Stack** | Next.js 16 and React 19 in TypeScript, Tailwind CSS, Postgres on Neon in plain SQL with no ORM, hosted on Vercel. Payments through the club's own Stripe account; email through Resend, newsletters through Mailchimp |
| **Sign-in** | No passwords anywhere. Families and the board get a code by email. Parent check-in needs no sign-in at all |
| **Code** | About 98,000 lines of TypeScript, 74 database migrations, 48 test files. Check-in alone is about 3,600 lines |
| **History** | 2,489 commits on main from 7 September to 1 December 2026: 1,246 merges and 1,243 changes, 1,237 of them co-written with Claude. 780 pull requests, 770 merged |
| **Tests** | 540, on Node's own test runner, offline in about 8 seconds. Database rules run against an in-process Postgres with every migration applied. Every pull request must pass them, with lint and a production build |
| **Bugs** | Every one is a GitHub issue with a label, fixed by a pull request that names it: 53 issues, 45 of them bugs |

</details>

## The problem

The hill runs on paper day passes. Every skier on a season pass had to queue at the desk in a very small lodge, say who they were, and wait while someone found them on a list. In my words when I asked for this, on 2 November 2026: "every day they have to go into Abenaki's lodge, which is already very small, check in with the front desk, and then get a pass for the day."

The fix had to work for a parent standing in a cold parking lot with a phone, and for a volunteer at the desk with no training and no scanner. So the parent does the identifying, outside, and the desk only has to glance.

## Parent check-in

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ryanjoconnor/abenaki/raw/main/assets/flow-dark.svg">
  <img src="assets/flow-light.svg" alt="Parent check-in in five steps, with invented skiers. 1, scan the sign: a QR code on the hill opens the check-in page. 2, four digits: the last four digits of a phone the club has for the family; no sign-in. 3, tick who's skiing: the family's skiers come up already ticked. 4, show the screen: the confirmation in today's colour and word, breathing, the clock ticking. 5, get the pass: the desk's screen shows today's word, the desk matches it and hands over a paper day pass. From the second day the phone remembers the family for the season, so the scan opens straight on step 3." width="100%">
</picture>

A parent scans the code on the hill, types the last four digits of a phone the club has for the family, and sees their skiers already ticked. One press of **Check in** and the phone shows a confirmation to hold up at the desk. From the second day, the phone remembers the family for the season, so the scan opens straight on the skiers.

- **No account, on purpose.** A sign-in in a parking lot in January is where this would fail. Four digits and no sign-in was my call, made knowing the risk, and guessing limits per internet address and per phone stand in for a password.
- **Only your own skiers.** The server re-reads which skiers those four digits reach and drops anything else that was posted, so a doctored form cannot check in another family's child.
- **The phone keeps a token, never the digits.**
- **It works with JavaScript off.** Every step is a plain form post, so it works on any phone and can be tried from the command line.
- **A missing season pass never blocks anyone.** The desk sees it and decides.

The desk has its own page: today's date and today's word in large type, every check-in with who made it and from which phone ending, filters, date ranges and a download. Desk volunteers get a role that opens check-in and the QR codes and nothing else on the site, because that log lists children by name.

## Hard to fake, without a scanner

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ryanjoconnor/abenaki/raw/main/assets/fake-dark.svg">
  <img src="assets/fake-light.svg" alt="Hard to fake. Left: the thirteen day words and colours, one a day, none of them red. Right: one three-second breath of the band on a Summit day, from blue to white and back, as nine frames and a chart of contrast: white text reads on blue and fades as the band whitens, black text does the reverse, and what the band shows switches between them where both read equally, so it never drops below 4.5 to 1. Below: a live clock, good for one hour on the database's clock, one check-in a day, and an old screen reads Not today's check-in." width="100%">
</picture>

A confirmation on a phone is easy to screenshot and pass around. Making the desk scan something would have slowed the line down again, so the screen itself has to look alive. My brief on 7 November: "visually clear that the user is presenting a bonafide check in and not a screen shot."

- **Today's word and colour.** The same on every phone today, different tomorrow. There are thirteen, so consecutive days never share one and the same weekday waits thirteen weeks to repeat. None is red, because red reads as an error.
- **The band breathes.** It fades to white and back every three seconds. A plain fade would make white text vanish, so the code works out every frame and switches the text from white to black exactly where both read equally, about 4.6 to 1. It never drops below 4.5 to 1, the accessibility standard for text, and a test proves it for all thirteen colours.
- **A live clock**, to the second.
- **One hour, on the database's clock.** "Otherwise, they can present their card later in the day (when there's a staff change) and try to redeem twice." The hour runs from a skier's first check-in of the day, pressing again opens no new hour, and the phone only counts down from the server's number, so neither a sleeping phone nor a clock set back keeps a screen open.
- **An old screen says so.** Another day's confirmation reads "Not today's check-in".

The day words, the breathing band and the codes are in [the excerpts](excerpts/), with the tests.

## How it grew

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ryanjoconnor/abenaki/raw/main/assets/timeline-dark.svg">
  <img src="assets/timeline-light.svg" alt="How parent check-in grew. 2 November, first version: four digits, ticked skiers, the confirmation, the desk's log and guessing limits. 3 November, hardened: no red, with thirteen new words; the QR code's logo cut to 45 percent after 23 of 301 test codes failed to scan. 7 November, harder to fake: the band breathes, and a check-in is good for an hour, said before the press. 11 November, reused: volunteers check themselves in with the same four digits, on their own door. 24 to 28 November, made a product: ported into Base Lodge as an add-on." width="100%">
</picture>

The first version went live on 2 November with the desk's log and the guessing limits. Over the next nine days, using it for real changed it:

- **A code one phone in twelve could not read.** My own test RSVP would not scan. The club's logo in the middle of each QR code covered too much of it for three of the eight patterns a QR code can take, and 23 of 301 random codes failed. The first test had only ever checked two fixed codes that happened to get kind patterns. The logo is now 45% of the width, proved by decoding random codes under all eight patterns with the door scanner's own library: "proved, not tuned".
- **Red.** One day was red, and red reads as an error. Thirteen new words and colours, none of them red.
- **Testers who could not test.** A tester first showed up as the skier, so ticking two children could not be tried. Now a tester is a real adult with "Child 1" and "Child 2" under them, and those are the only made-up names in the system.
- **Screenshots and double passes.** The breathing band and the one-hour window, on 7 November. Eleven minutes later the hour was stated under the button too, so a parent reads it before pressing, not after.

On 11 November the volunteers' own check-in started reusing the same four-digit lookup, each on its own door. From 24 to 28 November the whole feature was ported into Base Lodge (below).

## How I build with coding agents

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ryanjoconnor/abenaki/raw/main/assets/lanes-dark.svg">
  <img src="assets/lanes-light.svg" alt="How I build with agents: many sessions at once, one gate to the live site. Me: what to build, what it must refuse and why, in my own words, dated. That feeds the rulebook: a short file every session reads, under 200 lines, and 23 rules files, each loaded only for the code it covers. Four lanes run at once, each a coding session in its own copy of the code, each ending in a pull request; a lane check refuses two open pull requests that touch the same file. All pass one gate: lint and 540 tests, a production build, every outside link checked, current with main, and no bypass for anyone. Then the live site deploys on merge. When something goes wrong, a new rule is written, dated, and goes back into the rulebook." width="100%">
</picture>

I am not an engineer by training. My part is deciding: what the club needs, what the site must refuse, and which trade-off wins when two good ideas collide. The agents' part is everything else, and the system around them is what makes that safe at this speed.

- **The rulebook.** Every session reads one short file, kept under 200 lines by a test. Twenty-three more rules files each load only when a session touches the code they cover. Rulings are written down with who made them, when, and the words that settled it, so the next session does not reopen them.
- **Lanes.** Several sessions work at once, each in its own copy of the code on its own branch. One lane, one pull request, and nobody works on the main branch. A lane check refuses a second open pull request that touches the same file. That rule came from the first day, when a change to the home page went straight to the main branch while a pull request was editing the same file.
- **One gate, no bypass.** Every pull request must pass lint, all 540 tests and a production build that first checks every outside link, and it must be current with the main branch. That rule has been on since 8 September, for admins too.
- **Checked where it is used.** Before anything is pushed, the tests and the build run, and every changed button is clicked in a real browser at five widths, from 360 pixels to 1,536.
- **Every lesson becomes a rule.** A bug is an issue with a label, fixed by a pull request that names it. A mistake that could happen again becomes a dated rule, like the 45% logo above.

The full process, with examples from the record, is in [docs/how-i-build.md](docs/how-i-build.md). Check-in in more depth, including what the desk sees, is in [docs/check-in.md](docs/check-in.md).

## What it became

Abenaki is the seed of [Base Lodge](https://baselodge.io), my product for youth ski clubs: one system that many clubs can run their season on. The club keeps its own hand-built site and moves onto Base Lodge's data one feature at a time, each once it works on a demo club with invented families. Check-in was ported between 24 and 28 November as an add-on, and Base Lodge's version reads skiers straight from registrations, so a family that registers in the morning can check in that afternoon.

## Where it fits

This is the one case study in the series that is a product you can visit. The same way of working runs through the others: [Front Desk](https://github.com/ryanjoconnor/front-desk) and [Ad Shop](https://github.com/ryanjoconnor/ad-shop) are agent teams that run parts of a business, and [Custom Connectors](https://github.com/ryanjoconnor/custom-connectors) is the plumbing that lets my sessions work in the club's Google account alongside my others.

The graphics on this page are drawn by code, and the band in them breathes with the site's own keyframes: [graphics/](graphics/).
