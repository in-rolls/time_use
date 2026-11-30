# How women and men spend their days in India

In 1998–99, women and girls in six Indian states averaged 60 minutes a day in conversation. Men and boys averaged 65. Both groups watched about 46 minutes of television. In the same diaries, women and girls averaged 128 minutes a day cooking, compared with about 4½ minutes for men and boys. [Indian time-use survey, Tables 5.12 and 5.13](https://mospi.gov.in/sites/default/files/publication_reports/Report%20of%20the%20Time%20Use%20Survey-Final.pdf)

A generation later, the national surveys recorded much the same pattern for sleep and meals. In both 2019 and 2024, the female average was eight minutes higher for sleep and seven minutes lower for eating. In 2024, women and girls averaged three hours and 32 minutes more unpaid domestic work per day than men and boys. [Indian survey tables](results.md#india-2024) · [Data For India's illustrated account](https://www.dataforindia.com/time-use/)

The individual diaries show what those averages hide. In 2024 the median reported sleep time was nine hours for both sexes. The median for unpaid domestic work was four hours for women and girls and zero for men and boys. [See the distributions and comparisons within couples](india_2024.md).

## How does India compare?

The gap in sleep was about ten minutes or less in every survey below. It ran in both directions. In Bangladesh, women averaged about ten minutes less sleep than men. In the UK and US, they averaged eight and nine minutes more.

**Daily minutes, female average minus male average.** A positive number means women or girls reported more time. A dash marks an activity for which the selected tables give no matching estimate.

<!-- BEGIN survey comparison -->

| Survey | Ages | Average over | Sleep | Hygiene or grooming | Eating | Socializing | Socializing incl. community and religion |
|---|---|---|---:|---:|---:|---:|---:|
| India 1998–99 | 6+ | Everyone | -7.2 | -6.1 | -4.0 | -5.1 | — |
| India 2019 | 6+ | Everyone | +8.0 | -6.0 | -7.0 | — | -7.0 |
| India 2024 | 6+ | Everyone | +8.0 | -4.0 | -7.0 | — | +2.0 |
| Bangladesh 2021 | 15+ | Everyone | -10.3 | -5.5 | -3.7 | -18.4 | -6.0 |
| Pakistan 2007 | 10+ | Participants | +9.0 | +1.0 | -1.0 | +8.0 | — |
| United States 2024 | 15+ | Everyone | +9.0 | +15.6 | -3.0 | +3.0 | — |
| United Kingdom 2014–15 | 20–74 | Everyone | +8.0 | +13.0 | -2.0 | +11.0 | — |

<!-- END survey comparison -->

The first Indian survey covered six states. The later two were nationwide. Pakistan's figures average over people who did each activity that day. The other rows include everyone in the stated age range. The UK's hygiene figure includes unspecified personal care. [Female and male averages, original activity labels, and sources](results.md)

The two socializing columns answer different questions. In Bangladesh, women spent 18 minutes less than men socializing and communicating, and 25 minutes more in religious practice. Adding community and religious activities brought the totals to about two hours for each sex. India's 1998–99 figure covers conversation, while its national surveys report the broader category here. [Bangladesh survey, Annex Table 03](https://file-khulna.portal.gov.bd/uploads/3eaa290c-fbed-454c-8f7d-3512306d5e45/65a/39f/96a/65a39f96a5c92407452333.pdf)

## Has the leisure gap narrowed?

Nicholas Li compared adults aged 25–59 in the **same six states** in 1998–99 and 2019. Men's lead in leisure, defined broadly enough to include sleep and personal care, fell from 51 to 26 minutes a day. Women gained about 70 minutes, of which roughly 40 went to watching television. Rural women also spent less time in paid work. [Li's study](https://doi.org/10.1016/j.worlddev.2022.106107) · [Author's account](https://ceda.ashoka.edu.in/shifts-in-womens-and-mens-work-in-india-over-two-decades-evidence-from-time-use-surveys-1998-2019/)

## Data and reproduction

[Download the daily estimates](estimates.csv) or check them against the [values as published](data/published.tsv) and [original surveys](data/sources.tsv). To rebuild the tables offline, run `make build` and `make check` with Python 3.9 or later. The calculation converts the published averages to minutes per day and subtracts before rounding. UK socializing adds visits and gatherings to other social life. The country's 2014–15 diaries appear in Eurostat's 2010 survey wave. [UK survey documentation](https://datacatalogue.ukdataservice.ac.uk/studies/study/8128)
