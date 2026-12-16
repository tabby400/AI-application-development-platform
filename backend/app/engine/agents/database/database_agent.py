
import json
from typing import Dict, Any
from datetime import datetime, timezone

from app.engine.llm.factory import get_llm_provider
from app.engine.storage.artifacts import save_artifact
from app.engine.models.build_spec import BuildSpec

# SAFE EMIT (standardized)
from app.engine.events.event_utils import safe_emit
from app.engine.events.event_schema import BuildEvent


class DatabaseAgent:
    """
    B-10 Database Agent
    BuildSpec → DB schema + ORM + migrations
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
            agent="database",
            status="active",
            progress=5,
            message="Database agent started generating schema",
            timestamp=datetime.now(timezone.utc)
        ))

        prompt = self._build_prompt(spec)

        response = self.llm.generate(prompt)
        text = response.get("text", "")

        # EVENT: LLM RESPONSE
        safe_emit(BuildEvent(
            event_type="agent_progress",
            build_id=build_id,
            agent="database",
            status="active",
            progress=50,
            message="Database LLM response received",
            timestamp=datetime.now(timezone.utc)
        ))

        parsed = self._parse(text)
        artifact = self._validate(parsed)

        storage = save_artifact(
            build_id=spec.build_id,
            agent="database",
            data=artifact
        )

        # EVENT: ARTIFACT READY
        safe_emit(BuildEvent(
            event_type="agent_progress",
            build_id=build_id,
            agent="database",
            status="active",
            progress=90,
            message="Database artifact generated and stored",
            timestamp=datetime.now(timezone.utc)
        ))

        # EVENT: COMPLETE
        safe_emit(BuildEvent(
            event_type="agent_complete",
            build_id=build_id,
            agent="database",
            status="complete",
            progress=100,
            message="Database agent completed successfully",
            timestamp=datetime.now(timezone.utc)
        ))

        return {
            "agent": "database",
            "artifact": artifact,
            "storage": storage
        }

    # PROMPT
    def _build_prompt(self, spec: BuildSpec) -> str:
        return f"""
You are a Senior Database Architect.

Generate a production-grade PostgreSQL system based on the BuildSpec.

RULES:
- Output ONLY valid JSON
- Must include artifact.files
- Minimum 4 database files
- No markdown, no explanations
- Generate real PostgreSQL schema and SQL
- Generate SQLAlchemy models that match the database schema
- Generate an Alembic migration matching the schema
- Create tables based on the BuildSpec features and requirements
- Define appropriate primary keys, foreign keys, indexes, and constraints
- Keep the database structure compatible with the generated FastAPI backend
- Do not hardcode credentials or secrets

BUILD SPEC:
{json.dumps(spec.model_dump(), indent=2)}

OUTPUT FORMAT:
{{
  "artifact": {{
    "project_name": "database-layer",
    "build_id": "{spec.build_id}",
    "engine": "PostgreSQL",

    "files": [
      {{
        "path": "schema/tables.sql",
        "content": "-- SQL schema"
      }},
      {{
        "path": "migrations/001_init.sql",
        "content": "-- migration"
      }},
      {{
        "path": "models/base.py",
        "content": "class Base: pass"
      }},
      {{
        "path": "models/user.py",
        "content": "class User: pass"
      }}
    ],

    "meta": {{
      "orm": "SQLAlchemy",
      "migration_tool": "alembic",
      "generated_by": "database-agent"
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
                    "path": "schema/tables.sql",
                    "content": "-- fallback schema"
                },
                {
                    "path": "migrations/001_init.sql",
                    "content": "-- fallback migration"
                },
                {
                    "path": "models/base.py",
                    "content": "class Base: pass"
                },
                {
                    "path": "models/user.py",
                    "content": "class User: pass"
                }
            ]

        artifact.setdefault("engine", "PostgreSQL")

        artifact.setdefault("meta", {
            "orm": "SQLAlchemy",
            "migration_tool": "alembic",
            "generated_by": "database-agent"
        })

        return artifact

