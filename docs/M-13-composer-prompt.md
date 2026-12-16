# M-13 — Claude Composer Prompt Engineering

## 1. Overview

Veyron uses a Claude-based Composer Agent to design the cinematic 3D composition of generated websites.

The Composer receives:

* The generated `BuildSpec`
* The available asset manifest containing images and videos

The Composer acts as the visual director of the website.

It determines how available media assets should be arranged and presented within a Three.js/WebGL scene.

The Composer does not generate images or videos. Those responsibilities belong to the Image Agent and Video Agent.

The Composer produces a structured JSON scene specification containing:

* Camera configuration
* Asset placement
* Asset transformations
* Lighting
* Animations
* Video playback behavior
* WebGL fallback instructions

---

## 2. Composer Prompt

The Composer prompt is implemented in the Composer prompt builder.

The system prompt defines Claude as:

> Veyron's cinematic 3D website composer.

Claude is instructed to act as the visual director and decide:

* Where assets exist in 3D space
* Camera positioning and movement
* Lighting
* Animation behavior
* Video playback behavior
* Overall cinematic feeling

The Composer receives information from the BuildSpec and Asset Manifest so that the scene can adapt to the individual website being generated.

---

## 3. Why Claude Is Used for Composition

The Composer uses an LLM because different websites require different visual compositions.

For example, a restaurant website, technology website, portfolio, and fashion website should not necessarily use the same camera position, asset arrangement, lighting, or animation.

Claude can use the website's:

* Purpose
* Structure
* Brand style
* Colour palette
* Scene mood
* Available media assets

to make composition decisions.

This allows Veyron to use a consistent technical rendering system while allowing the visual composition to change according to the website.

---

## 4. Relationship Between Media Agents and Composer

The media pipeline separates asset creation from scene composition.

The flow is:

```text
BuildSpec
    ↓
Architect
    ↓
media_plan
    ↓
Image Agent
    ↓
Generated Images
    ↓
Video Agent
    ↓
Animated Videos
    ↓
Composer
    ↓
Three.js Scene Specification
```

The Image Agent is responsible for generating images.

The Video Agent is responsible for creating animated video assets from eligible images.

The Composer receives these finished assets and decides how they should be used within the 3D scene.

Therefore, the Composer does not create the image or video itself.

---

## 5. Three.js Integration

The Composer does not directly render the Three.js scene.

Instead, the Composer creates a JSON description of the desired scene.

The architecture is:

```text
BuildSpec + Asset Manifest
          ↓
    Claude Composer
          ↓
      Scene JSON
          ↓
   ThreeSceneBuilder
          ↓
 Three.js Scene Blueprint
          ↓
 Generated Frontend
          ↓
    Three.js Renderer
```

The `ThreeSceneBuilder` converts the validated Composer output into a standardized scene blueprint.

The generated frontend is responsible for using Three.js to actually render the scene in the browser.

---

## 6. Three.js Constraints

The Composer prompt defines the supported Three.js environment as Three.js r150+.

The supported rendering concepts include:

* `PlaneGeometry`
* `TextureLoader`
* `VideoTexture`
* GSAP ScrollTrigger

These constraints prevent Claude from producing an arbitrary rendering system that the Veyron frontend may not support.

The Composer therefore has creative freedom within a defined technical boundary.

---

## 7. Camera Composition

The Composer is instructed to create a cinematic camera setup.

Each scene must contain:

* Camera position
* Camera target
* Scroll-enabled movement

Camera movement should be:

* Intentional
* Cinematic
* Smooth
* Compatible with GSAP ScrollTrigger

Random or excessive camera movement is discouraged.

The purpose is to create depth and movement while keeping the website usable.

---

## 8. Asset Composition

Each scene asset must contain:

* ID
* Type
* URL
* Geometry
* Texture type
* Position
* Rotation
* Scale

The Composer uses X, Y and Z coordinates to control the position of assets in 3D space.

The Z axis is particularly important for:

* Parallax
* Depth
* Layering
* Cinematic composition

This allows assets to exist at different depths instead of behaving like ordinary flat webpage images.

---

## 9. Image Assets

Image assets are represented as textured planes.

The Composer is instructed to use:

```json
{
  "geometry": "plane",
  "texture_type": "texture"
}
```

