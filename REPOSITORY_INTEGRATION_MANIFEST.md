# CutBlox Studio repository integration manifest

Updated: 2026-12-20

## Decision

CutBlox uses one unified orchestrator and one canonical final-render path. Repositories are adapters or references behind that surface; they are not exposed as separate tools to the user. Do not add another Blender skill repository wholesale.

## Integrate/adapt now

### `dimasma0305/blockrig`
URL: https://github.com/dimasma0305/blockrig

Role: primary Roblox-native character/animation adapter candidate.

Useful audited capabilities: Roblox-format `.mesh/.rbxm` readers, R6/R15 avatar construction, classic clothing/accessories, Roblox animation retargeting, facial acting, gaze/mouth timing, camera planning, word-timed captions, cinematic post effects, sound mixing, and framing/collision checks. License: repository code MIT; Roblox models/textures/animations/Creator Store assets remain separately licensed.

Integration rule: prototype one isolated adapter for a real R15/R6 character, one animation, one facial change, one camera move, one caption cue, and one SFX cue. Do not copy the entire renderer into CutBlox until dependency and asset-rights tests pass.

Staged for isolated validation at `external/adapters/blockrig`, pinned commit `fc34e95149f1aa0188ba1cab161a682e400047ba`.

### `playlikemen/roblox-reels-skill`
URL: https://github.com/playlikemen/roblox-reels-skill

Role: caption/audio/timing/QA specification and selective code source.

Useful audited capabilities: voice-as-clock timing, 2–3 word captions, white text with black outline/shadow, yellow key-word highlights, pop entrance, safe zones, event-based SFX, voice ducking, loudness QA, black/frozen-frame checks, shot planning and reference comparison. License: MIT core; bundled audio requires separate rights review.

Integration rule: make CutBlox-owned caption and audio contracts authoritative. Adapt the caption grouping, highlight, pop, safe-zone, word-timing, mix and QA ideas; do not install its standalone renderer or bundled unlicensed audio.

Staged for selective code review at `external/adapters/roblox-reels-skill`, pinned commit `fd5397d9f4dd28640caabd70c4ccf7bcf8c03047`.

### `bibek0k/Roblox-Shorts-Engine`
URL: https://github.com/bibek0k/Roblox-Shorts-Engine

Role: camera grammar, expressive blocky character patterns, sets, beat schema, and event-driven editing reference.

Useful audited capabilities: blocky character/face/emotion helpers, word/mouth timing, camera push/orbit/whip/tracking recipes, procedural sets, captions, sound cues and frame checks. License is custom source-available with redistribution/sale restrictions; third-party models/textures/voices have separate terms.

Integration rule: adapt ideas and interfaces only after legal review. Do not redistribute its engine, Polyfork files, unresolved textures, or bundled media.

## Selective/reference-only

- `hackerlolord/roblox-shorts-skill-suite`: MIT, useful beat schema, word timing, captions, shots and effects; repository access/maturity and external-kit provenance need validation. Reference or selectively port interfaces only.
- `Harishisonline/rblx-animates-skill`: useful acting, camera, captions, audio and QA guidance; explicitly excludes official Roblox avatars and requires separate asset rights. Do not add as another Blender skill repository.
- `foukae3-spec/roblox-animation-workflow`: useful R6 rig, procedural sets, camera and VSE concepts, but only two unsigned commits and GitHub license is unclear despite README MIT claim. Prototype only after rights clarification.
- `laSenu/roblox-in-this-town` and `29Sandesh/roblox-in-this-town`: MIT documentation/reference for R6 characters, faces, camera, world lighting, captions and QA; no production code/assets. Extract concepts into CutBlox-owned specs.
- `mromidev/claude-animated-shorts`: MIT cinematic camera/timeline/audio/QA patterns; its characters are 2D cards, not Roblox rigs. Adapt only timeline/audio/QA ideas.
- `olatunde85/3d-gen`: MIT core but separate GPLv3 Blender add-on and CMU/media terms; useful only for isolated GLB/retarget tests, not the canonical Roblox renderer.
- `liuyan-wjy/huss-huss-huss-ai-guide`: reference-only README with no license/code/assets; do not copy or depend on it.

## Explicit skips

Do not run several full renderers as competing authorities. CutBlox must have one canonical owner for Roblox assets, one caption contract, one audio/mix contract, and one final render/QA contract. Do not ship any third-party model, texture, music, SFX, motion capture, voice or Creator Store asset without a provenance ledger.

## Quality gates required for the next render

1. Real Roblox-looking R6/R15 cast, not generic cubes.
2. Detailed readable town/gate environment with persistent spatial continuity.
3. Every story event visibly demonstrated: monsters, color theft, walking, brother trapped, gate gap, monster squeeze, latch, gate opening, color return.
4. Purposeful camera grammar: wide/medium/close/OTS/low/top/tracking/whip/impact, with no repeated talking-head framing.
5. Word-timed captions: 1–3 words or 2–3 word chunks, safe-zone placement, active-word highlight, pop timing, and no face/action obstruction.
6. Natural voice measured first; music ducked below narration; event SFX aligned to visible actions.
7. Contact sheet and continuous-video audit against the supplied reference before accepting a render.
8. Final output verification: 1080x1920, 60fps, 20–30 Mbps, H.264/AAC, playable MP4.
