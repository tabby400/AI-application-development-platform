import json
from typing import Dict, Any
from datetime import datetime, timezone

from app.engine.llm.factory import get_llm_provider

from app.engine.events.event_utils import safe_emit
from app.engine.events.event_schema import BuildEvent


class SecurityAgent:

    def __init__(self):
        self.llm = get_llm_provider()

    def generate(self, build_package: Dict[str, Any]) -> Dict[str, Any]:

        build_id = build_package.get("build_id", "unknown")
        assembled = build_package.get("assembled", {})

        # EVENT: START
        safe_emit(BuildEvent(
            event_type="agent_started",
            build_id=build_id,
            agent="security",
            status="active",
            progress=5,
            message="Security scan started",
            timestamp=datetime.now(timezone.utc)
        ))

        # NORMALIZE INPUT
        normalized = {
            "build_id": build_id,
            "assembled": assembled
        }

        # LLM PROMPT
        prompt = self._build_prompt(normalized)

        response = self.llm.generate(prompt)
        text = response.get("text", "")

        print("\n========== SECURITY RAW RESPONSE ==========")
        print(text)
        print("===========================================\n")

        # EVENT: LLM RESPONSE
        safe_emit(BuildEvent(
            event_type="agent_progress",
            build_id=build_id,
            agent="security",
            status="active",
            progress=50,
            message="Security LLM response received",
            timestamp=datetime.now(timezone.utc)
        ))

        parsed = self._parse(text)
        validated = self._validate(parsed)

        # EVENT: COMPLETE
        safe_emit(BuildEvent(
            event_type="agent_complete",
            build_id=build_id,
            agent="security",
            status="complete",
            progress=100,
            message=f"Security scan completed (score: {validated['security_score']})",
            timestamp=datetime.now(timezone.utc)
        ))

        return {
            "agent": "security",
            "artifact": validated
        }

    def _build_prompt(self, data: Dict[str, Any]) -> str:
        return f"""
You are a Senior Security Engineer.

Analyze this FULL APPLICATION BUNDLE:

{json.dumps(data, indent=2)}

IMPORTANT RULES:
- Return ONLY JSON
- No markdown
- No explanation
- security_score MUST be an integer from 0-100
- Include checks_passed and checks_failed

Return exactly this format:

{{
  "security_score": 85,
  "checks_passed": 10,
  "checks_failed": 2,
  "issues": [],
  "recommendations": [],
  "status": "pass"
}}
"""

    def _parse(self, text: str) -> Dict[str, Any]:

        text = text.strip()

        # Remove markdown blocks
        if "```" in text:
            for part in text.split("```"):
                if "{" in part:
                    text = part.strip()
                    break

        # Extract JSON object if Claude adds extra text
        start = text.find("{")
        end = text.rfind("}")

        if start != -1 and end != -1:
            text = text[start:end + 1]

        try:
            data = json.loads(text)

            # Handle nested response
            if "security_report" in data:
                data = data["security_report"]

            return data

        except Exception as e:
            print("[SECURITY PARSE ERROR]", e)
            print("[SECURITY FAILED TEXT]", text)

            return {
                "security_score": 50,
                "checks_passed": 0,
                "checks_failed": 0,
                "issues": ["Invalid LLM output"],
                "recommendations": [],
                "status": "warning"
            }

    def _validate(self, data: Dict[str, Any]) -> Dict[str, Any]:

        data.setdefault("security_score", 0)
        data.setdefault("checks_passed", 0)
        data.setdefault("checks_failed", 0)
        data.setdefault("issues", [])
        data.setdefault("recommendations", [])
        data.setdefault("status", "fail")

        data["security_score"] = max(
            0,
            min(100, int(data["security_score"]))
        )

        data["checks_passed"] = int(data["checks_passed"])
        data["checks_failed"] = int(data["checks_failed"])

        return data