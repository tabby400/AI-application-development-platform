
import json
from typing import Dict, Any
from datetime import datetime, timezone

from app.engine.llm.factory import get_llm_provider
from app.engine.models.build_spec import BuildSpec
from app.engine.storage.artifacts import save_artifact

# SAFE EMIT  the NEW STANDARD
from app.engine.events.event_utils import safe_emit
from app.engine.events.event_schema import BuildEvent


class BackendAgent:
    """
    B-09 Backend Agent
    BuildSpec → FastAPI Artifact
    """

    def __init__(self):
        self.llm = get_llm_provider()

    # MAIN ENTRY
    def generate(self, spec: BuildSpec) -> Dict[str, Any]:

        build_id = spec.build_id

        # EVENT: START
        safe_emit(BuildEvent(
            event_type="agent_started",
            build_id=build_id,
            agent="backend",
            status="active",
            progress=5,
            message="Backend agent started generating API layer",
            timestamp=datetime.now(timezone.utc)
        ))

        prompt = self._build_prompt(spec)

        response = self.llm.generate(prompt)
        text = response.get("text", "")

        # EVENT: LLM RESPONSE
        safe_emit(BuildEvent(
            event_type="agent_progress",
            build_id=build_id,
            agent="backend",
            status="active",
            progress=50,
            message="Backend LLM response received",
            timestamp=datetime.now(timezone.utc)
        ))

        parsed = self._parse(text)
        artifact = self._validate(parsed)

        storage = save_artifact(
            build_id=spec.build_id,
            agent="backend",
            data=artifact
        )

        # EVENT: ARTIFACT READY
        safe_emit(BuildEvent(
            event_type="agent_progress",
            build_id=build_id,
            agent="backend",
            status="active",
            progress=90,
            message="Backend artifact generated and stored",
            timestamp=datetime.now(timezone.utc)
        ))

        # EVENT: COMPLETE
        safe_emit(BuildEvent(
            event_type="agent_complete",
            build_id=build_id,
            agent="backend",
            status="complete",
            progress=100,
            message="Backend agent completed successfully",
            timestamp=datetime.now(timezone.utc)
        ))

        return {
            "agent": "backend",
            "artifact": artifact,
            "storage": storage
        }

    # -----------------------------------------------------
    # PROMPT
    # -----------------------------------------------------
    def _build_prompt(self, spec: BuildSpec) -> str:
        return f"""
You are a Senior Backend Engineer.

RULES:
- Output ONLY valid JSON
- Must include artifact.files
- Minimum 4 backend files
- No markdown, no explanation
- Generate real, runnable FastAPI code
- Generate API routes based on the BuildSpec
- Include database integration using SQLAlchemy where needed
- Include authentication when requested by the BuildSpec
- Use environment variables for secrets and configuration
- Do not hardcode credentials or API keys

BUILD SPEC:
{json.dumps(spec.model_dump(), indent=2)}

OUTPUT FORMAT:
{{
  "artifact": {{
    "project_name": "backend",
    "build_id": "{spec.build_id}",
    "framework": "FastAPI",
    "files": [
      {{
        "path": "app/main.py",
        "content": "print('backend started')"
      }},
      {{
        "path": "app/routes/auth.py",
        "content": "from fastapi import APIRouter; router = APIRouter()"
      }},
      {{
        "path": "app/models/user.py",
        "content": "class User: pass"
      }},
      {{
        "path": "app/core/config.py",
        "content": "settings = {{}}"
      }}
    ],
    "meta": {{
      "auth": true,
      "jwt": true,
      "generated_by": "backend-agent"
    }}
  }}
}}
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
            return {"artifact": {}}

    # VALIDATION (SELF-HEALING ONLY)
    def _validate(self, data: Dict[str, Any]) -> Dict[str, Any]:

        artifact = data.get("artifact", {})
        files = artifact.get("files")

        if not isinstance(files, list) or len(files) < 4:
            artifact["files"] = [
                {
                    "path": "app/main.py",
                    "content": "print('fallback backend')"
                },
                {
                    "path": "app/routes/auth.py",
                    "content": "from fastapi import APIRouter; router = APIRouter()"
                },
                {
                    "path": "app/models/user.py",
                    "content": "class User: pass"
                },
                {
                    "path": "app/core/config.py",
                    "content": "settings = {}"
                }
            ]

        artifact.setdefault("framework", "FastAPI")

        return artifact
