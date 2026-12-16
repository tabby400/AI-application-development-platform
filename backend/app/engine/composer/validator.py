from typing import Dict, Any

from pydantic import ValidationError

from app.engine.composer.schema import ThreeSceneSchema



class ThreeSceneValidator:
    """
    Validates Claude's Three.js scene output.

    Responsibilities:
    - Ensure Claude output matches Three.js schema.
    - Reject invalid scene structures.
    - Provide validation errors for retry.
    """



    def validate(
        self,
        scene_output: Dict[str, Any],
    ) -> Dict[str, Any]:

        # Claude may return:
        #
        # {
        #    "scene": {
        #        "camera": {},
        #        ...
        #    }
        # }
        #
        # Normalize it.

        scene_output = scene_output.get(
            "scene",
            scene_output
        )


        try:

            validated = ThreeSceneSchema.model_validate(
                scene_output
            )


            return {

                "valid": True,

                "scene": validated.model_dump(),

                "errors": None,

            }


        except ValidationError as error:


            return {

                "valid": False,

                "scene": None,

                "errors": error.errors(),

            }




    def build_retry_prompt(
        self,
        original_prompt: str,
        errors: Any,
    ) -> str:


        return f"""
Your previous Three.js scene output failed validation.

Validation errors:

{errors}


Fix the JSON structure.

Rules:

- Return JSON only.
- Follow the required ThreeSceneSchema.
- Include:
  - camera
  - assets
  - lighting
  - animations
  - fallback

Asset rules:
- Images use PlaneGeometry with texture.
- Videos use PlaneGeometry with video_texture.
- Videos must be muted.
- Ambient videos should loop.

Do not add explanations.


Original instructions:

{original_prompt}
"""