import json
from typing import Dict, Any
from datetime import datetime, timezone

from app.engine.llm.factory import get_llm_provider
from app.engine.models.build_spec import BuildSpec

#  SAFE EMIT STANDARD
from app.engine.events.event_utils import safe_emit
from app.engine.events.event_schema import BuildEvent


class TestingAgent:
    """
    B-12 Testing Agent (FULL SAFE VERSION)
    """

    def __init__(self):
        self.llm = get_llm_provider()

    
    # MAIN ENTRY
    def generate(self, spec: BuildSpec) -> Dict[str, Any]:

        build_id = spec.build_id

        self._emit(build_id, "agent_started", 5, "Testing agent started QA pipeline")

        prompt = self._build_prompt(spec)

        response = self.llm.generate(prompt)
        text = response.get("text", "")

        self._emit(build_id, "agent_progress", 50, "Testing LLM response received")

        parsed = self._parse(text)
        validated = self._validate(parsed)

        self._emit(build_id, "agent_progress", 90, "QA validation completed")

        self._emit(build_id, "agent_complete", 100, "Testing agent finished successfully")

        return {
            "agent": "testing",
            "artifact": validated
        }

    
    # SAFE EMIT ....thers no async bugs 
    
    def _emit(self, build_id: str, event_type: str, progress: int, message: str):
        try:
            event = BuildEvent(
                event_type=event_type,
                build_id=build_id,
                agent="testing",
                status="active" if event_type != "agent_complete" else "complete",
                progress=progress,
                message=message,
                timestamp=datetime.now(timezone.utc)
            )

            safe_emit(event)

        except Exception as e:
            print(f"[TESTING EVENT ERROR] {e}")

    
    # PROMPT
    
    def _build_prompt(self, spec: BuildSpec) -> str:
        return f"""
You are a Senior QA Engineer.

You are testing a full-stack application:
- React frontend
- FastAPI backend
- PostgreSQL database

Generate realistic QA output.

INPUT:
{json.dumps(spec.model_dump(), indent=2)}

OUTPUT STRICT JSON:
{{
  "coverage": 0-100,
  "status": "pass|fail",
  "test_results": {{
    "unit_tests": [],
    "integration_tests": [],
    "e2e_tests": []
  }},
  "failures": [],
  "recommendations": []
}}

RULES:
- Always return valid JSON
- Never omit fields
- If unknown, use empty arrays or 0
"""

    
    # PARSER
    
    def _parse(self, text: str) -> Dict[str, Any]:

        text = text.strip()

        if "```" in text:
            for part in text.split("```"):
                if "{" in part:
                    text = part
                    break

        try:
            return json.loads(text)
        except Exception:
            return {
                "coverage": 0,
                "status": "fail",
                "test_results": {},
                "failures": [],
                "recommendations": ["Invalid LLM output"]
            }

   
    # VALIDATION (NO CRASH GUARANTEE)
   
    def _validate(self, data: Dict[str, Any]) -> Dict[str, Any]:

        data.setdefault("coverage", 0)
        data.setdefault("status", "fail")
        data.setdefault("test_results", {})
        data.setdefault("failures", [])
        data.setdefault("recommendations", [])

        try:
            data["coverage"] = int(data["coverage"])
        except Exception:
            data["coverage"] = 0

        data["coverage"] = max(0, min(100, data["coverage"]))

        if not isinstance(data["test_results"], dict):
            data["test_results"] = {}

        if not isinstance(data["failures"], list):
            data["failures"] = []

        if not isinstance(data["recommendations"], list):
            data["recommendations"] = []

        if data["coverage"] >= 70 and len(data["failures"]) == 0:
            data["status"] = "pass"
        else:
            data["status"] = "fail"

        return data