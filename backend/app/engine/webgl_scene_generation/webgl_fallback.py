WEBGL_FALLBACK_INSTRUCTIONS = """

WEBGL FALLBACK REQUIREMENT:

The generated website must support browsers without WebGL support.

Implementation requirements:

1. Detect WebGL availability before initializing Three.js.

Example:

function isWebGLAvailable() {
    try {
        const canvas = document.createElement("canvas");

        return !!(
            window.WebGLRenderingContext &&
            (
                canvas.getContext("webgl") ||
                canvas.getContext("experimental-webgl")
            )
        );

    } catch (error) {
        return false;
    }
}


2. If WebGL is available:

Render:
- Three.js r150+ scene
- camera system
- lighting
- asset placement
- animations
- video textures
- scroll interactions


3. If WebGL is unavailable:

Do not initialize Three.js.

Render:
- static image version
- normal HTML layout
- available media assets


4. Fallback requirements:

- Never show a blank page.
- Preserve website content.
- Use provided image assets.
- Keep accessibility.
- Avoid runtime crashes.

"""