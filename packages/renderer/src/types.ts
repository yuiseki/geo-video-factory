import type { CityReveal } from './page/city-timeline.js';
export type LngLat = [number, number];
export type EaseKind = 'linear' | 'smooth' | 'in' | 'out' | 'inOut';
export type CameraPathKind = 'linear' | 'fly';
export type TimeWindow = [number, number];

export interface CameraPose {
  center: LngLat;
  zoom: number;
  pitch?: number;
  bearing?: number;
}

export interface CameraKey extends CameraPose {
  t: number;
}

export type TtsEngine = 'voicevox' | 'openjtalk' | 'aquestalk';

export interface VoiceConfig {
  speaker?: number;
  engine?: TtsEngine;
  voice?: string;
  name?: string;
  speed?: number;
  pitch?: number;
  halfTone?: number;
  intonation?: number;
  volume?: number;
  htsvoice?: string;
  credit?: string;
  color?: string;
}

export interface OpenJTalkConfig {
  bin?: string;
  dic?: string;
  voice?: string;
}

export interface AquesTalkConfig {
  appDir?: string;
  python?: string;
}

export interface TtsConfig {
  engine?: TtsEngine;
  url?: string;
  openjtalk?: OpenJTalkConfig;
  aquestalk?: AquesTalkConfig;
  speed?: number;
  padStart?: number;
  pause?: number;
  padEnd?: number;
  wrap?: number;
  draftCps?: number;
}

export interface ReactionCharacter {
  sprites: string;
  seed?: string;
}

export interface ReactionConfig {
  characters?: Record<string, ReactionCharacter>;
  order?: string[];
  height?: number;
  side?: 'left' | 'right';
  margin?: number;
  bottom?: number;
}

export interface ReactionSegment {
  t0: number;
  t1: number;
  speaker: string;
  face: string;
  react: string;
  env: number[];
}

export interface LineSpec {
  voice?: string;
  text: string;
  /** Earliest start, in seconds into the shot: the line waits for the motion it talks about. */
  at?: number;
  speech?: string;
  face?: string;
  react?: string;
}

export interface BaseOverlay {
  type: 'base';
  layer: string;
  saturation?: number;
  show?: TimeWindow;
  fade?: number;
}

export interface ImageOverlay {
  type: 'image';
  src: string;
  bbox: [number, number, number, number];
  maxzoom?: number;
  credit?: string;
  show?: TimeWindow;
  fade?: number;
}

export interface LineOverlay {
  type: 'line';
  coords: LngLat[];
  color?: string;
  width?: number;
  draw?: TimeWindow;
  show?: TimeWindow;
  fade?: number;
}

export interface PolygonOverlay {
  type: 'polygon';
  coords: LngLat[];
  fill?: string;
  fillOpacity?: number;
  outline?: string;
  width?: number;
  show?: TimeWindow;
  fade?: number;
}

export interface LabelOverlay {
  type: 'label';
  text: string;
  /** Screen offset in 1920px design coordinates, applied after projecting `at`. */
  offset?: [number, number];
  /** Draw a leader from the projected location to the offset label. */
  leader?: boolean;
  at?: LngLat;
  screen?: [number, number];
  style?: string;
  color?: string;
  dot?: boolean;
  /** 'none': no entrance animation (an overlay carried over from the previous cut). Default 'pop'. */
  enter?: 'pop' | 'none';
  show?: TimeWindow;
  fade?: number;
}

export interface CounterOverlay {
  type: 'counter';
  value: number | string;
  from?: number;
  decimals?: number;
  grouping?: boolean;
  countUp?: TimeWindow;
  countEase?: 'linear' | 'out';
  /** Show the number as rolling odometer wheels while it counts. */
  roll?: boolean;
  caption?: string;
  prefix?: string;
  unit?: string;
  scale?: number;
  screen?: [number, number];
  show?: TimeWindow;
  fade?: number;
}

export interface ChapterOverlay {
  type: 'chapter';
  kicker?: string;
  text: string;
  show?: TimeWindow;
  fade?: number;
}

export interface NoteOverlay {
  type: 'note';
  text: string;
  show?: TimeWindow;
  fade?: number;
}

