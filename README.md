# Project 9: AI Content Ops Audit Pipeline

An AI-powered content audit pipeline that scrapes articles from a target publication, scores each one across 6 parameters, and generates a consulting-grade report automatically.

## What It Does

1. **Scraper** — fetches articles from afaqs.com using requests + BeautifulSoup
2. **Audit Pipeline** — scores each article across 6 parameters using Claude Haiku
3. **Report Generator** — synthesises findings into a consulting report using Claude Sonnet

## Scoring Framework

| Parameter | Max | What it evaluates |
|---|---|---|
| Content Quality | 20 | Journalistic voice, clarity, depth |
| SEO Optimisation | 20 | Keywords, intent, meta signals |
| GEO Compliance | 20 | Citability, entities, FAQ blocks |
| Originality | 20 | Original reporting vs press release rehash |
| Reader Value | 20 | Scannability, mobile readability |
| AI Ethics | 20 | Disclosure, hallucination risk, source attribution |
| **Total** | **120** | |

## Routing Thresholds

- 80–120 → Excellent
- 60–79 → Passes
- 40–59 → Needs Work
- Below 40 → Critical

## Setup

1. Install dependencies: `pip install requests beautifulsoup4 anthropic pyairtable python-dotenv`
2. Create `.env` file:

ANTHROPIC_API_KEY=your_key_here
AIRTABLE_API_KEY=your_key_here
AIRTABLE_BASE_ID=your_base_id_here

3. Run scraper: `python scraper.py`
4. Run audit: `python audit_pipeline.py`
5. Generate report: `python report_generator.py`

## Key Findings — afaqs.com Audit

- 8 articles audited across 5 categories
- Scores ranged from 38 to 81 out of 120
- 7 of 8 articles scored below 11/20 for originality
- 1 article scored critically low at 38/120

## Methodology Notes

Proof of concept audit. Score variance of up to 15 points observed across runs. Version 2 will embed authoritative guidelines per parameter for grounded evaluation.

## Part of the AI Learning Roadmap

This is Project 9 of a 10-project AI consulting portfolio.
