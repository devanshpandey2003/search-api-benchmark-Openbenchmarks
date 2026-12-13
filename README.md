# Search-Bench: Search API Benchmarking for AI Agents

A comparative benchmark of **Firecrawl and Tavily** to evaluate which search API enables an AI agent to generate more accurate, grounded, and reliable answers.

## Overview

Search-Bench evaluates web search APIs in an agentic question-answering pipeline. Rather than comparing search results in isolation, it measures how effectively retrieved web content helps an LLM answer factual questions.

The benchmark compares two search providers:

- **Firecrawl**
- **Tavily**

Both providers receive identical questions. Their retrieved content is passed through the same downstream processing and answer-generation pipeline, allowing a more consistent comparison of answer quality, grounding, and latency.

## Architecture

The benchmark follows a shared retrieval and evaluation pipeline:

```text
             Benchmark Questions
                      |
             +--------+--------+
             |                 |
          Firecrawl          Tavily
             |                 |
        Top 5 Results     Top 5 Results
             |                 |
             +--------+--------+
                      |
             Content Extraction
                      |
             Character Budget
               Normalization
                      |
             Shared LLM Answering
                      |
              Generated Answers
                      |
              LLM-as-a-Judge
                      |
          +-----------+-----------+
          |                       |
       Correctness             Grounding
          |                       |
          +-----------+-----------+
                      |
               Raw JSONL Logs
                      |
               Report Generator
                      |
           REPORT.md + CSV Review
```

### Evaluation Pipeline

1. **Question Input:** Each benchmark question is sent unchanged to both search APIs.
2. **Retrieval:** Each provider retrieves up to five search results using its default/basic configuration.
3. **Content Normalization:** Retrieved content is restricted to the same character budget to reduce differences in downstream input size.
4. **Answer Generation:** A shared LLM generates answers using only the retrieved content.
5. **Automated Evaluation:** An LLM judge evaluates each answer for correctness and grounding against the reference answer and retrieved sources.
6. **Logging:** Raw responses, answers, evaluation scores, latency, and execution errors are stored in JSONL format.
7. **Reporting:** A Python reporting script calculates aggregate metrics, category-wise accuracy, confidence intervals, and failures.

## Metrics

| Metric | Description |
|---|---|
| Correctness | Percentage of answers matching the reference answer |
| Grounding | Whether generated answers are supported by retrieved sources |
| Median Latency | Median response time in seconds |
| 95% Confidence Interval | Wilson confidence interval for first-run accuracy |
| Unstable Questions | Questions with inconsistent correctness across repeated runs |
| Errors | Number of failed API executions |

The evaluation distinguishes between answer correctness, grounding, and execution errors. A grounded answer can still be incorrect, for example, when the system returns `NOT FOUND` despite relevant information being available.

## Benchmark Results

The following results were obtained from the benchmark execution.

| Metric | Firecrawl | Tavily |
|---|---:|---:|
| Correctness | 88% | 92% |
| 95% Confidence Interval | 71–96% | 75–98% |
| Grounding | 100% | 100% |
| Median Latency | 2.05s | 1.05s |
| Unstable Questions | 0 | 0 |
| Execution Errors | 4 | 5 |

### Category-wise Accuracy

| Category | Firecrawl | Tavily |
|---|---:|---:|
| Easy | 7/7 (100%) | 5/5 (100%) |
| False Premise | 0/1 (0%) | 0/2 (0%) |
| Specific | 5/7 (71.4%) | 8/8 (100%) |
| Tricky | 1/1 (100%) | 1/1 (100%) |
| Version | 10/10 (100%) | 9/9 (100%) |

### Key Findings

- **Accuracy:** Tavily achieved a higher observed correctness rate of 92%, compared with Firecrawl's 88%.
- **Latency:** Tavily recorded a median latency of 1.05 seconds, approximately twice as fast as Firecrawl at 2.05 seconds.
- **Grounding:** Both providers achieved 100% grounding in the evaluated records.
- **Specific Queries:** Tavily achieved 8/8 correct answers, while Firecrawl achieved 5/7.
- **False Premises:** Both providers struggled with questions containing false premises.
- **Consistency:** No unstable questions were observed across the recorded runs.