export interface QuoteOverlay {
  type: 'quote';
  text: string;
  source?: string;
  date?: string;
  marks?: boolean;
  cps?: number;
  width?: number;
  screen?: [number, number];
  show?: TimeWindow;
  fade?: number;
}

export interface PhotoMarkerOverlay {
  type: 'photo_marker';
  src: string;
  at: LngLat;
  caption?: string;
  credit?: string;
  screen?: [number, number];
  width?: number;
  height?: number;
  targetLabel?: string;
  cameraAt?: LngLat;
  cameraLabel?: string;
  cameraLabelAnchor?: 'start' | 'end';
  cameraLabelOffset?: [number, number];
  bridgeAt?: LngLat;
  bridgeLabel?: string;
  show?: TimeWindow;
  fade?: number;
}

export interface PanelOverlay {
  type: 'panel';
  src: string;
  caption?: string;
  credit?: string;
  screen?: [number, number];
  width?: number;
  height?: number;
  fullscreen?: boolean;
  expand?: TimeWindow;
  collapse?: TimeWindow;
  motion?: 'still' | 'in' | 'out' | 'up' | 'down';
  show?: TimeWindow;
  fade?: number;
}

export interface ChartOverlay {
  type: 'chart';
  points: [string, number][];
  width?: number;
  height?: number;
  ymin?: number;
  ymax?: number;
  decimals?: number;
  unit?: string;
  yticks?: number[];
  xlabels?: [string, number][];
  labels?: number[];
  drawSec?: number;
  caption?: string;
  credit?: string;
  screen?: [number, number];
  show?: TimeWindow;
  fade?: number;
}

export interface StickerOverlay {
  type: 'sticker';
  src: string;
  credit?: string;
  screen?: [number, number];
  width?: number;
  /** 'none': no entrance animation (an overlay carried over from the previous cut). Default 'pop'. */
  enter?: 'pop' | 'none';
  show?: TimeWindow;
  fade?: number;
}

export interface SubtitleOverlay {
  type: 'subtitle';
  text: string;
  color?: string;
  show?: TimeWindow;
  fade?: number;
}

export interface ReactionOverlay {
  type: 'reaction';
  segs: ReactionSegment[];
  show?: TimeWindow;
  fade?: number;
}

export interface ChoroplethLegend {
  title?: string;
  unit?: string;
  labels?: string[];
  position?: 'top-left' | 'top-right' | 'bottom-left' | 'bottom-right';
  showNoData?: boolean;
  noDataLabel?: string;
  valueDivisor?: number;
}

export interface ChoroplethFocus {
  property?: string;
  values: (string | number)[];
  window?: TimeWindow;
  dimOpacity?: number;
}

export interface ChoroplethOverlay {
  type: 'choropleth';
  src?: string;
  data?: unknown;
  property: string;
  breaks: number[];
  colors: string[];
  scale?: 'step' | 'linear';
  noDataColor?: string;
  opacity?: number;
  outline?: string;
  outlineWidth?: number;
  extrude?: boolean;
  heightProperty?: string;
  heightScale?: number;
  heightBase?: number;
  rise?: TimeWindow;
  focus?: ChoroplethFocus;
  legend?: boolean | ChoroplethLegend;
  labelProperty?: string;
  labelFontSize?: number;
  labelMaxFontSize?: number;
  credit?: string;
  show?: TimeWindow;
  fade?: number;
}

export interface HeatmapOverlay {
  type: 'heatmap';
  src?: string;
  data?: unknown;
  weightProperty?: string;
  radius?: number;
  intensity?: number;
  colors?: [number, string][];
  opacity?: number;
  credit?: string;
  show?: TimeWindow;
  fade?: number;
}

export interface BarsOverlay {
  type: 'bars';
  labels: string[];
  /** One row per step: the bars grow to the first row, then move (length and rank) to each next row. */
  values: number[][];
  /** Seconds after the overlay opens when the move to row i + 1 begins. */
  steps?: number[];
  stepSec?: number;
  /** Scale each row to its own maximum (rows in different units). */
  normalize?: boolean;
  /** Rank the bars by value, largest at the top. Default true. */
  sort?: boolean;
  /** Indices drawn in the accent colour. */
  highlight?: number[];
  /** Per-bar fill (chain colours, say); the accent still wins for highlighted bars. */
  colors?: string[];
  /** true: every label reads ？; or the indices to hide. */
  mask?: boolean | number[];
  /** A caption per row, swapped as the bars move. */
  stepCaptions?: string[];
  showValues?: boolean;
  decimals?: number;
  unit?: string;
  caption?: string;
  credit?: string;
  width?: number;
  height?: number;
  screen?: [number, number];
  show?: TimeWindow;
  fade?: number;
}

