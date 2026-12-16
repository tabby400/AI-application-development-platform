from typing import Dict, Any
import json

from app.engine.llm.factory import get_llm_provider

from app.engine.composer.prompt import build_composer_prompt
from app.engine.composer.validator import ThreeSceneValidator
from app.engine.composer.builder import ThreeSceneBuilder



class ComposerAgent:
    """
    Claude 3D Composition Agent.

    Responsibilities:
    - Receive BuildSpec.
    - Receive asset manifest.
    - Generate cinematic Three.js scene instructions.
    - Validate Claude output.
    - Convert validated scene into Three.js blueprint.

    Not responsible for:
    - workflow orchestration
    - deployment
    - image generation
    - video generation
    - uploads
    """



    def __init__(self):

        self.provider = get_llm_provider()

        self.validator = ThreeSceneValidator()

        self.builder = ThreeSceneBuilder()




    def compose_scene(
        self,
        build_spec: Dict[str, Any],
        asset_manifest: Dict[str, Any],
    ) -> Dict[str, Any]:


        prompt = build_composer_prompt(
            build_spec,
            asset_manifest,
        )


        result = self.provider.generate(
            prompt=prompt
        )


        scene_output = self._parse_response(
            result
        )


        validation = self.validator.validate(
            scene_output
        )



        if not validation["valid"]:


            retry_prompt = self.validator.build_retry_prompt(
                prompt,
                validation["errors"],
            )


            retry_result = self.provider.generate(
                prompt=retry_prompt
            )


            retry_output = self._parse_response(
                retry_result
            )


            retry_validation = self.validator.validate(
                retry_output
            )


            if retry_validation["valid"]:


                three_scene = self.builder.build(
                    retry_validation["scene"]
                )


                return {

                    "scene": three_scene,

                    "status": "generated_after_retry",

                }



            return {

                "scene": None,

                "status": "validation_failed",

                "errors": retry_validation["errors"],

            }




        three_scene = self.builder.build(
            validation["scene"]
        )


        return {

            "scene": three_scene,

            "status": "generated",

        }




    def _parse_response(
        self,
        response: Dict[str, Any],
    ) -> Dict[str, Any]:

        """
        Converts LLM provider response into
        raw Three.js scene JSON.
        """


        text = response.get(
            "text",
            response
        )


        if isinstance(text, dict):

            return text



        text = text.strip()



        if "```" in text:

            for part in text.split("```"):

                if "{" in part:

                    text = part

                    break



        try:

            return json.loads(text)


        except Exception:


            return {}