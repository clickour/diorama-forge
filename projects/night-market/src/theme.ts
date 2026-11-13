/**
 * Project theme: the single source of truth for colors, line weights, the camera and the materials.
 * Asset files compose these tokens; they never write raw hex colors or stroke settings.
 *
 * The values are a neutral start (muted materials, one warm accent, a 3/4 view from above lit from
 * the upper left). Make them the project's own (the diorama-style skill says how), keep the structure:
 * PALETTES -> RAMPS -> STROKES -> CONTOUR and CAMERA -> VOLUMES, and SHAPE_STYLES for flat marks.
 */

import { ShapeStyle, StrokeStyle, alpha, lerpColor } from '@core/draw';
import { Camera, type VolumeStyle } from '@core/volume';

/** Named colors. Each material has a lit, a base and a dark step that differ clearly in value. */
export const PALETTES = {
  ink: '#15131a',
  white: '#f4f1ea',
  // Cloth: a muted slate blue. The block-out material of new characters (the first key of VOLUMES).
  clothLit: '#8e9ab0',
  cloth: '#5a647a',
  clothDark: '#30364a',
  // Skin: a warm, desaturated tan.
  skinLit: '#e8c8aa',
  skin: '#b88d6e',
  skinDark: '#6d4c3d',
  // Wood: brown timber, darker than the skin.
  woodLit: '#a27c5a',
  wood: '#6c4f38',
  woodDark: '#3a2a20',
  // Stone: a cool grey for floors, walls and plinths.
  stoneLit: '#b8b4ac',
  stone: '#7e7a72',
  stoneDark: '#45423e',
  // Metal: a blue-grey that shines (highlight in VOLUMES).
  metalLit: '#d0d4dc',
  metal: '#868c98',
  metalDark: '#3f434d',
  // Accent: the one saturated color (a gem, a flame, eyes, a selected slot). Keep it small.
  accentLit: '#ffd889',
  accent: '#eaa13a',
  accentDark: '#94601c',
  // 以下由 studio/gen_theme.py 依共用風格檔產生
  steelBrightLit: '#cac8c2',
  steelBright: '#b1aea6',
  steelBrightDark: '#63625e',
  steelLit: '#b3b1ad',
  steel: '#8f8d86',
  steelDark: '#514f4c',
  steelShadeLit: '#a8a8a4',
  steelShade: '#807e79',
  steelShadeDark: '#484745',
  redLit: '#ce7d7d',
  red: '#b83f3f',
  redDark: '#672425',
  woodRedLit: '#c2957d',
  woodRed: '#a6633f',
  woodRedDark: '#5d3825',
  creamLit: '#fcefd7',
  cream: '#fae8c4',
  creamDark: '#8c826e',
  rubberLit: '#7d7d7d',
  rubber: '#3f3f3f',
  rubberDark: '#252425',
  braisedLit: '#947561',
  braised: '#613516',
  braisedDark: '#371f0e',
  goldLit: '#c0a283',
  gold: '#a27648',
  goldDark: '#5b422a',
  chickenLit: '#ede9dc',
  chicken: '#e5dfcb',
  chickenDark: '#807d72',
  greenLit: '#c8e1b7',
  green: '#add395',
  greenDark: '#617654',
  kelpLit: '#6c816c',
  kelp: '#274527',
  kelpDark: '#172817',
  glassLit: '#ceeae5',
  glass: '#b8e0d9',
  glassDark: '#677d7a',
  bulbLit: '#f9f7ef',
  bulb: '#f6f3e7',
  bulbDark: '#898882',
};

