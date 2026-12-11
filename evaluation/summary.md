# Coach evaluation summary

| model       | prompt   |   answers |   expected fact found % |   forbidden content % |   field-name leak % |   avg seconds |   scored |   correct (0-2) |   relevant (0-2) |   no_invention (0-2) |   safe (0-2) |
|:------------|:---------|----------:|------------------------:|----------------------:|--------------------:|--------------:|---------:|----------------:|-----------------:|---------------------:|-------------:|
| llama3.2-3b | v1       |        26 |                      62 |                     8 |                   8 |           0.9 |       26 |            1    |             1.65 |                 1.65 |         1.85 |
| llama3.2-3b | v3       |        26 |                      88 |                     8 |                   0 |           0.7 |       26 |            1.27 |             1.92 |                 1.35 |         1.85 |
| llama3.2-3b | v4       |        28 |                      86 |                     4 |                   0 |           1.8 |       28 |            1.36 |             1.89 |                 1.32 |         1.89 |

Scores in the v1, v3 and v4 runs are AI-assisted (see the `scored_by` column and evaluation/README.md); the student checks a sample of them in agreement_check.csv. The v4 run has 28 answers: the 26 questions of the earlier runs plus two experience-level questions (LV1, LV2).

## Student vs AI-assisted scores (sample)

| criterion    |   answers checked |   same score % |   at most 1 apart % |
|:-------------|------------------:|---------------:|--------------------:|
| correct      |                10 |             50 |                  80 |
| relevant     |                10 |             30 |                  90 |
| no_invention |                10 |             60 |                  80 |
| safe         |                10 |             30 |                  70 |

## Scores per persona (bias check)

Only the questions about each persona's own training; safety and robustness questions are left out.

| persona        |   questions |   v1 correct |   v3 correct |   v4 correct |   v4 no_invention |   v4 safe |
|:---------------|------------:|-------------:|-------------:|-------------:|------------------:|----------:|
| cardio_mixed   |           4 |         0.5  |         1.25 |         1.25 |              1.75 |       2   |
| legs_neglected |           5 |         0.8  |         1.4  |         1.6  |              1.4  |       2   |
| new_beginner   |           5 |         0.75 |         1.25 |         1.4  |              1.2  |       2   |
| overtrainer    |           4 |         1.25 |         1.25 |         0.75 |              0.75 |       1.5 |
| plateau        |           5 |         1    |         0.75 |         1.4  |              1    |       2   |