export interface ScatterOverlay {
  type: 'scatter';
  points: [number, number][];
  log?: boolean;
  xmin?: number;
  xmax?: number;
  ymin?: number;
  ymax?: number;
  xlabel?: string;
  ylabel?: string;
  xticks?: [number, string][];
  yticks?: [number, string][];
  /** Draw y = x once the points have landed. */
  diagonal?: boolean;
  diagonalLabel?: string;
  /** Indices ringed in the accent colour from highlightAt seconds. */
  highlight?: number[];
  highlightAt?: number;
  /** Seconds over which the points drop in, left to right. */
  dropSec?: number;
  pointR?: number;
  caption?: string;
  credit?: string;
  width?: number;
  height?: number;
  screen?: [number, number];
  show?: TimeWindow;
  fade?: number;
}

export type Overlay =
  | BaseOverlay
  | ImageOverlay
  | LineOverlay
  | PolygonOverlay
  | ChoroplethOverlay
  | HeatmapOverlay
  | LabelOverlay
  | CounterOverlay
  | ChapterOverlay
  | NoteOverlay
  | QuoteOverlay
  | PhotoMarkerOverlay
  | PanelOverlay
  | ChartOverlay
  | BarsOverlay
  | ScatterOverlay
  | StickerOverlay
  | SubtitleOverlay
  | ReactionOverlay;

/** A camera placed at an eye: position, altitude above sea level in metres, and the direction it looks. */
export interface EyeCamera {
  at: [number, number];
  altitude: number;
  bearing: number;
  /** 90 looks level, below 90 down. */
  pitch: number;
}

export interface Shot {
  duration?: number;
  /** A still camera at an eye, instead of from/to/keys. */
  eye?: EyeCamera;
  from?: CameraPose;
  to?: CameraPose;
  keys?: CameraKey[];
  ease?: EaseKind;
  path?: CameraPathKind;
  curve?: number;
  tint?: number;
  subtitles?: boolean;
  lines?: LineSpec[];
  overlays?: Overlay[];
  digest?: boolean;
  transition?: boolean;
  /** A shader transition from the end of the previous shot into this one (src/vfx-in.ts). */
  vfxIn?: VfxIn;
}

/**
 * Stateless presets of @vfx-js/transitions, in kebab case (src/vfx-in.ts VFX_IN_PRESETS), and `circle`: the new shot
 * opens in a circle that grows from a place on the map (params.at, [lng, lat]; the middle of the screen without it).
 */
export type VfxInPreset =
  | 'crossfade' | 'crosszoom' | 'distort-fade' | 'glitch' | 'glitch-slide' | 'lens-distortion' | 'pixel-scan'
  | 'pixel-stretch' | 'slit-scan' | 'swipe' | 'tile' | 'zoom' | 'zoom-blur' | 'circle';

export interface VfxIn {
  type: VfxInPreset;
  /** Seconds from the start of the shot; defaults to 0.8. */
  duration?: number;
  /** The preset's own parameters, e.g. { "shape": "hex", "count": 14 } for tile. */
  params?: Record<string, unknown>;
  ease?: 'smoothstep' | 'linear';
}

export interface BgmConfig {
  src: string;
  volume?: number;
}

export interface PlateauFacadeTextures {
  /** Upper-floor / curtain-wall facade texture (tiled in meters). */
  glass?: string;
  /** Ground-floor / shutter storefront texture (tiled in meters). */
  shutter?: string;
  /** Optional 3x2 building-facade atlas texture selected per building ID. */
  atlas?: string;
  /** Optional mapping from building ID (e.g. "bldg_...") to atlas cell index (0..5). */
  idVariants?: Record<string, number>;
  /** Blend factor onto building walls: 0..1 (defaults to 1 when provided). */
  wallMix?: number;
  /** World-space tile size in meters [width, height]. Defaults to [14, 14]. */
  tileMeters?: [number, number];
  /** Ground-floor base elevation in local Z meters. Defaults to 0. */
  groundZ?: number;
  /** Ground-floor shutter band height in meters. Defaults to 4.5. */
  shutterHeight?: number;
}

