# Gender gaps in daily time use

How different are women's and men's days in India, and how large are the same differences elsewhere? The [comparison table](results.md) gives female minus male minutes per day for India, Bangladesh, Pakistan, the UK, and the US. Below it are the two means, the activity label used in each survey, and the published table behind every estimate.

The 1998–99 Indian diaries found about seven minutes' difference in sleep and five in conversation across six states. The very same diaries put the cooking gap at two hours. In 2024 the national female sleep average was eight minutes higher than the male average in India and nine minutes higher in the US. These are comparisons of group averages. They describe reported duration and do not measure control over time, sleep quality, or equality within couples. [Indian pilot, Tables 5.12–5.13](https://mospi.gov.in/sites/default/files/publication_reports/Report%20of%20the%20Time%20Use%20Survey-Final.pdf) · [India, Statement 40](https://mospi.gov.in/sites/default/files/publication_reports/TUS_Report_2024_28.03.2025F.pdf) · [US, Table A-1](https://www.bls.gov/tus/tables/a1-2024.pdf)

## Reproduce the comparison

Run from the repository root with Python 3.9 or later. The calculation uses only the standard library and runs offline.

```sh
make build
make check
```

The build writes the [human-readable tables](results.md) and [estimates in CSV format](estimates.csv). The check regenerates both in memory and compares them with the saved files. It also tests known values for the unit conversion, sign, UK category sum, and Pakistan denominator. Run `make ci-docker` for the same checks in a standard Python image.

## Inputs and calculation

- [Published values](data/published.tsv) contains one row per survey and selected activity, with the female and male estimates as printed. The activity name groups related measures for display. The source label and table or activity code identify the actual measure. Rows for broader groups and their components overlap.
- [Sources](data/sources.tsv) records the country, survey dates, geography, age range, and original publication or API URL. Each published row links to one source ID. Absent activity rows mean that this extract has no estimate for that comparison.
- The calculation multiplies decimal hours per day by 60, converts weekly hours by multiplying by 60 and dividing by 7, and parses UK clock times as hours and minutes. It subtracts male from female minutes before display rounding. Extra decimals in the generated output reflect arithmetic on published estimates. The tables supply descriptive comparisons without survey standard errors.
- UK social life sums the two published activity codes for visits and gatherings and for other social life (AC51A and AC51B). The sources file links directly to the Eurostat query. Its wave label is 2010, while the UK diaries were collected in 2014–15. [UK Data Service, study 8128](https://datacatalogue.ukdataservice.ac.uk/studies/study/8128)

## Reading differences across surveys

The early Indian survey covered Gujarat, Haryana, Madhya Pradesh, Meghalaya, Odisha and Tamil Nadu. The later Indian surveys cover the country. Ages differ across surveys, and the Bangladesh interviews took place in early 2021 during the pandemic. The US estimate uses 2024 to match India's national round. No age standardization has been applied. [Indian pilot catalog](https://microdata.gov.in/NADA/index.php/catalog/140) · [Bangladesh Bureau of Statistics](https://file-khulna.portal.gov.bd/uploads/3eaa290c-fbed-454c-8f7d-3512306d5e45/65a/39f/96a/65a39f96a5c92407452333.pdf)

The modern Indian and Bangladesh socializing totals include religious and community activities. In Bangladesh the aggregate averages are about two hours for each sex, although men report 18 minutes more socializing and communication and women report 25 minutes more religious practice. US socializing is narrower. UK other personal care includes unspecified care. The Pakistan report's detailed activity means include only the people who recorded the activity. Its broader social and cultural total uses everyone. [Bangladesh, Annex 03](https://file-khulna.portal.gov.bd/uploads/3eaa290c-fbed-454c-8f7d-3512306d5e45/65a/39f/96a/65a39f96a5c92407452333.pdf) · [Pakistan, Tables 4.5, 4.21 and 4.22](https://unstats.un.org/unsd/demographic/sconcerns/tuse/Country/pakistan/pakistan2007.pdf)

For a historical comparison holding geography fixed, Nicholas Li compared adults aged 25–59 in the same six Indian states in 1998–99 and 2019. The male advantage in his broad measure of leisure, including sleep and personal care, fell from 51 to 26 minutes a day. [World Development](https://doi.org/10.1016/j.worlddev.2022.106107)
