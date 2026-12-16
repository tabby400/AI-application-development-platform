from typing import Dict, Any


class ThreeSceneBuilder:
    """
    Converts validated Claude scene JSON
    into a Three.js scene blueprint.

    Responsibilities:
    - Prepare camera
    - Prepare image assets
    - Prepare video assets
    - Prepare lighting
    - Prepare animations
    - Preserve Three.js placement rules
    """



    def build(
        self,
        scene: Dict[str, Any],
    ) -> Dict[str, Any]:


        return {

            "three_version": "r150",


            "camera": self.build_camera(
                scene.get(
                    "camera",
                    {}
                )
            ),


            "assets": self.build_assets(
                scene.get(
                    "assets",
                    []
                )
            ),


            "lighting": self.build_lighting(
                scene.get(
                    "lighting",
                    {}
                )
            ),


            "animations": scene.get(
                "animations",
                []
            ),


            "fallback": scene.get(
                "fallback",
                {}
            )

        }




    def build_camera(
        self,
        camera: Dict[str, Any],
    ) -> Dict[str, Any]:


        return {

            "type": "PerspectiveCamera",

            "config": {

                "position": camera.get(
                    "position",
                    {}
                ),

                "target": camera.get(
                    "target",
                    {}
                ),

                "scroll_enabled": camera.get(
                    "scroll_enabled",
                    False
                )

            }

        }




    def build_assets(
        self,
        assets: list,
    ) -> list:


        output = []


        for asset in assets:


            base_asset = {

                "id": asset.get(
                    "id"
                ),

                "url": asset.get(
                    "url"
                ),

                "type": asset.get(
                    "type"
                ),


                "geometry": "PlaneGeometry",


                "position": asset.get(
                    "position",
                    {}
                ),


                "rotation": asset.get(
                    "rotation",
                    {}
                ),


                "scale": asset.get(
                    "scale",
                    {}
                )

            }



            if asset.get(
                "type"
            ) == "image":


                output.append({

                    **base_asset,

                    "texture_type": "texture",

                    "loader": "TextureLoader",

                })




            elif asset.get(
                "type"
            ) == "video":


                output.append({

                    **base_asset,

                    "texture_type": "video_texture",

                    "loader": "VideoTexture",


                    "video_config": {

                        "autoplay": asset.get(
                            "autoplay",
                            False
                        ),

                        "loop": asset.get(
                            "loop",
                            False
                        ),

                        "muted": asset.get(
                            "muted",
                            True
                        )

                    }

                })


        return output





    def build_lighting(
        self,
        lighting: Dict[str, Any],
    ) -> Dict[str, Any]:


        return {


            "ambient_light": lighting.get(
                "ambient_light",
                True
            ),


            "directional_light": lighting.get(
                "directional_light",
                True
            )

        }