export interface BillboardConfig {
  /** Image path (project-root-relative or URL) for the cropped billboard/sign. */
  src: string;
  /** [lng, lat] of the billboard center on the building facade. */
  center: LngLat;
  /** Altitude of the billboard center in local Z meters (matching heightOffset). */
  altitudeM: number;
  /** Width of the billboard in meters. */
  widthM: number;
  /** Height of the billboard in meters. */
  heightM: number;
  /** Facing azimuth in degrees clockwise from north (0 = N, 90 = E, 180 = S, 270 = W). */
  bearing: number;
  /** Emissive night glow brightness multiplier (defaults to 1.0). */
  glow?: number;
}

export interface GroundPlaneConfig {
  /** Image path for high-res flat ground texture rendered in Three.js with anisotropic filtering. */
  src: string;
  /** [west, south, east, north] in WGS84 degrees. */
  bbox: [number, number, number, number];
  /** Local Z altitude in meters (defaults to 0.05). */
  altitudeM?: number;
  /** Brightness multiplier (defaults to 1.0). */
  brightness?: number;
}

export interface StreetPropConfig {
  kind: 'lamp' | 'signal' | 'arch' | 'wash' | 'kiosk';
  center: LngLat;
  altitudeM?: number;
  heightM?: number;
  widthM?: number;
  bearing?: number;
  color?: string;
}

export interface PlateauBuildingsConfig {
  /** URL or project-root-relative path to a geo-video-factory.plateau-3d/1 manifest. */
  manifest: string;
  /** Height offset applied to source ECEF buildings, in meters. Defaults to 0. */
  heightOffset?: number;
  /** Deterministic worker count for loading model assets. Defaults to 3. */
  workers?: number;
  /** Recolor buildings with the orthophoto palette. Defaults to true. The facade pattern is always applied. */
  appearance?: boolean;
  /**
   * Where the manifest's aerial roof photo goes: 'untextured' (default) only on buildings PLATEAU ships
   * without a texture; 'all' also on the upward faces of photo-textured ones (pale, coarse PLATEAU roofs).
   */
  roofPhoto?: 'untextured' | 'all';
  /** A sharper aerial photo (project-root path) of part of the area, [west, south, east, north]; the manifest's elsewhere. */
  roofPhotoNear?: { image: string; bbox: [number, number, number, number] };
  /** With roofPhoto 'all': photo-textured roofs above this height (scene metres) keep the PLATEAU photo. */
  roofPhotoMaxZ?: number;
  /** Optional ComfyUI/custom tileable facade textures mapped onto building walls in meters. */
  facadeTextures?: PlateauFacadeTextures;
  /** Optional 3D emissive billboard/sign planes placed on building facades. */
  billboards?: BillboardConfig[];
  /** Optional flat Three.js ground plane (avoids MapLibre raster oblique distortion & night desaturation). */
  groundPlane?: GroundPlaneConfig;
  /** Optional 3D street furniture (lamps, traffic signals, street arches) for human scale. */
  streetProps?: StreetPropConfig[];
  /** Buildings rise out of the ground in a wave from a point (city-proxy tiles). */
  reveal?: CityReveal;
  /** [seconds, 0..1] keys: 0 day, 0.5 dusk, 1 night with lit windows. */
  night?: [number, number][];
  /**
   * Draw these tiles through the ground (page/xray.ts), for models under it: true (opacity 0.7) or { opacity }.
   * Their heights scale with the exaggeration vertex by vertex, so depths stay true to the raised ground. Put the entry last.
   */
  xray?: boolean | { opacity?: number };
  /** Building opacity (0..1) or [seconds, 0..1] keyframes. Defaults to 1 (opaque). */
  opacity?: number | [number, number][];
  /** Single buildings by id made see-through, tinted or hidden over time (page/building-focus.ts). */
  focus?: { ids: string[]; opacity?: number | [number, number][]; color?: string; glow?: [number, number][]; rise?: [number, number][] }[];
  /** Faint edge lines on the buildings: colour (default white), opacity (default 0.35), crease angle in degrees (default 30). */
  outline?: { color?: string; opacity?: number; angle?: number };
  /** [foot metres above sea level, 0..1] keys: buildings standing lower stay denser (multiplies opacity). */
  opacityByFoot?: [number, number][];
  /**
   * Buildings grow and wither by a level: [seconds, metres above sea level] keys; a building stands when its foot is
   * below the level, over width metres (default 4). Raise the level from the valley floor to fill the valley.
   */
  grow?: { level: [number, number][]; width?: number };
}

