# Survey data and activity definitions

| Input | What it contains | Where it came from |
|---|---|---|
| [Published cells](raw/published.tsv) | Female and male means in the agency's original units, activity label, denominator and table number | [Survey reports by country and year](raw/sources.tsv) |
| [Activity crosswalk](raw/india_2024_activity_codes.csv) | Codes for the activities used in the eight diary outcomes, matched by the converted English label | India's 2024 Time Use Survey activity classification |
| `local/india_2024.parquet` | Person and activity records, including records without timed activities | [NSO person-file catalog](https://microdata.gov.in/NADA/index.php/catalog/236) · [Pinned public conversion](https://github.com/Vonter/india-timeuse-survey/tree/350335dd78e6f8f82694b600fca932615cde994f) |
| `derived/india_2024.duckdb` | The `days` table has one row per complete person-day, activity minutes, survey weight and household identifiers for pairing | [Preparation script](../scripts/01_prepare_diaries.py) · [Allocation SQL](../scripts/diary_days.sql) |

The preparation script downloads the 2024 extract on first use and verifies its hash before opening it. The two person-level files stay local. The historical and international comparisons use public tables. Each row in [the converted estimates](../tabs/estimates.csv) retains the original table or activity code and a link to the source. Weekly decimal hours are multiplied by 60 and divided by seven. For example, the 1998–99 female sleep cell of 61.30 hours per week becomes 525.4 minutes per day. The UK source uses hours and minutes, while the US source uses decimal hours.

The national per-person employment, domestic work and caregiving means for both Indian waves also appear together in [Figure 3 of the 2024 fact sheet](https://mospi.gov.in/sites/default/files/publication_reports/TUS_Factsheet_25022025.pdf).

The [2024 diary note](../notes/india_2024.md) documents who enters the analysis, simultaneous activities, weighted quantiles and checks against the national report. To inspect individual rows locally after `make prepare`, open `data/derived/india_2024.duckdb` in DuckDB and run:

```sql
SELECT age, gender, all_minutes, night_sleep, naps, domestic
FROM days ORDER BY person LIMIT 10;
```
