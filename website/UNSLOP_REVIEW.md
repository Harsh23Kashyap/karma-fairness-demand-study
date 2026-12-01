# Unslop review

Reviewed against references/signs.md from Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots opened as images: qa/screenshots/desktop-home.png, qa/screenshots/tablet-text-200.png, qa/screenshots/phone-text-250.png (3 of the 3 allowed).

## Direction

- Product: a reader checks whether Karma's fairness lead over max-min holds on our Snowset demand, window by window.
- Character: exact, ruled, a little old-fashioned.
- World: a ledger book, umber ink on cream paper, a red margin rule.
- Moments: the window ledger and the four-bar fairness chart.
- Signature: the margin rule left of every ledger block.

## Signs found and fixed

- Chart: a group label ("Relative sizes kept") sat on top of its first bar in the desktop shot. Fixed by adding 8 px above each bar group and widening the gap between groups.
- Layout at enlarged text: at 200% text on a tablet and 250% on a phone the first screen and the bench kept two columns, squeezing the saved ledger and the evidence ledger to a few words per line. The column rules were in fixed fractions; they now use auto-fit with rem minimums, so both stack to one full-width column. Measured after the fix: every block 672 px wide at 768 px and 200% text, 310 px at 390 px and 250% text.
- Ledger rows overflowed sideways at enlarged text because the name and value columns had fixed widths. The bar now sits on its own line under the name and value.
- Template chrome: a middle dot separated the window time from the scaling in ledger headings. Replaced with a comma.

## Signs checked and absent

No gradients, glows, blobs or glass surfaces; no uppercase tracked labels; headings at weight 400 to 500; no emoji or icons; no hype words or exclamation marks; one accent used on the leading side of each ledger, the primary buttons and the key figures; one chart with one highlight colour; spacing on the 4 px grid; one short transition (bar scale, 200 ms ease-out), removed under reduced motion.

## QA

Full QA run 1: 35 of 40 checks passed (overflow at 200% and 250% text, reduced-motion path, layout shift on load). Fixed: `[hidden]` now wins over the button display rule, main reserves the viewport height so the footer does not shift, ledger rows wrap. Run 2: 40 of 40. Run 3 after the Unslop fixes: 40 of 40. Earlier reports are in qa/history/.