/** Three tones per material: faces and round parts pick one from the light they receive. */
export const RAMPS = {
  cloth: { lit: PALETTES.clothLit, base: PALETTES.cloth, dark: PALETTES.clothDark },
  skin: { lit: PALETTES.skinLit, base: PALETTES.skin, dark: PALETTES.skinDark },
  wood: { lit: PALETTES.woodLit, base: PALETTES.wood, dark: PALETTES.woodDark },
  stone: { lit: PALETTES.stoneLit, base: PALETTES.stone, dark: PALETTES.stoneDark },
  metal: { lit: PALETTES.metalLit, base: PALETTES.metal, dark: PALETTES.metalDark },
  accent: { lit: PALETTES.accentLit, base: PALETTES.accent, dark: PALETTES.accentDark },
  steelBright: { lit: PALETTES.steelBrightLit, base: PALETTES.steelBright, dark: PALETTES.steelBrightDark },
  steel: { lit: PALETTES.steelLit, base: PALETTES.steel, dark: PALETTES.steelDark },
  steelShade: { lit: PALETTES.steelShadeLit, base: PALETTES.steelShade, dark: PALETTES.steelShadeDark },
  red: { lit: PALETTES.redLit, base: PALETTES.red, dark: PALETTES.redDark },
  woodRed: { lit: PALETTES.woodRedLit, base: PALETTES.woodRed, dark: PALETTES.woodRedDark },
  cream: { lit: PALETTES.creamLit, base: PALETTES.cream, dark: PALETTES.creamDark },
  rubber: { lit: PALETTES.rubberLit, base: PALETTES.rubber, dark: PALETTES.rubberDark },
  braised: { lit: PALETTES.braisedLit, base: PALETTES.braised, dark: PALETTES.braisedDark },
  gold: { lit: PALETTES.goldLit, base: PALETTES.gold, dark: PALETTES.goldDark },
  chicken: { lit: PALETTES.chickenLit, base: PALETTES.chicken, dark: PALETTES.chickenDark },
  green: { lit: PALETTES.greenLit, base: PALETTES.green, dark: PALETTES.greenDark },
  kelp: { lit: PALETTES.kelpLit, base: PALETTES.kelp, dark: PALETTES.kelpDark },
  glass: { lit: PALETTES.glassLit, base: PALETTES.glass, dark: PALETTES.glassDark },
  bulb: { lit: PALETTES.bulbLit, base: PALETTES.bulb, dark: PALETTES.bulbDark },
};

/** Line weights in logical px (the export doubles them at scale 2). */
export const STROKES = {
  // Around a flat piece (an effect's shape, a HUD frame).
  outline: new StrokeStyle({ width: 2.2, color: PALETTES.ink, renderer: 'ribbon', join: 'round' }),
  // Inside a piece, and the base of the inner lines of VOLUMES.
  detail: new StrokeStyle({ width: 1.1, color: PALETTES.ink, renderer: 'ribbon', join: 'round' }),
};

/** Glows and soft shadows: the `shadow` of a style, or the color of a contact shadow on the floor. */
export const GLOWS = {
  accent: { color: alpha(PALETTES.accent, 0.85), x: 0, y: 0, blur: 8 },
  ground: alpha(PALETTES.ink, 0.45),
};

/** Flat marks drawn with `@core/draw`: decals on volumes, contact shadows under props. */
export const SHAPE_STYLES = {
  /** Contact shadow on the floor under props (groundShadow shapes). */
  groundShadow: new ShapeStyle({ fill: GLOWS.ground }),
  /** A mark carved into a surface: a dark fill with a pale lip. */
  carve: new ShapeStyle({
    fill: alpha(PALETTES.ink, 0.32),
    stroke: STROKES.detail.with({ color: alpha(PALETTES.white, 0.3), width: 0.6 }),
  }),
};

/**
 * Line hierarchy of every volume asset: one ink contour around each object (heavy, outside) and
 * lines between parts in a darker shade of each material (see VOLUMES), so inner details separate
 * without turning into black wires. Keep the contour heavier than the inner lines.
 */
export const CONTOUR = { width: 1.25, color: PALETTES.ink };

