# The excerpts

The rules behind the check-in confirmation, with tests. They need nothing installed: Node 22.18 or later, then `node --test excerpts/*.test.mjs` from the top of the repo. Node runs the TypeScript file as it is.

| File | What it decides | Why it exists |
|---|---|---|
| [pass-rules.ts](pass-rules.ts) | The day's word and colour; how the band breathes from that colour to white and back while its text stays readable; how long a check-in is good for; the confirmation's six-character code | A confirmation on a phone is easy to screenshot. The desk has no scanner, so the screen itself has to show it is live, and still be readable by every parent at every moment |
| [pass-rules.test.mjs](pass-rules.test.mjs) | 11 tests, each with a `GUARDS:` line naming the failure it exists to catch | Written for this repo |

## Where the code comes from

`pass-rules.ts` is a block of Base Lodge's `src/lib/pass-rules.ts`, copied with every line unchanged; only the header comment is added, and it says so. Base Lodge's file was read from the club site's own file when check-in was ported in November, and a script checked the excerpt against both:

- **Against Base Lodge's file, by text:** the excerpt's body appears in it word for word, and all 10 of its exported names are identical.
- **Against the club's live file, by behaviour:** the club's file has different comments, so the script compared what the two do instead: the day's mark for 1,200 days, the full keyframes and every pulse step for all thirteen colours, 256 codes and 500 contrast ratios. All 1,989 checks agreed.
- **Calibrated:** the same script caught each of three changes planted in a copy (a contrast threshold of 4.4, 40 pulse steps instead of 48, and one letter of the code alphabet).

The tests were calibrated the same way. Each of three planted faults made at least one test fail: a lower contrast threshold, the white-to-black switch removed, and a red day colour.

## What is not here

Everything that touches the database or a family: the lookup by four digits, the guessing limits, the record of each press, the one-hour window as the database computes it, and the pages. [docs/check-in.md](../docs/check-in.md) describes them.
