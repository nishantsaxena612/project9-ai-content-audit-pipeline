import anthropic
import os
import time
from pyairtable import Api
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
api = Api(os.getenv("AIRTABLE_API_KEY"))
table = api.table(os.getenv("AIRTABLE_BASE_ID"), "afaqs Audit")

def fetch_scored_records():
    all_records = table.all()
    scored = []
    for record in all_records:
        fields = record["fields"]
        if fields.get("Total Score") and fields.get("Status") != "scraped":
            scored.append({
                "title": fields.get("Article Title", "Unknown"),
                "category": fields.get("Category", "Unknown"),
                "url": fields.get("Source URL", ""),
                "content_quality": fields.get("Content Quality Score", 0),
                "seo_score": fields.get("SEO Score", 0),
                "geo_score": fields.get("GEO Score", 0),
                "originality": fields.get("Originality Score", 0),
                "reader_value": fields.get("Reader Value Score", 0),
                "ai_ethics": fields.get("AI Ethics Score", 0),
                "total": fields.get("Total Score", 0),
                "status": fields.get("Status", ""),
                "feedback": fields.get("QA Feedback", "")
            })
    return scored

def build_scores_summary(records):
    summary = ""
    for r in records:
        summary += "Title: " + r["title"] + "\n"
        summary += "Category: " + r["category"] + "\n"
        summary += "Scores: Content Quality=" + str(r["content_quality"]) + "/20, SEO=" + str(r["seo_score"]) + "/20, GEO=" + str(r["geo_score"]) + "/20, Originality=" + str(r["originality"]) + "/20, Reader Value=" + str(r["reader_value"]) + "/20, AI Ethics=" + str(r["ai_ethics"]) + "/20\n"
        summary += "Total: " + str(r["total"]) + "/120 — " + r["status"] + "\n"
        summary += "Feedback: " + r["feedback"] + "\n"
        summary += "---\n"
    return summary

def generate_report(scores_summary, record_count):
    system_prompt = (
        "You are a senior AI content operations consultant producing a professional audit report for a media publication. "
        "Your writing is direct, evidence-based, and journalistic in tone. "
        "You do not use corporate buzzwords or vague generalisations. "
        "Every finding must be supported by specific evidence from the scores provided. "
        "Every recommendation must be concrete and actionable. "
        "All scores are out of 120 maximum — always state this clearly when referencing scores. "
        "Format the report in clean markdown."
    )

    user_prompt = (
        "Today's date is April 14, 2026. "
        "You have just completed an AI-powered content audit of " + str(record_count) + " articles from afaqs.com, "
        "India's leading advertising and marketing industry publication. "
        "The audit scored each article across 6 parameters — Content Quality, SEO, GEO Compliance, "
        "Originality, Reader Value, and AI Ethics — each out of 20, for a maximum total of 120. "
        "Always reference scores as X/120 not as percentages.\n\n"
        "Here are the full scores and feedback for all articles:\n\n" +
        scores_summary +
        "\nWrite a professional audit report with these exact sections:\n\n"
        "1. EXECUTIVE SUMMARY — 4-5 sentences. Overall performance, standout finding, most critical issue. "
        "Always state scores are out of 120 maximum.\n\n"
        "2. SCORE SUMMARY — A clean markdown table with all articles, their 6 parameter scores, total out of 120, and status. "
        "Use 'Passes' not 'Pass' for the status column.\n\n"
        "3. KEY FINDINGS — Exactly 4 findings. Each finding must have a title, 2-3 sentences of evidence-based analysis, "
        "and a specific score or pattern to support it.\n\n"
        "4. CRITICAL ISSUES — Detail the lowest scoring article specifically. "
        "What is wrong, why it matters, what it signals about content strategy.\n\n"
        "5. TOP 3 RECOMMENDATIONS — Each recommendation must be specific, actionable, and tied directly to a finding. "
        "No generic advice.\n\n"
        "6. METHODOLOGY NOTES — Be honest. State that this is a proof of concept audit conducted on April 14, 2026. "
        "Note the temperature variance finding — same article scored differently across runs with variance of up to 15 points observed. "
        "State that Version 2 should embed authoritative guidelines: Google Search Central for SEO, "
        "Reuters handbook for content quality, IFCN standards for AI ethics — as grounded evaluation rubrics. "
        "State that multi-pass scoring with consensus averaging is required for client-grade reliability.\n\n"
        "Tone: Direct, honest, consulting-grade. No hype. No vague language."
    )

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        temperature=0,
        system=system_prompt,
        messages=[{
            "role": "user",
            "content": user_prompt
        }]
    )

    return response.content[0].text

def main():
    print("afaqs Audit Report Generator")
    print("=========================================")

    records = fetch_scored_records()
    print("Scored records found: " + str(len(records)))

    if not records:
        print("No scored records found. Run audit_pipeline.py first.")
        return

    print("Generating report with Claude Sonnet...")
    scores_summary = build_scores_summary(records)
    report = generate_report(scores_summary, len(records))

    report_filename = "afaqs_audit_report.md"
    with open(report_filename, "w", encoding="utf-8") as f:
        f.write("# afaqs.com Content Audit Report\n\n")
        f.write("**Conducted by:** Nishant Saxena, AI Content Operations Consultant\n\n")
        f.write("**Audit tool:** Project 9 — AI Content Ops Audit Pipeline\n\n")
        f.write("**Date:** April 14, 2026\n\n")
        f.write("**Articles audited:** " + str(len(records)) + "\n\n")
        f.write("**Scoring model:** Claude Haiku (temperature=0)\n\n")
        f.write("**Report model:** Claude Sonnet\n\n")
        f.write("---\n\n")
        f.write("**Note on duplicate article:** Casio India Baisakhi campaign appears twice in this audit — intentionally included under two category slots to test scoring consistency. A 4-point variance (66 vs 70) was observed across the two instances, consistent with the methodology limitations documented in the final section.\n\n")
        f.write("---\n\n")
        f.write(report)

    print("Report saved: " + report_filename)
    print("=========================================")
    print("Open afaqs_audit_report.md to review.")

if __name__ == "__main__":
    main()