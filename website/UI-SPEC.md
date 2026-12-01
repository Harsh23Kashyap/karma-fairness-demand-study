# UI spec: Karma credit ledger

## Audience and job

A systems researcher, Rachit Agarwal's group in the first place, who knows Karma (OSDI 2023) and wants to see in two minutes what we reran, how close it came, what we changed and what a single window looks like. The page's one job: show that Karma's fairness lead over max-min on our Snowset demand depends on whether users have equal average demand, and let the reader check that on any of the 9 windows.

## Visual direction

The research object is a credit ledger. Karma charges users credits when they borrow slices beyond their fair share and pays credits when they lend, so the page borrows the look of an accounts book: warm paper, umber ink, a ruled red margin line, two columns per row. Each scaling gets one ledger row with Karma on one side and max-min on the other. Nothing glows; the only colour moments are the umber accent on the leading side of a row and the one chart.

- Character: exact, ruled, a little old-fashioned.
- World: a ledger book on a desk, ink on cream paper, a margin rule.
- Moment: the window ledger in the bench, and the four-bar fairness chart.
- Signature: the ledger rule, a thin vertical margin line left of every ledger block.

## Type pairing

Rockwell (fallback Roboto Slab, Georgia) for headings at weight 400 to 500; Charter (fallback Iowan Old Style, Georgia) for text; Menlo (fallback ui-monospace) for window times, counts and figures with tabular numerals. Sizes 14, 16, 20, 25, 32 px.

## Palette with contrast

Light: paper #fbf7ef, raised #f3ecdf, ink #2a211b, muted ink #5d5047, accent #5e2a07, rule #b4553f (margin line, decorative), hairline #d9cdb9. Dark: paper #1d1814, raised #28211b, ink #f1e9de, muted #c9bba9, accent #e9a06f. Text pairs are listed in palette.json and checked to 4.5:1 or better; the accent on paper is 11.6:1.

## Spacing

4 px grid: 8 inside groups, 16 between rows, 32 between sections, page edge 24 (16 on phones). One ledger row height.

## Layout archetype

Split first screen: question, paper result and our finding with denominators on the left; one saved window's ledger on the right (2018-02-24 21:00 UTC, the window with the largest common-scaling gap). Then the paper half beside our half, each under a heading naming its setting. Then the window bench (list, scaling switch, evidence ledger, compare picker, export). Then the one chart. Then closed disclosures for methods, limits, evidence and sources. Collapses to one column under 760 px and at 200% text.

## Signature visualisation

The window ledger: for the chosen window and scaling, Karma and max-min fairness side by side with a bar drawn to scale on a 0 to 1 ruler, the leading side in accent ink, the gap D written beside it. The chart: mean fairness for Karma and max-min under each scaling, four bars, values from claims C3 and C4.

## Control states

Buttons and list items are at least 44 px tall. Selected window: accent left border plus `aria-pressed`. Focus: 3 px accent outline with 2 px offset. Disabled is not used. Scaling switch is a radio group.

## Motion

One user-started walk-through steps through the 9 windows at 1.2 s per step, stops at the last window, pauses on a hidden tab, and under reduced motion the Play button is hidden and the full list is shown at once.

## Copy tone

Plain, specific, numbers with denominators, no exclamation marks, sentence case labels. The difference from the paper is framed as a difference in setup.

## Numbers

Every number in the static page and the chart comes from claims.json display values. Per-window values in the bench come from results/extension-run-2/windows.json, projected by build/project_data.py only after the validator passed (29 of 29 checks) and its input hashes match, and compared back field by field by build/check_projection.py.

## References and the decision each informed

1. Karma paper, Figure 6(e): the min/max fairness metric and the strict, max-min, Karma ordering decided which three schemes the ledger names.
2. Unslop by Damir Sokolovsky, references/signs.md: no uppercase tracked labels, one accent used once or twice per screen, one chart with one highlight colour.
3. Double-entry ledger paper with a red margin rule: the signature line and the two-column row.
4. The /ui skill colour rule: muted warm neutrals, no purple, no pure black.
