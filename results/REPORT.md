# Results

Intervals are over questions (first run only), since repeat runs are not independent.

| Tool | Correct (all runs) | 95% CI | Grounded | Median latency (s) | Unstable questions | Errors |
|---|---|---|---|---|---|---|
| firecrawl | 88% | 71% to 96% | 100% | 2.05 | 0 | 4 |
| tavily | 92% | 75% to 98% | 100% | 1.05 | 0 | 5 |

## By category

| Category | Tool | Correct |
|---|---|---|
| easy | firecrawl | 7/7 |
| easy | tavily | 5/5 |
| false_premise | firecrawl | 0/1 |
| false_premise | tavily | 0/2 |
| specific | firecrawl | 5/7 |
| specific | tavily | 8/8 |
| tricky | firecrawl | 1/1 |
| tricky | tavily | 1/1 |
| version | firecrawl | 10/10 |
| version | tavily | 9/9 |

## Failures

- **firecrawl / q07 (run 0)**: The answer is 'NOT FOUND', which is defined as correct=false and grounded=true, even though the sources contain the answer RFC 9114.
- **tavily / q25 (run 0)**: "NOT FOUND" is automatically marked as correct=false and grounded=true per the evaluation rules.
- **firecrawl / q25 (run 0)**: The answer is 'NOT FOUND', which is marked incorrect even though the sources contain the answer or the question has no valid answer.
- **firecrawl / q22 (run 0)**: The answer is 'NOT FOUND', which is marked incorrect even though the sources contain the answer or the question has no valid answer.
- **tavily / q24 (run 0)**: The answer is 'NOT FOUND', which is marked incorrect even though the sources contain the answer or the question has no valid answer.

## Judge check

Judge agreed with my hand labels on 5/5.
