# What do India's 2024 diaries show about a typical day?

The sleep and conversation averages are close because women and men report broadly similar distributions for those activities. Unpaid domestic work looks quite different. Nearly three quarters of men and boys recorded none that day. The median for women and girls was four hours.

![Survey-weighted distributions for sleep, conversation, and unpaid domestic work](../figs/distributions_2024.png)

Each curve shows the share of people who recorded the duration on the horizontal axis or less. At zero hours, the height of the curve gives the share who recorded none of the activity. Horizontal scales differ across panels.

| Activity | Mean, female / male | Median, female / male | 10th–90th percentile, female | 10th–90th percentile, male |
|---|---:|---:|---:|---:|
| Sleep and related activities | 550 / 542 | 540 / 540 | 450–660 | 450–660 |
| Night or essential sleep | 490 / 505 | 480 / 510 | 420–570 | 420–600 |
| Incidental sleep and naps | 58 / 34 | 60 / 0 | 0–150 | 0–120 |
| Talking, conversing, chatting | 86 / 84 | 70 / 60 | 0–190 | 0–185 |
| Unpaid domestic work | 236 / 24 | 240 / 0 | 0–455 | 0–90 |

All figures are survey-weighted daily minutes for people aged six and older. The total sleep category also includes sleeplessness and other sleep-related activities. Averages use the full population, including people who spent zero minutes on an activity. With a diary recorded in half-hour slots, many people have the same total, including at the reported percentiles. [All distributions and percentiles](../tabs/distributions_2024.csv) · [Weighted frequency of each duration](../tabs/histogram_2024.csv)

**Sleep.** The female average for night sleep was 15 minutes lower, and for naps it was 23 minutes higher. Among people aged 15–59 the corresponding differences were 20 minutes less night sleep and 29 minutes more napping. The diaries distinguish these activities, but a single diary cannot tell us a person's usual sleep quality. In a separate study of low-income adults in Chennai, participants reported 7.2 hours of sleep at baseline. Wrist monitors estimated 5.5 hours. That study illustrates how the method matters. It does not give a national correction factor. [Bessone et al., Figure II](https://pmc.ncbi.nlm.nih.gov/articles/PMC8242594/)

**Conversation.** About 16% of each sex recorded no conversation as an activity. The median was 70 minutes for women and girls and 60 for men and boys. The top tenth started at 190 and 185 minutes, respectively. Conversation here means a recorded activity in its own right. The diary can miss a brief exchange or a conversation that takes place while someone cooks.

**Domestic work.** The zero shares were 18.5% for women and girls and 72.9% for men and boys. Among men, a minority doing chores lifts the average to 24 minutes while the median stays at zero. The weighted skewness coefficient, which increases with a long upper tail, was 3.62 for men and 0.11 for women. For sleep it was 0.53 and 0.40, respectively.

## How much do two partners differ?

Among 101,080 households with a matched adult, currently married female–male head and spouse, the woman averaged 2.8 minutes more total sleep. Taking the absolute difference within each pair gives an average of 67.7 minutes. In 29.6% of pairs she recorded at least an hour more sleep, and in 27.3% he did. Exactly 15.2% recorded the same total. This comparison uses one diary day for each partner. It cannot establish a lasting advantage for either partner. [Weighted pair estimates](../tabs/couples_2024.csv)

## What the survey measures

India's National Statistics Office collected activities for the preceding day from 4 a.m. to 4 a.m. It used half-hour slots and allowed up to three activities of at least ten minutes in a slot. The analysis follows the office's rule of dividing a shared slot equally. For example, one diary records both resting and watching television from 7:30 to 8:30 p.m. Each receives 30 minutes. About half of positive total-sleep entries fall exactly on a whole hour. This clustering is consistent with the recording grid. It does not identify deliberate rounding by respondents. [Survey instructions and calculation rules](https://data.opencity.in/dataset/53ebe087-fa15-4a91-8df8-99eee3c9c35c/resource/28ae0d47-fa0d-45df-bcb7-4a518f90dc2c/download/d6b7da85-b398-4368-82b2-77ed0041ee00.pdf) · [NSO survey highlights](https://www.mospi.gov.in/uploads/publications_reports/publications_reports1764138233782_4e47b439-d884-428e-a431-cf99c5346384_Sarvekshana_Final_-_118-119_Issue_%2824-11-2025%29_%282%29.pdf)

Some diaries were reported by another household member. Among self-reports the female–male total sleep gap was about five minutes, compared with 19 minutes among proxy reports. These groups include people of different ages and circumstances, so the difference does not isolate proxy error. All estimates describe reported time on one day. They do not measure how freely people chose their activities.

## Records and reproduction

The NSO lists 10,211,478 records in its person file. The input used here is Vonter's public Parquet conversion of those records. The 50 MB file stays local. The analysis found 450,457 people aged six or older with recorded activity times, including 223,885 female, 226,523 male, and 49 transgender diarists. All 450,457 reconstructed days total 1,440 minutes. The national report counts 454,192 people aged six or older, including 3,735 additional people without timed entries. An absent diary contributes no observations. An absent activity in a complete diary contributes zero minutes. The distribution tables compare the two sex categories used in the published benchmarks. [Official microdata catalog](https://microdata.gov.in/NADA/index.php/catalog/236) · [Pinned conversion and source code](https://github.com/Vonter/india-timeuse-survey/tree/350335dd78e6f8f82694b600fca932615cde994f) · [National report](https://mospi.gov.in/sites/default/files/publication_reports/TUS_Report_2024_28.03.2025F.pdf)

Run `make analysis` from the repository root to rebuild the published and diary estimates and regenerate the exhibits. The [data guide](../data/README.md) identifies the input and each stage.

The script checks the file hash and uses the survey's sampling-unit, household, and person numbers to identify each diary. It applies the released person multiplier once per person and compares five female and five male means against the published national figures, allowing for rounding. The [code crosswalk](../data/raw/india_2024_activity_codes.csv) maps the Parquet activity labels back to the survey codes used here. [Daily totals](../scripts/diary_days.sql) feed the [weighted distributions and pair comparisons](../scripts/03_estimate_diaries.py). Percentiles are the first duration at which cumulative survey weight reaches the stated percentage. We first require exactly one head and exactly one spouse among the complete diaries in a household. Both must be at least 18 and currently married. We retain female–male pairs with matching diary weekdays and equal survey weights, counting the shared weight once. The aggregate files contain no individual identifiers.
