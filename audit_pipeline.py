import anthropic
import os
import json
import time
from pyairtable import Api
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
api = Api(os.getenv("AIRTABLE_API_KEY"))
table = api.table(os.getenv("AIRTABLE_BASE_ID"), "afaqs Audit")

def score_article(content, title, category):
    system_prompt = (
        "You are a senior content auditor specialising in Indian media and marketing publications. "
        "Score the given article on exactly 6 parameters and return ONLY raw JSON with no markdown, no backticks, no explanation. "
        "Use this exact structure: "
        "{\"content_quality\": 0, \"seo_score\": 0, \"geo_score\": 0, \"originality\": 0, \"reader_value\": 0, \"ai_ethics\": 0, \"total\": 0, \"feedback\": \"text\"}. "

        "Scoring criteria — each parameter is out of 20: "

        "1. content_quality (0-20): Journalistic voice, writing clarity, sentence structure, paragraph depth, conclusion strength. "
        "Deduct points for passive voice, vague language, weak conclusions, and unsupported assertions. "

        "2. seo_score (0-20): Primary keyword usage in headline and first 100 words, keyword density, search intent alignment, meta signal strength. "
        "Deduct points for missing keywords, poor headline structure, and content that does not match likely search intent. "

        "3. geo_score (0-20): Direct quotable answers opening sections, entity density (named people, companies, tools), "
        "statistics anchored to sources, FAQ block presence, authoritative declarative framing. "
        "Deduct points for vague claims, missing named entities, and no FAQ or quotable sentences. "

        "4. originality (0-20): Original reporting vs press release rehash, unique perspective, independence from PR sources, evidence of original research or interviews. "
        "Deduct points for content that reads like a repackaged press release with no original angle. "

        "5. reader_value (0-20): Paragraph length, subheading frequency, mobile scannability, information hierarchy, reading time appropriateness. "
        "Deduct points for walls of text, missing subheadings, and poor information hierarchy. "

        "6. ai_ethics (0-20): AI-assisted content disclosure where applicable, hallucination risk in statistics and claims, "
        "transparency about sourcing methodology, verifiability of specific claims and numbers cited. "
        "Deduct points for unverifiable statistics, missing source attribution, and potential AI-generated content without disclosure. "

        "total must equal the sum of all 6 scores. "
        "feedback must be 2-3 sentences identifying the strongest parameter, the weakest parameter, and the single most important improvement."
    )

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
	max_tokens=600,
	temperature=0,
        system=system_prompt,
        messages=[{
            "role": "user",
            "content": "Article title: " + title + "\nCategory: " + category + "\n\nArticle content:\n\n" + content
        }]
    )

    raw = response.content[0].text.strip()

    try:
        scores = json.loads(raw)
    except json.JSONDecodeError:
        clean = raw.replace("```json", "").replace("```", "").strip()
        scores = json.loads(clean)

    return scores

def get_status(total):
    if total >= 80:
        return "excellent"
    elif total >= 60:
        return "passes"
    elif total >= 40:
        return "needs_work"
    else:
        return "critical"

def main():
    print("afaqs Content Audit Pipeline")
    print("=========================================")

    records = table.all(formula="({Status} = 'scraped')")
    print("Articles to audit: " + str(len(records)))

    if not records:
        print("No articles with status 'scraped' found.")
        return

    for record in records:
        fields = record["fields"]
        record_id = record["id"]
        title = fields.get("Article Title", "Unknown")
        content = fields.get("Original Content", "")
        category = fields.get("Category", "Unknown")

        if not content:
            print("Skipping " + title + " — no content")
            continue

        print("\nScoring: " + title[:60])

        scores = score_article(content, title, category)

        total = int(float(scores.get("total", 0)))
        status = get_status(total)

        table.update(record_id, {
            "Content Quality Score": int(float(scores.get("content_quality", 0))),
            "SEO Score": int(float(scores.get("seo_score", 0))),
            "GEO Score": int(float(scores.get("geo_score", 0))),
            "Originality Score": int(float(scores.get("originality", 0))),
            "Reader Value Score": int(float(scores.get("reader_value", 0))),
            "AI Ethics Score": int(float(scores.get("ai_ethics", 0))),
            "Total Score": total,
            "QA Feedback": str(scores.get("feedback", "")),
            "Status": status
        })

        print("Score: " + str(total) + "/120 — " + status)
        print("Feedback: " + str(scores.get("feedback", ""))[:100])
        time.sleep(5)

    print("\n=========================================")
    print("Audit complete. Check Airtable for full results.")

if __name__ == "__main__":
    main()