The Wilson confidence intervals overlap, so the observed accuracy difference should not be interpreted as statistically conclusive.

### Human Verification

A sample of five answers was manually reviewed using `results/human_check.csv`.

**LLM Judge Agreement: 5/5 (100%)**

The automated judge agreed with all five manually assigned labels. This is an initial validation of the evaluation process, not a statistically sufficient measure of judge reliability.

## Technology Stack

- **Python:** Benchmark orchestration, processing, and reporting.
- **Firecrawl API:** Web search and content retrieval.
- **Tavily API:** Web search and content retrieval.
- **LLM:** Shared answer generation and automated evaluation.
- **JSONL:** Storage of raw benchmark responses.
- **CSV:** Human verification of evaluation results.
- **Markdown:** Generated benchmark reports.

## Project Structure

```text
search-bench/
│
├── bench.py                  # Benchmark execution
├── report.py                 # Metrics and report generation
├── requirements.txt          # Python dependencies
├── .env.example              # API key configuration template
├── .gitignore
│
└── results/
    ├── raw.jsonl             # Raw benchmark responses
    ├── REPORT.md             # Generated benchmark report
    └── human_check.csv       # Manual answer verification
```

## Getting Started

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd search-bench
```

### 2. Install dependencies

Python 3.9 or later is required.

```bash
pip install -r requirements.txt
```

### 3. Run in mock mode

Mock mode allows testing the benchmark and reporting pipeline without API credentials.

```bash
python bench.py --mock
python report.py --dir results_mock
```

### 4. Configure API credentials

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Add the required API keys to your `.env` file.

Never commit API keys or secrets to the repository.

### 5. Run the benchmark

```bash
python bench.py
```

### 6. Generate the report

```bash
python report.py
```

This generates:

- `results/REPORT.md`
- `results/human_check.csv`

### 7. Perform human verification

Open `results/human_check.csv` and fill the `human_correct(y/n)` column:

- `y`: The answer is correct.
- `n`: The answer is incorrect.

Save the CSV and rerun:

```bash
python report.py
```

The report will include the LLM judge's agreement with the manually assigned labels.

**Important:** Delete or archive the existing results directory when changing benchmark questions, models, or evaluation settings to avoid mixing incompatible experiments.

## Limitations

1. **Dataset Size:** The current starter dataset is relatively small. At least 30+ independently verified questions are recommended for stronger conclusions.
2. **Provider Configuration:** Default/basic configurations may differ in retrieval behavior and returned content.
3. **LLM Knowledge Leakage:** The answering model may already know some factual answers. Restricting it to retrieved sources helps reduce, but does not eliminate, this issue.
4. **Evaluation Bias:** LLM-based judging can introduce evaluation bias. Human verification is included as an additional validation step.
5. **Latency Variability:** Response times depend on network conditions, geographic location, and provider availability.
6. **Cost:** API pricing and cost per successful answer are not currently measured.
7. **Statistical Confidence:** The current sample size is insufficient to establish a definitive performance advantage.

## Future Improvements

- Expand the benchmark to 30–100+ verified questions.
- Include more search providers and retrieval configurations.
- Evaluate different top-k retrieval settings.
- Introduce semantic similarity and citation-level verification.
- Measure cost per query and cost per correct answer.
- Evaluate performance across different LLMs.
- Add repeated independent runs and stronger statistical comparisons.
- Expand human verification beyond the initial sample.

## Conclusion

In the current experiment, Tavily demonstrated slightly higher observed accuracy and substantially lower median latency than Firecrawl. Both providers achieved 100% grounding under the benchmark's evaluation criteria.

These results suggest that Tavily is a promising choice for this particular question-answering workload. However, the limited dataset, overlapping confidence intervals, and unmeasured API costs mean that further testing is necessary before drawing a definitive conclusion.

---

**Author:** Devansh Pandey

**Project:** Search-Bench — Search API Evaluation for Agentic RAG

**Focus:** Information Retrieval · RAG · LLM Evaluation · Benchmarking · Python