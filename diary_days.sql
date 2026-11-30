-- One time-use diary covers 4 a.m. to 4 a.m. Each interval may have up to
-- three activity records. Split the interval equally across its records.
CREATE TEMP TABLE days AS
WITH episodes AS (
    SELECT (fsu_serial_no, sample_household_no, person_serial_no) AS person,
           age, gender, relation_to_head, marital_status, day_of_week, mult AS weight,
           person_serial_no = informant_serial_no AS self_report,
           time_from, time_to, code,
           date_diff('minute', time_from::TIME, time_to::TIME) AS elapsed
    FROM diaries
    LEFT JOIN labels ON activity_code = label
    WHERE time_from IS NOT NULL AND age >= 6
), allocated AS (
    SELECT *, (CASE WHEN elapsed <= 0 THEN elapsed + 1440 ELSE elapsed END)
           / count(*) OVER (PARTITION BY person, time_from, time_to) AS minutes
    FROM episodes
)
SELECT person, age, gender, relation_to_head, marital_status, day_of_week,
       weight, self_report,
       sum(minutes) AS all_minutes,
       sum(CASE WHEN code LIKE '91%' THEN minutes ELSE 0 END) AS sleep,
       sum(CASE WHEN code = '911' THEN minutes ELSE 0 END) AS night_sleep,
       sum(CASE WHEN code = '912' THEN minutes ELSE 0 END) AS naps,
       sum(CASE WHEN code LIKE '3%' THEN minutes ELSE 0 END) AS domestic,
       sum(CASE WHEN code = '711' THEN minutes ELSE 0 END) AS conversation,
       sum(CASE WHEN code LIKE '7%' THEN minutes ELSE 0 END) AS social_community,
       sum(CASE WHEN code LIKE '93%' THEN minutes ELSE 0 END) AS hygiene,
       sum(CASE WHEN code LIKE '92%' THEN minutes ELSE 0 END) AS eating
FROM allocated
GROUP BY person, age, gender, relation_to_head, marital_status, day_of_week,
         weight, self_report;
