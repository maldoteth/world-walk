import type * as THREE from "three";
import type { CityView, PaintName, Way } from "opencities/engine";
import type { Skin } from "opencities/engine/explore/streets.ts";
import type { buildLight } from "opencities/engine/light.ts";

/** What scripts/hooks.mjs adds to a city, so other people can be drawn in it. */
export type Stage = { scene: THREE.Scene; camera: THREE.PerspectiveCamera; renderer: THREE.WebGLRenderer; light: ReturnType<typeof buildLight>["uniforms"]; /** How high the map's zero is above the sea. */ low: number; ground: (x: number, z: number) => number; /** What a surface on the ground needs to share the city's light, shadows and weather. */ skin: Skin };
export const stageOf = (view: CityView) => (view as unknown as { stage: Stage }).stage;
export type Walker = NonNullable<Awaited<ReturnType<CityView["explore"]>>>;
export type { PaintName, Way };
export const FOLDER = "/avatars", CAR = "/drive/car.bin", BASE = "/places";
export const LOOKS = ["a", "b", "c", "d", "e", "f", "g", "h"];