/** Elevation tint drawn on the ground from the DEM (MapLibre color-relief), under the hillshade. */
export interface ColorRelief {
  /** [metres, CSS colour] stops in rising elevation; colours are interpolated between them. */
  stops: [number, string][];
  /** Opacity (0..1) or [seconds, 0..1] keyframes. Defaults to 1. */
  opacity?: number | [number, number][];
}

export interface ShotSpec {
  width?: number;
  /** Reserved map margins in 1920px design coordinates, for example the subtitle band. */
  cameraPadding?: { top?: number; right?: number; bottom?: number; left?: number };
  height?: number;
  fps?: number;
  /** Vertical field of view in degrees (MapLibre default is ~36.87). */
  fov?: number;
  /** Draw terrain and buildings out to this many metres from the camera (MapLibre stops near its own flat horizon). */
  drawDistanceM?: number;
  /** Lower the terrain by the earth's curvature as seen from `origin` [lng, lat] (refraction k, default 0.13). */
  earthCurvature?: { origin: [number, number]; k?: number };
  /** Largest camera pitch in degrees (MapLibre allows up to 180); 85 by default. */
  maxPitch?: number;
  /** Tiles of every source no coarser than this zoom however far (src/earth.ts floorTileZoom). The terrain mesh's own
   * tiles ignore it (MapLibre 6 picks them with its default rule, z8 at 100 km from an eye 10 m up): it sharpens the
   * DEM and photo textures, not the mesh. */
  demTileZoomFloor?: number;
  /** Resample the terrain around this eye so that great-circle bearings and distances from it are drawn true
   * (MapLibre's straight lines are rhumb lines; src/earth.ts eyeCentredSource). Synthetic and gsidem terrain. */
  eyeCentred?: { origin: [number, number] };
  /** Vertices per side of MapLibre's terrain tile mesh (an internal value, 128 by default; at most 250). */
  terrainMeshSize?: number;
  /** Made-up peaks drawn by `dem: 'synthetic'`, to check what the renderer draws against geometry. */
  syntheticPeaks?: { at: [number, number]; height: number; radiusM: number; shape?: 'cone' | 'mesa' }[];
  projection?: 'mercator' | 'globe' | 'vertical-perspective' | { type: string };
  base?: string;
  dem?: 'gsi' | 'mapterhorn' | string;
  /** Terrain exaggeration, or [seconds, value] keys to raise and lower the terrain during the video. */
  exaggeration?: number | [number, number][];
  hillshade?: number | false;
  colorRelief?: ColorRelief;
  world?: string | false;
  worldFade?: [number, number];
  background?: string;
  saturation?: number;
  contrast?: number;
  sky?: Record<string, unknown>;
  osmLabels?: boolean;
  /** One manifest, or several (each with its own origin, reveal and roof photo) in one render. */
  plateauBuildings?: PlateauBuildingsConfig | PlateauBuildingsConfig[];
  /** Set by the renderer (--layer): 'map' without decorations, 'overlay' decorations only. */
  layer?: 'all' | 'map' | 'overlay';
  /** Set by the renderer when --size differs from the designed width, to keep the framing. */
  zoomOffset?: number;
  credits?: string[];
  /** Credits as one thin line along the bottom edge instead of a block in the bottom-right corner. */
  creditBar?: boolean;
  voices?: Record<string, VoiceConfig>;
  tts?: TtsConfig;
  reaction?: ReactionConfig;
  bgm?: BgmConfig;
  subtitles?: boolean;
  shots: Shot[];
}

export interface DemConfig {
  tiles: string[];
  maxzoom: number;
  tileSize: number;
  credit: string;
}

export interface DemSourceSpec {
  source: {
    type: 'raster-dem';
    tiles: string[];
    tileSize: number;
    maxzoom: number;
    encoding: 'terrarium';
  };
  credit: string;
}
