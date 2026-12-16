import os
import json
import uuid
from datetime import datetime
from typing import Dict, Any

from app.engine.llm.base import LLMProvider


class MockProvider(LLMProvider):
    """
    Stable mock provider for full end-to-end Veyron testing.
    Simulates LLM responses without calling external providers.
    """

    def __init__(self):
        self.env = os.getenv(
            "ENVIRONMENT",
            "development"
        )


    # =====================================================
    # MAIN ENTRY
    # =====================================================

    def generate(
        self,
        prompt: str,
        **kwargs
    ) -> Dict[str, Any]:

        prompt_lower = prompt.lower()

        build_id = kwargs.get(
            "build_id",
            f"build-{uuid.uuid4()}"
        )

        project_id = kwargs.get(
            "project_id",
            str(uuid.uuid4())
        )


        base_ctx = {
            "build_id": build_id,
            "project_id": project_id,
            "prompt": prompt
        }
        if "composer" in prompt_lower:
            payload = self._composer(base_ctx)

        elif "system architect" in prompt_lower or "buildspec" in prompt_lower:
            payload = self._architect(base_ctx)

        elif "frontend engineer" in prompt_lower:
            payload = self._ui(base_ctx)

        elif "backend engineer" in prompt_lower:
            payload = self._backend(base_ctx)

        elif "database architect" in prompt_lower:
            payload = self._database(base_ctx)

        elif "security engineer" in prompt_lower:
            payload = self._security(base_ctx)

        elif "qa engineer" in prompt_lower:
            payload = self._testing(base_ctx)

        elif "devops engineer" in prompt_lower:
            payload = self._devops(base_ctx)

        else:
            payload = self._architect(base_ctx)


        return {
            "text": json.dumps(payload),

            "raw": {
                "provider": "mock",
                "environment": self.env
            }
        }



    # =====================================================
    # ARCHITECT MOCK RESPONSE
    # =====================================================

    def _architect(self, ctx):

        return {

            **ctx,


            "stack": {

                "frontend": "React + Vite",

                "backend": "FastAPI",

                "database": "PostgreSQL",

                "auth": "JWT",

                "deploy": "Docker"

            },


            "features": [

                "auth",

                "dashboard"

            ],


            "complexity": "medium",


            "agents": [

                "ui",

                "backend",

                "database",

                "security",

                "testing",

                "devops"

            ],


            # MEDIA PIPELINE CONTRACT
            "media_plan": {

                "generate_images": [

                    {

                        "id": "hero_image",

                        "prompt": "Cinematic hero image for generated website",

                        "placement": "hero_section",

                        "orientation": "landscape",

                        "animate": True

                    }

                ],


                "user_uploads": [],


                "animation_style": "cinematic_ambient",


                "scene_mood": "cinematic immersive"

            },


            "created_at": datetime.utcnow().isoformat()

        }



    # =====================================================
    # UI
    # =====================================================

    def _ui(self, ctx):

        return {

            "artifact": {

                "framework": "React + Vite",

                "entry": "src/main.tsx",

                "files": [

                    {
                        "path": "index.html",
                        "content": "<div id='root'></div>"
                    },

                    {
                        "path": "src/main.tsx",
                        "content": "console.log('UI running')"
                    },

                    {
                        "path": "src/App.tsx",
                        "content": "export default function App(){return <h1>Mock UI</h1>}"
                    }

                ],

                "meta": {

                    "generated_by": "mock-ui-agent"

                }

            }

        }



    # =====================================================
    # BACKEND
    # =====================================================

    def _backend(self, ctx):

        return {

            "artifact": {

                "framework": "FastAPI",

                "entry": "app/main.py",

                "files": [

                    {
                        "path": "app/main.py",
                        "content": "# FastAPI app"
                    },

                    {
                        "path": "app/routes.py",
                        "content": "# routes"
                    }

                ],

                "meta": {

                    "auth": True

                }

            }

        }



    # =====================================================
    # DATABASE
    # =====================================================

    def _database(self, ctx):

        return {

            "artifact": {

                "engine": "PostgreSQL",

                "files": [

                    {
                        "path": "schema.sql",
                        "content": "-- tables"
                    },

                    {
                        "path": "migrations/init.sql",
                        "content": "-- init"
                    }

                ],

                "meta": {

                    "orm": "SQLAlchemy"

                }

            }

        }



    # =====================================================
    # SECURITY
    # =====================================================

    def _security(self, ctx):

        return {

            "security_score": 95,

            "issues": [],

            "recommendations": [

                "Enable CSP",

                "Add rate limiting"

            ],

            "status": "pass"

        }



    # =====================================================
    # TESTING
    # =====================================================

    def _testing(self, ctx):

        return {

            "coverage": 92,

            "status": "pass",

            "test_results": {

                "unit": 10,

                "integration": 5

            }

        }



    # =====================================================
    # DEVOPS
    # =====================================================

    def _devops(self, ctx):

        build_id = ctx["build_id"]

        preview_url = "http://localhost:8000/docs"


        artifact = {

            "deployment_url": preview_url,

            "url": preview_url,

            "preview_url": preview_url,

            "subdomain": "localhost",

            "status": "success",

            "provider": "mock",

            "deployment_id": build_id,

            "entry": "index.html"

        }


        return {

            "artifact": artifact,

            "logs": [

                "Build completed",

                "Container started",

                "Preview available"

            ],

            "build_status": "success",

            "deployment_url": preview_url,

            "url": preview_url

        }

    # =====================================================
    # COMPOSER
    # =====================================================

    def _composer(self, ctx):

        return {

            "camera": {

                "position": {
                    "x": 0,
                    "y": 2,
                    "z": 8
                },

                "target": {
                    "x": 0,
                    "y": 0,
                    "z": 0
                },

                "scroll_enabled": True

            },


            "assets": [

                {
                    "id": "hero_image",

                    "type": "image",

                    "url": "https://mock-b2.com/hero-image.png",
                    "geometry": "plane",
                    "texture_type": "texture",

                    "position": {
                        "x": 0,
                        "y": 0,
                        "z": -2
                    },

                    "rotation": {
                        "x": 0,
                        "y": 0,
                        "z": 0
                    },

                    "scale": {
                        "x": 3,
                        "y": 3,
                        "z": 1
                    },

                    "autoplay": False,

                    "loop": False,

                    "muted": True
                },


                {
                    "id": "hero_video",

                    "type": "video",

                    "url": "https://mock-b2.com/hero-video.mp4",
                    "geometry": "plane",
                    "texture_type": "video_texture",

                    "position": {
                        "x": 0,
                        "y": 1,
                        "z": -4
                    },

                    "rotation": {
                        "x": 0,
                        "y": 0,
                        "z": 0
                    },

                    "scale": {
                        "x": 4,
                        "y": 4,
                        "z": 1
                    },

                    "autoplay": True,

                    "loop": True,

                    "muted": True
                }

            ],


            "lighting": {

                "ambient_light": True,

                "directional_light": True

            },


            "animations": [

                {
                    "asset_id": "hero_image",

                    "trigger": "scroll",

                    "effect": "slow_parallax"

                },

                {
                    "asset_id": "hero_video",

                    "trigger": "load",

                    "effect": "ambient_motion"

                }

            ],


            "fallback": {

                "enabled": True,

                "static_images": [

                    "https://mock-b2.com/hero-image.png"

                ]

            }

        }