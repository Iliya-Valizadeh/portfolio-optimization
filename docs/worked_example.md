# An example you can check by hand

Two industries, four days, $1,000 and a cost of 1% for each dollar traded. The real study uses a
smaller cost. A big one is easier to follow. The test
[test_the_example_worked_out_by_hand](../tests/test_simulate.py) runs the same numbers through the real code.

## Day 1, buy

I put half in A and half in B at the close. That is $1,000 of trading, so it <!-- not-a-claim -->
costs $10. I have $990 left, $495 in each. <!-- not-a-claim -->

## Day 2, drift

A rises 10% to $544.50. B falls 10% to $445.50. The total is still $990, but <!-- not-a-claim -->
A is now 55% of it. <!-- not-a-claim -->

## Day 3, back to equal

Prices don't move. At the close I sell $49.50 of A and buy $49.50 of B. <!-- not-a-claim -->
That is $99 of trading, or 10% of the portfolio. It costs $0.99, so $989.01 is left. <!-- not-a-claim -->

## Day 4, earn

A rises 2% and B rises 4%, so the equal mix rises 3%. The total is $1,018.68. <!-- not-a-claim -->

## Two things to notice

- Even the equal split has to trade. Prices push it away from equal, and going back costs money.
- [Turnover](glossary.md#turnover) counts both the selling and the buying, because both cost money.
