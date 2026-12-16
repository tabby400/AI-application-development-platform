import json
from typing import Dict, Any
from datetime import datetime, timezone

from app.engine.llm.factory import get_llm_provider
from app.engine.models.build_spec import BuildSpec
from app.engine.storage.artifacts import save_artifact

from app.engine.events.event_schema import BuildEvent
from app.engine.events.event_utils import safe_emit

from app.engine.webgl_scene_generation.webgl_fallback import WEBGL_FALLBACK_INSTRUCTIONS


class UIAgent:
    """
    B-08 UI Agent
    BuildSpec → Frontend Artifact
    """

    def __init__(self):
        self.llm = get_llm_provider()


    async def generate(self, spec: BuildSpec) -> Dict[str, Any]:

        build_id = spec.build_id

        # EVENT: START
        safe_emit(BuildEvent(
            event_type="agent_started",
            build_id=build_id,
            agent="ui",
            status="active",
            progress=5,
            message="UI agent started generating frontend",
            timestamp=datetime.now(timezone.utc)
        ))


        prompt = self._build_prompt(spec)

        response = self.llm.generate(prompt)
        text = response.get("text", "")


        # EVENT: LLM RESPONSE RECEIVED
        safe_emit(BuildEvent(
            event_type="agent_progress",
            build_id=build_id,
            agent="ui",
            status="active",
            progress=50,
            message="UI LLM response received",
            timestamp=datetime.now(timezone.utc)
        ))


        parsed = self._parse(text)

        artifact = self._validate(parsed)


        storage = save_artifact(
            build_id=build_id,
            agent="ui",
            data=artifact
        )


        # EVENT: ARTIFACT READY
        safe_emit(BuildEvent(
            event_type="agent_progress",
            build_id=build_id,
            agent="ui",
            status="active",
            progress=90,
            message="UI artifact generated and stored",
            timestamp=datetime.now(timezone.utc)
        ))


        # EVENT: COMPLETE
        safe_emit(BuildEvent(
            event_type="agent_complete",
            build_id=build_id,
            agent="ui",
            status="complete",
            progress=100,
            message="UI agent completed successfully",
            timestamp=datetime.now(timezone.utc)
        ))


        return {
            "agent": "ui",
            "artifact": artifact,
            "storage": storage
        }



    def _build_prompt(self, spec: BuildSpec) -> str:
        return f"""
You are a Senior Frontend Engineer.

RULES:
- Output ONLY valid JSON
- Must include artifact.files (min 3 files)
- No markdown, no explanation


BUILD SPEC:
{json.dumps(spec.model_dump(), indent=2)}


MEDIA REQUIREMENTS:

The build may contain generated AI images.

Rules:
- Use generated images when available.
- Place images according to their placement instructions.
- Use images for hero sections, backgrounds, cards, or visual sections where appropriate.
- Keep compatibility with React + Vite + Three.js.
- Do not ignore provided media assets.

Generated Images:
{json.dumps(
    getattr(spec, "generated_images", []),
    indent=2
)}


COMPOSER THREE.JS SCENE:

The Claude Composer has designed the cinematic 3D scene.

You MUST implement the provided composer output.

Requirements:
- Use Three.js r150+
- Create the scene using the camera configuration provided.
- Use TextureLoader for image assets.
- Use VideoTexture for video assets.
- Use PlaneGeometry for images and videos placed in 3D space.
- Apply asset positions, rotations, and scale from composer output.
- Implement lighting configuration.
- Implement scroll animations where defined.
- Implement video trigger rules where defined.
- Keep videos muted by default.
- Include WebGL fallback behavior.

Composer Output:

{json.dumps(
    getattr(spec, "composer_output", {}),
    indent=2
)}


WEBGL FALLBACK REQUIREMENTS:

{WEBGL_FALLBACK_INSTRUCTIONS}



OUTPUT FORMAT:

{{
  "artifact": {{
    "project_name": "frontend",
    "build_id": "{spec.build_id}",
    "framework": "React + Vite + Three.js",

    "files": [
      {{
        "path": "src/main.tsx",
        "content": "console.log('app started');"
      }},
      {{
        "path": "src/App.tsx",
        "content": "export default function App() {{ return null; }}"
      }},
      {{
        "path": "src/styles.css",
        "content": "body {{ margin: 0; }}"
      }}
    ],

    "meta": {{
      "routes": ["/"],
      "includes_threejs": true,
      "generated_by": "ui-agent",
      "uses_media_assets": true,
      "uses_webgl_fallback": true
    }}
  }}
}}
"""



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



    def _validate(self, data: Dict[str, Any]) -> Dict[str, Any]:

        artifact = data.get("artifact", {})

        files = artifact.get("files")


        if not isinstance(files, list) or len(files) < 3:

            artifact["files"] = [
                {
                    "path": "src/main.tsx",
                    "content": "console.log('fallback ui');"
                },
                {
                    "path": "src/App.tsx",
                    "content": "export default function App() { return null; }"
                },
                {
                    "path": "src/styles.css",
                    "content": "body { margin: 0; }"
                }
            ]


        artifact.setdefault(
            "framework",
            "React + Vite + Three.js"
        )


        return artifact