The generated frontend can then use Three.js `TextureLoader` to load the image and apply it to the appropriate geometry.

---

## 10. Video Assets

Video assets are represented using video textures.

The Composer is instructed to use:

```json
{
  "geometry": "plane",
  "texture_type": "video_texture"
}
```

Video playback is intended to be ambient rather than distracting.

Videos should generally:

* Be muted
* Loop when appropriate
* Play subtly
* Support load, scroll, or hover triggers when appropriate

The prompt specifically discourages:

* Fast cuts
* Dramatic transitions
* Excessive motion

The purpose of video is to add life and atmosphere to the website.

---

## 11. Lighting

The Composer is required to include lighting in the scene.

The prompt requires:

* Ambient lighting
* Directional or point lighting

Lighting should respond to:

* Website purpose
* Scene mood
* Colour palette

This helps prevent the generated 3D scene from appearing flat.

---

## 12. Animation Strategy

The Composer is instructed to use subtle cinematic animation.

Preferred animation types include:

* Slow parallax
* Floating movement
* Smooth camera transitions
* Scroll-based reveals

Aggressive or distracting animations are discouraged.

The objective is to create a cinematic experience while maintaining usability.

---

## 13. WebGL Fallback

The Composer must provide fallback instructions for situations where WebGL is unavailable.

The generated website should:

* Detect WebGL availability
* Avoid crashing
* Avoid displaying a blank page
* Render the normal static website
* Use available image assets where appropriate

The 3D experience is therefore treated as an enhancement rather than a requirement for accessing the website.

---

## 14. Role of ThreeSceneBuilder

`ThreeSceneBuilder` is responsible for converting the validated Composer scene JSON into a standardized Three.js scene blueprint.

It prepares:

* Three.js version
* Camera
* Assets
* Lighting
* Animations
* Fallback configuration

For image assets, the builder prepares the asset for use with `TextureLoader`.

For video assets, the builder prepares the asset for use with `VideoTexture` and includes video playback configuration such as:

* Autoplay
* Loop
* Muted

The builder does not make creative decisions about the scene. Those decisions are made by the Composer.

The builder acts as a translation and normalization layer between the LLM output and the frontend renderer.

---

## 15. Prompt Engineering Strategy

The Composer prompt follows several principles.

### 15.1 Structured Output

Claude is required to return valid JSON only.

This allows Veyron to validate and process the response programmatically.

### 15.2 Controlled Technical Boundaries

The prompt specifies the supported Three.js technologies and asset structures.

This reduces the possibility of Claude producing unsupported scene instructions.

### 15.3 Creative Freedom Within Constraints

Claude is responsible for creative decisions such as:

* Asset positioning
* Camera composition
* Lighting
* Animation
* Depth
* Visual mood

However, these decisions must remain within Veyron's supported rendering architecture.

### 15.4 Cinematic but Subtle Motion

The prompt favors:

* Slow movement
* Ambient animation
* Parallax
* Smooth camera transitions
* Scroll-based effects

This is intended to produce a premium cinematic feeling without making the generated website distracting or difficult to use.

### 15.5 Graceful Degradation

Every scene includes fallback instructions so that the website remains usable when WebGL is unavailable.

---

## 16. Current Implementation Status

The Composer pipeline has been successfully integrated into the Veyron build workflow.

The workflow currently performs:

1. Architect generates the BuildSpec.
2. Image Agent processes image generation requirements.
3. Video Agent processes animation requirements.
4. Composer receives the BuildSpec and asset manifest.
5. Composer generates a 3D scene specification.
6. The scene specification continues through the build pipeline.
7. The assembler receives the media and Composer output.

The current development environment uses mock providers for testing the pipeline.

Therefore, the current mock tests verify the integration and data flow of the Composer pipeline rather than the final behavior of the production Claude model.

Real Claude Composer evaluations will be added separately once the real provider is enabled.

---

## 17. Composer Output Structure

The Composer is required to produce a scene containing the following major sections:

```json
{
  "camera": {},
  "assets": [],
  "lighting": {},
  "animations": [],
  "fallback": {}
}
```

This structure provides a predictable contract between the Composer and the rest of the Veyron media and rendering pipeline.

The contract allows the LLM to make creative composition decisions while keeping the output compatible with the application's rendering system.
 