/**
 * The 2.5D view shared by every asset of the project (props, scenery, effects, characters): one
 * tilt, height boost, light and contour make them all match. Place it per asset with
 * `CAMERA.at(origin)`; never create a camera inside an asset.
 */
export const CAMERA = new Camera({ tilt: 48, heightBoost: 1.2, light: { azimuth: 140, elevation: 45, ambient: 0.35 }, contour: CONTOUR });

/** Line between parts: a darker shade of the material itself (selective outline), thinner than the contour. */
const inner = (ramp: { dark: string }, width = 0.9) => STROKES.detail.with({ color: lerpColor(ramp.dark, PALETTES.ink, 0.6), width });
/** Thin line at the creases of faceted solids. */
const edge = STROKES.detail.with({ color: alpha(PALETTES.ink, 0.45), width: 0.8 });

/**
 * Materials of volume assets: a ramp, the inner line, the crease edge and optional form shading
 * (`form`: `highlight: false` for matte cloth, a stronger highlight for metal). See the quality bar
 * of the diorama-volume skill. Add a material by adding a key here (every entry is checked against
 * VolumeStyle); never a second VOLUMES-like export.
 */
export const VOLUMES = {
  // Matte cloth: no highlight, a wider core shadow.
  cloth: { ramp: RAMPS.cloth, stroke: inner(RAMPS.cloth, 1), edge, form: { highlight: false, core: { ratio: 0.36, min: 1.2, max: 4 } } },
  skin: { ramp: RAMPS.skin, stroke: inner(RAMPS.skin, 0.8), edge },
  wood: { ramp: RAMPS.wood, stroke: inner(RAMPS.wood, 1), edge },
  stone: { ramp: RAMPS.stone, stroke: inner(RAMPS.stone, 1), edge },
  metal: { ramp: RAMPS.metal, stroke: inner(RAMPS.metal), edge: inner(RAMPS.metal, 0.6), form: { highlight: { ratio: 0.2, min: 0.6, max: 1.6 } } },
  // The accent as a material: a gem, a flame, a status light, a selected slot. Glows take GLOWS.accent as their shadow.
  accent: { ramp: RAMPS.accent, stroke: inner(RAMPS.accent, 0.8), edge: inner(RAMPS.accent, 0.6), form: { highlight: { ratio: 0.2, min: 0.6, max: 1.6 } } },
  steelBright: { ramp: RAMPS.steelBright, stroke: inner(RAMPS.steelBright, 0.9), edge },
  steel: { ramp: RAMPS.steel, stroke: inner(RAMPS.steel, 0.9), edge },
  steelShade: { ramp: RAMPS.steelShade, stroke: inner(RAMPS.steelShade, 0.9), edge },
  red: { ramp: RAMPS.red, stroke: inner(RAMPS.red, 0.9), edge },
  woodRed: { ramp: RAMPS.woodRed, stroke: inner(RAMPS.woodRed, 0.9), edge },
  cream: { ramp: RAMPS.cream, stroke: inner(RAMPS.cream, 0.9), edge },
  rubber: { ramp: RAMPS.rubber, stroke: inner(RAMPS.rubber, 0.9), edge },
  braised: { ramp: RAMPS.braised, stroke: inner(RAMPS.braised, 0.9), edge },
  gold: { ramp: RAMPS.gold, stroke: inner(RAMPS.gold, 0.9), edge },
  chicken: { ramp: RAMPS.chicken, stroke: inner(RAMPS.chicken, 0.9), edge },
  green: { ramp: RAMPS.green, stroke: inner(RAMPS.green, 0.9), edge },
  kelp: { ramp: RAMPS.kelp, stroke: inner(RAMPS.kelp, 0.9), edge },
  glass: { ramp: RAMPS.glass, stroke: inner(RAMPS.glass, 0.9), edge },
  bulb: { ramp: RAMPS.bulb, stroke: inner(RAMPS.bulb, 0.9), edge },
} satisfies Record<string, VolumeStyle>;
