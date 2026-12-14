# Test cases

| Check | Expected result | Status |
| --- | --- | --- |
| Missing Burlington postal code | Fill with 05401 | Passed on source and test input |
| Duplicate with a different row ID | Keep the first matching line and record the dropped line | Passed on source and test input |
| Negative or unreadable sale amount | Remove the line and show the count in the quality report | Passed on test input |
| Invalid order date | Remove the line and show the count in the quality report | Passed on test input |
| Source versus cleaned sales | Difference at most 0.1% | Pass, 0.0124% |
| Oracle staging and fact totals | Both show 9,799 lines and 2,261,255.41 sales to two decimals | Pass on user's live check |
| Monthly trend and Top 10 | Match the SQL baseline | Monthly result and first ranked product confirmed in user's Oracle check. Full reference outputs independently checked. |
| Power BI total sales | Match 9,799 lines and 2,261,255.41 sales to two decimals | Deferred |
| West slicer | 3,140 lines and 710,219.68 sales | Reference checked. Slicer test deferred. |

The updated load and reporting queries were checked against an independent local model. The existing live Oracle schema already contains the imported rows. Use the read-only verification queries to recheck it.
