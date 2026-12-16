import json
from datetime import datetime, timezone
from typing import Dict, Any
import re

from app.engine.llm.factory import get_llm_provider
from app.engine.models.build_spec import BuildSpec


class ArchitectAgent:

    def __init__(self):
        self.llm = get_llm_provider()


    def generate_build_spec(
        self,
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:

        build_id = payload["build_id"]
        project_id = payload["project_id"]
        prompt = payload["prompt"]

        assets = payload.get(
            "asset_manifest",
            []
        )

        llm_prompt = self._build_prompt(
            prompt,
            assets
        )

        response = self.llm.generate(
            llm_prompt
        )

        text = response["text"]

        parsed = self._parse(
            text
        )

        parsed = self._normalize(
            parsed,
            prompt,
            build_id,
            project_id,
            assets
        )

        spec = BuildSpec.model_validate(
            parsed
        )

        return spec.model_dump()



    def _build_prompt(
        self,
        prompt: str,
        assets: list
    ) -> str:

        return f"""
You are a Senior System Architect.

Return ONLY valid JSON matching BuildSpec.

The BuildSpec must include:

- build_id
- project_id
- prompt
- stack
- features
- complexity
- agents
- media_plan
- created_at


MEDIA PLAN REQUIREMENTS:

generate_images:

Each image requires:

- id
- prompt
- placement
- orientation
- animate


Allowed orientation values:

- landscape
- portrait


user_uploads:

Each requires:

- id
- b2_url
- type
- placement
- animate


Rules:

- animation_style must be "cinematic_ambient"
- uploaded videos must have animate=false
- complexity must be one of:
  low
  medium
  high


Return stack as an object:

{{
 "frontend":"React + Vite",
 "backend":"FastAPI",
 "database":"PostgreSQL",
 "auth":"JWT",
 "deploy":"Railway"
}}


UPLOADED ASSETS:

{json.dumps(assets, indent=2)}


USER REQUEST:

{prompt}

"""



    def _parse(
        self,
        text: str
    ) -> Dict[str, Any]:

        text = text.strip()

        match = re.search(
            r"\{.*\}",
            text,
            re.DOTALL
        )

        if not match:

            raise ValueError(
                f"No JSON found:\n{text}"
            )


        json_str = match.group()


        try:

            return json.loads(
                json_str
            )

        except json.JSONDecodeError as e:

            raise ValueError(
                f"Invalid JSON:\n{text}\n{e}"
            )



    def _normalize(
        self,
        data: Dict[str, Any],
        prompt: str,
        build_id: str,
        project_id: str,
        assets: list
    ) -> Dict[str, Any]:


        # =========================
        # NORMALIZE UPLOADS
        # =========================

        uploaded_assets = []


        for index, asset in enumerate(assets):

            uploaded_assets.append(
                {
                    "id":
                        f"upload_{index+1}",

                    "b2_url":
                        asset.get(
                            "b2_url",
                            ""
                        ),

                    "type":
                        asset.get(
                            "type",
                            "image"
                        ),

                    "placement":
                        "hero_section",

                    "animate":
                        False
                        if asset.get(
                            "type"
                        ) == "video"
                        else True
                }
            )



        # =========================
        # NORMALIZE MEDIA PLAN
        # =========================

        media_plan = data.get(
            "media_plan",
            {}
        )


        media_plan.setdefault(
            "generate_images",
            []
        )

        media_plan.setdefault(
            "user_uploads",
            uploaded_assets
        )

        media_plan.setdefault(
            "animation_style",
            "cinematic_ambient"
        )

        media_plan.setdefault(
            "scene_mood",
            "cinematic immersive"
        )



        # =========================
        # CLEAN GENERATED IMAGES
        # =========================

        cleaned_images = []


        for index, image in enumerate(
            media_plan.get(
                "generate_images",
                []
            )
        ):

            cleaned_images.append(
                {

                    "id":
                        image.get(
                            "id",
                            f"image_{index+1}"
                        ),


                    "prompt":
                        image.get(
                            "prompt",
                            prompt
                        ),


                    "placement":
                        image.get(
                            "placement",
                            "hero_section"
                        ),


                    "orientation":
                        image.get(
                            "orientation"
                        )
                        if image.get(
                            "orientation"
                        ) in [
                            "landscape",
                            "portrait"
                        ]
                        else "landscape",


                    "animate":
                        image.get(
                            "animate"
                        )
                        if isinstance(
                            image.get(
                                "animate"
                            ),
                            bool
                        )
                        else True

                }
            )


        media_plan["generate_images"] = cleaned_images



        # =========================
        # CLEAN USER UPLOADS
        # =========================

        for upload in media_plan.get(
            "user_uploads",
            []
        ):

            if upload.get(
                "type"
            ) == "video":

                upload["animate"] = False



        # =========================
        # NORMALIZE STACK
        # =========================

        raw_stack = data.get(
            "stack"
        )


        if isinstance(
            raw_stack,
            dict
        ):

            stack = raw_stack


        else:

            stack = {

                "frontend":
                    "React + Vite",

                "backend":
                    "FastAPI",

                "database":
                    "PostgreSQL",

                "auth":
                    "JWT",

                "deploy":
                    "Railway"
            }



        # =========================
        # NORMALIZE COMPLEXITY
        # =========================

        complexity = data.get(
            "complexity",
            "medium"
        )


        if complexity not in [
            "low",
            "medium",
            "high"
        ]:

            complexity = "medium"



        # =========================
        # FINAL BUILDSPEC
        # =========================

        return {

            "build_id":
                build_id,


            "project_id":
                project_id,


            "prompt":
                prompt,


            "stack":
                stack,


            "features":
                data.get(
                    "features"
                )
                or [
                    "auth"
                ],


            "complexity":
                complexity,


            "agents":
                data.get(
                    "agents"
                )
                or [
                    "ui",
                    "backend",
                    "database",
                    "security",
                    "testing",
                    "devops"
                ],


            "media_plan":
                media_plan,


            "created_at":
                data.get(
                    "created_at"
                )
                or datetime.now(
                    timezone.utc
                ).isoformat()

        }