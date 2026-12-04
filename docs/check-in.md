# Parent check-in, in depth

This page goes one level below [the README](../README.md). Inside the code the feature is called **Paper Pass Management**, a name for the team that never appears on a page; families only ever see "Check in". The name exists because the site has three different check-ins (this one, volunteers' check-in for worker credits, and the ticket door), and "check-in" alone could mean any of them.

Every skier, phone ending and code on this page is invented.

## What a parent does

1. **Scans the code on the hill.** It opens the check-in page and records which sign was scanned.
2. **Types the last four digits of a phone the club has for the family**, then presses "Find my skiers". Under the box: "The phone number you registered with." No account, no password, no sign-in.
3. **Sees the family's skiers, already ticked**, under "Who's skiing today?". A skier already in today shows "Already checked in today" with no box.
4. **Reads the hour.** Under the button: "Confirmations close one hour after check in. Please pick up your passes before the window closes."
5. **Presses "Check in".** The phone opens the confirmation.
6. **Shows the confirmation at the desk.** At the top, a band in today's colour with today's word, "Checked in", the date and a clock ticking to the second; the band breathes to white and back every three seconds. Below it, each skier with their programs and check-in time, and "Season pass on file" once the hill's pass list is loaded. Then the phone's last four digits, a six-character code, and "Show this screen at the lodge desk by 10:38am for your pass."
7. **After the hour**, the band turns to "Check-in closed" by itself, even with the phone offline, and asks the parent to see the desk.
8. **The next day**, the phone remembers the family for the season, so the scan opens straight on the skiers. "Not your family? Use a different number" forgets it.

When something goes wrong, the message offers the same way out: check in at the desk.

## What the desk sees

- **Check-Ins.** Today's date and today's word in large type, so the desk can match the parent's screen and spot an old screenshot. Totals for today, the week, the month and the season. Date ranges from today to all season, search by name, phone digits or code, a program filter, a season pass filter, sortable columns, and a download of exactly the rows in view.
- **Who checked them in.** The parent in that skier's family whose phone ends in the digits typed, worked out each time the log is read and never stored.
- **The word and the code do different jobs.** The word is the same on every screen today, so it catches another day's screenshot. The code belongs to one check-in, so the desk can look it up.
- **Season passes.** The town's pass list for the hill, uploaded as a spreadsheet and read by its column headings, so a file laid out differently still reads correctly. A file it cannot read is refused rather than guessed at, because a list read one column over would mark every skier as having no pass.
- **QR codes.** The hill's code in two looks, yellow for screens and black and white for print, with the club's logo in the middle, downloaded together.
- **Testers.** A real adult with one to four placeholder children named "Child 1", "Child 2" and so on, so the live system can be tried end to end without a real child.

Two roles reach these pages. The fuller one opens all three. The one for desk volunteers opens Check-Ins and QR codes only. Neither opens anything else on the site, and neither is part of the board's general views, because the log lists children by name.

## The rules it keeps

- **Only skiers the four digits reach.** Whatever a form posts, the server re-reads the family's skiers and checks in only those. A skier must be registered this season with a program, or be a tester's child.
- **Two families can share four digits.** Both show. That is the trade for not needing an account.
- **Guessing limits instead of a password.** A run of numbers that match nobody from one internet address, or too many lookups from one phone, is refused for a while. A number that matches does not count against the address, so a lodge full of parents on one Wi-Fi network is never locked out.
- **The phone keeps a token, never the digits.**
- **Each check-in is good for an hour, counted by the database.** The hour starts at a skier's first check-in of the day. A second press later in the day opens no new hour, because the database records one check-in per skier per day and ignores the rest. The phone only counts down from the server's number, and it uses whichever of its two clocks has moved further, so neither a phone that slept nor a clock set back keeps a screen open.
- **A missing pass never blocks a skier.** The desk sees it and decides.
- **The daily import has a brake.** Skiers arrive each morning from the club's registration system. A list with fewer than half the skiers the site already has is refused as a broken export instead of quietly removing children.
- **Plain forms.** Every step posts a normal form and redirects, so it works with JavaScript off and can be exercised with a command-line tool.
- **Out of search engines.** The check-in pages tell search engines not to index them.

## Dates

| Date | What shipped |
|---|---|
| 2 Nov 2026 | The first version: the four-digit page, the confirmation, the record of every press, the skiers import, season passes and guessing limits. Later that evening: the desk's log, the lodge roles and testers with children |
| 2 to 3 Nov | Date ranges, one toolbar, filters, one typeface, the QR download, and who checked each skier in |
| 3 Nov | Thirteen new day words with no red. The QR code's logo cut to 45%. The feature given its internal name |
| 7 Nov | The breathing band and the one-hour window; eleven minutes later, the hour stated before the press |
| 11 Nov | Volunteers' self check-in reuses the four-digit lookup, each door counted on its own |
| 24 to 28 Nov | Ported into Base Lodge as an add-on |

## What went wrong, and the rule each left

- **A QR code one phone in twelve could not read** (3 Nov). The logo plate at half the code's width hid too much of it under three of the eight patterns a QR code can take: 23 of 301 random codes failed. The first test had decoded two fixed codes, both of which happened to get kind patterns. Rule: the plate is 45%, and a test decodes random codes under all eight patterns with the door scanner's own library. "Make it no larger, and never by eye."
- **A name that clashed** (2 Nov). The desk's role was first called "Front Desk", and renamed five minutes later, because Front Desk is the name of my customer-email agents. Rule: never "Front Desk" here, and the feature got a name of its own.
- **Testers could not test the real thing.** A tester was first a single skier in their own name, so the screen showed the parent as the skier and ticking two children could not be tried. Rule: a tester is a real adult with placeholder children, and "Child 1" is the only made-up name.
- **Screenshots and double passes** (raised after launch, 7 Nov). Rule: "Never stop the pulse to hold the colour still, never count the hour on the phone's clock, and never let a second press start a new one."
- **Red** (3 Nov). One day was red, and three more looked close to red on a phone. Rule: no red, because red reads as an error.
- **One page, then tabs, then a menu** (2 to 3 Nov). The desk's pages changed shape three times within hours. Rule: they are one folded group of three pages in the sidebar, never tabs on the page.

## In Base Lodge

Base Lodge, my product for youth ski clubs, took the feature as an add-on between 24 and 28 November, with its own tests. Its biggest change for families: skiers are read live from registrations rather than from a morning import, so a family that registers in the morning can check in that afternoon. Its source file names the club's file it was read from, and [the excerpts](../excerpts/) are taken from it.
