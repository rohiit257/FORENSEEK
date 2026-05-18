import json
import os
from typing import Any

from groq import Groq

from models.schema import GroqNarrative

GROQ_MODEL = "llama-3.3-70b-versatile"


def _fallback_narrative(analysis: dict[str, Any]) -> GroqNarrative:
    risk = analysis.get("overall_risk_score", 0)
    level = "low" if risk < 35 else "medium" if risk < 65 else "high"
    return GroqNarrative(
        executive_summary=(
            f"Forensic analysis completed with overall risk score {risk:.1f}/100 ({level}). "
            "Review technical findings for metadata anomalies, integrity checks, and media-specific signals."
        ),
        technical_findings=json.dumps(
            {
                "metadata_anomalies": len(
                    analysis.get("metadata", {}).get("anomalies", [])
                ),
                "deepfake": analysis.get("deepfake"),
                "steganography": analysis.get("steganography"),
                "integrity": analysis.get("integrity"),
            },
            indent=2,
            default=str,
        )[:4000],
        risk_assessment=f"Automated risk level: {level} ({risk:.1f}/100).",
        recommendations=[
            "Preserve original file with chain of custody.",
            "Cross-reference timestamps with known event timeline.",
            "Request source device logs if deepfake or metadata flags are elevated.",
        ],
    )


async def generate_narrative(analysis: dict[str, Any]) -> GroqNarrative:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return _fallback_narrative(analysis)

    client = Groq(api_key=api_key)
    prompt = f"""You are a digital forensics expert. Analyze this forensic JSON and produce a structured report.

Data:
{json.dumps(analysis, indent=2, default=str)[:12000]}

Respond ONLY with valid JSON matching this schema:
{{
  "executive_summary": "2-3 sentences for non-technical stakeholders",
  "technical_findings": "detailed bullet-style technical analysis",
  "risk_assessment": "risk level with justification",
  "recommendations": ["action1", "action2", "action3"]
}}
"""

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You output only valid JSON for forensic reports.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=2048,
        )
        text = response.choices[0].message.content or ""
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            parsed = json.loads(text[start:end])
            return GroqNarrative(**parsed)
    except Exception:
        pass

    return _fallback_narrative(analysis)
