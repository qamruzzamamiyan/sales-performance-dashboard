# Data Quality Report

| Check | Result | Action |
|---|---|---|
| Null values | 11 (postal_code: 11) | Filled Burlington, Vermont with 05401 |
| Duplicate rows (ignoring row_id) | 1 (sales 281.37) | Removed |
| Invalid dates / ship before order | 0 | Removed |
| Negative amounts | 0 | Removed |
| Blank or unreadable sales amounts after date checks | 0 | Removed |

## Reconciliation

| Stage | Rows | Total sales |
|---|---|---|
| Raw CSV | 9800 | 2,261,536.78 |
| Clean CSV | 9799 | 2,261,255.41 |

Difference: 0.0124% (limit 0.1%)
