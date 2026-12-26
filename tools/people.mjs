// Turns Microsoft Rocketbox people (MIT) into the files the walker loads: one .glb per person, and the idle, run and jump movements they share.
//   node tools/people.mjs <microsoft-rocketbox folder> <output folder>
import fs from "node:fs";
import path from "node:path";
import * as THREE from "three";
import { FBXLoader } from "three/examples/jsm/loaders/FBXLoader.js";
import { Document, NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS, EXTTextureWebP } from "@gltf-transform/extensions";
import { prune, weld } from "@gltf-transform/functions";
import sharp from "sharp";

const [root, out] = process.argv.slice(2);
if (!root || !out) throw new Error("Say where microsoft-rocketbox is, and where to write.");
const PEOPLE = { a: "Adults/Male_Adult_16", b: "Adults/Female_Party_01", c: "Professions/Sports_Male_04", d: "Professions/Pilot_Female_01", e: "Adults/Male_Adult_18", f: "Professions/Construction_Female_01", g: "Adults/Male_Adult_20", h: "Adults/Female_Party_02" };
const ANIMATIONS = "Assets/Animations", HIPS = 0.895, PICTURE = 1024;
// The loader looks for pictures through the page, which isn't there.
globalThis.window = globalThis;
globalThis.document = { createElementNS: () => ({ addEventListener() {}, removeEventListener() {}, set src(_) {} }) };

const MAIN = { Bip01: "Hips", Bip01_Spine: "Spine", Bip01_Spine1: "Spine1", Bip01_Spine2: "Spine01", Bip01_Neck: "Neck", Bip01_Head: "Head" };
for (const [s, side] of [["L", "Left"], ["R", "Right"]]) for (const [bone, name] of [["Clavicle", "Shoulder"], ["UpperArm", "Arm"], ["Forearm", "ForeArm"], ["Hand", "Hand"], ["Thigh", "UpLeg"], ["Calf", "Leg"], ["Foot", "Foot"], ["Toe0", "ToeBase"]]) MAIN[`Bip01_${s}_${bone}`] = side + name;
const nameOf = (bone) => MAIN[bone] ?? bone.replace("Bip01_", "");
/** Bones that a movement turns. Faces stay as they are. */
const moves = (bone) => bone in MAIN || /^Bip01_(Pelvis|[LR]_Finger\d+)$/.test(bone);

function fbx(file) {
  const b = fs.readFileSync(path.join(root, file));
  const warn = console.warn;
  console.warn = () => {};
  const made = new FBXLoader().parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), "");
  console.warn = warn;
  made.updateMatrixWorld(true);
  return made;
}
/** An uncompressed .tga picture. */
function tga(file) {
  const b = fs.readFileSync(file), width = b.readUInt16LE(12), height = b.readUInt16LE(14), n = b[16] / 8, from = 18 + b[0], top = b[17] & 0x20;
  if (b[2] !== 2 || (n !== 3 && n !== 4)) throw new Error(`${file} is packed in a way this doesn't read.`);
  const data = Buffer.allocUnsafe(width * height * n);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const i = from + ((top ? y : height - 1 - y) * width + x) * n, o = (y * width + x) * n;
    data[o] = b[i + 2]; data[o + 1] = b[i + 1]; data[o + 2] = b[i];
    if (n === 4) data[o + 3] = b[i + 3];
  }
  return sharp(data, { raw: { width, height, channels: n } });
}
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);

async function person(id, where) {
  const made = fbx(`Assets/Avatars/${where}/Export/${path.basename(where)}.fbx`), textures = path.join(root, "Assets/Avatars", where, "Textures");
  let skin;
  made.traverse((o) => { if (o.isSkinnedMesh && (!skin || o.geometry.attributes.position.count > skin.geometry.attributes.position.count)) skin = o; });
  // Everyone's hips are as high as in the movements, so everyone's feet reach the ground.
  const hips = made.getObjectByName("Bip01"), size = HIPS / hips.getWorldPosition(new THREE.Vector3()).y;
  const doc = new Document(), buffer = doc.createBuffer(), scene = doc.createScene(), nodes = new Map(), skeleton = doc.createSkin();
  const tree = (o, parent) => {
    const node = doc.createNode(nameOf(o.name)).setTranslation(o.position.clone().multiplyScalar(size).toArray()).setRotation(o.quaternion.toArray());
    nodes.set(o, node);
    if (parent) parent.addChild(node); else scene.addChild(node);
    for (const c of o.children) if (c.isBone) tree(c, node);
  };
  tree(hips, null);
  const binds = [];
  for (const [i, bone] of skin.skeleton.bones.entries()) {
    if (!nodes.has(bone)) throw new Error(`${where} has a bone, ${bone.name}, outside its body.`);
    skeleton.addJoint(nodes.get(bone));
    const m = skin.skeleton.boneInverses[i].clone();
    m.elements[12] *= size; m.elements[13] *= size; m.elements[14] *= size;
    binds.push(...m.elements);
  }
  skeleton.setInverseBindMatrices(doc.createAccessor().setType("MAT4").setArray(new Float32Array(binds)).setBuffer(buffer)).setSkeleton(nodes.get(hips));
  const { position, normal, uv, skinIndex, skinWeight } = skin.geometry.attributes, mesh = doc.createMesh("Body"), materials = [].concat(skin.material);
  doc.createExtension(EXTTextureWebP).setRequired(true);
  const turn = new THREE.Matrix3().getNormalMatrix(skin.bindMatrix), v = new THREE.Vector3();
  for (const [index, material] of materials.entries()) {
    const picks = skin.geometry.groups.filter((g) => g.materialIndex === index).flatMap((g) => Array.from({ length: g.count }, (_, i) => g.start + i));
    if (!picks.length) continue;
    const file = fs.readdirSync(textures).find((f) => f.toLowerCase() === `${material.name}_color.tga`.toLowerCase());
    if (!file) throw new Error(`${where} has no picture for ${material.name}.`);
    const picture = await tga(path.join(textures, file)).resize(PICTURE, PICTURE, { fit: "fill" }).webp({ quality: 84 }).toBuffer();
    const accessor = (type, Kind, values) => doc.createAccessor().setType(type).setArray(new Kind(values)).setBuffer(buffer);
    const weights = picks.flatMap((i) => { const w = [0, 1, 2, 3].map((k) => skinWeight.getComponent(i, k)), all = w[0] + w[1] + w[2] + w[3]; return w.map((x) => x / all); });
    // Strands of hair are cut out of flat pieces.
    const cut = /opacity/i.test(material.name);
    mesh.addPrimitive(doc.createPrimitive()
      .setAttribute("POSITION", accessor("VEC3", Float32Array, picks.flatMap((i) => v.fromBufferAttribute(position, i).applyMatrix4(skin.bindMatrix).multiplyScalar(size).toArray())))
      .setAttribute("NORMAL", accessor("VEC3", Float32Array, picks.flatMap((i) => v.fromBufferAttribute(normal, i).applyMatrix3(turn).normalize().toArray())))
      .setAttribute("TEXCOORD_0", accessor("VEC2", Float32Array, picks.flatMap((i) => [uv.getX(i), 1 - uv.getY(i)])))
      .setAttribute("JOINTS_0", accessor("VEC4", Uint8Array, picks.flatMap((i) => [0, 1, 2, 3].map((k) => (skinWeight.getComponent(i, k) > 0 ? skinIndex.getComponent(i, k) : 0)))))
      .setAttribute("WEIGHTS_0", accessor("VEC4", Float32Array, weights))
      .setMaterial(doc.createMaterial(material.name.replace(/^\w\d+_/, "")).setMetallicFactor(0).setRoughnessFactor(1).setAlphaMode(cut ? "MASK" : "OPAQUE").setAlphaCutoff(0.35).setDoubleSided(cut).setBaseColorTexture(doc.createTexture().setImage(new Uint8Array(picture)).setMimeType("image/webp"))));
  }
  scene.addChild(doc.createNode("Body").setMesh(mesh).setSkin(skeleton));
  await doc.transform(weld(), prune({ keepLeaves: true }));
  await io.write(path.join(out, `${id}.glb`), doc);
  return made;
}

/** Writes one movement: how each bone turns over time, and where the hips are. */
async function clip(name, bones, times, turns, hips) {
  const doc = new Document(), buffer = doc.createBuffer(), scene = doc.createScene(), made = doc.createAnimation(name), nodes = new Map();
  const at = doc.createAccessor().setType("SCALAR").setArray(new Float32Array(times)).setBuffer(buffer);
  const track = (bone, way, type, values) => {
    if (!nodes.has(bone)) { const n = doc.createNode(nameOf(bone)); nodes.set(bone, n); scene.addChild(n); }
    const sampler = doc.createAnimationSampler().setInput(at).setOutput(doc.createAccessor().setType(type).setArray(new Float32Array(values)).setBuffer(buffer));
    made.addSampler(sampler).addChannel(doc.createAnimationChannel().setTargetNode(nodes.get(bone)).setTargetPath(way).setSampler(sampler));
  };
  for (const b of bones) track(b, "rotation", "VEC4", turns[b]);
  track("Bip01", "translation", "VEC3", hips);
  await io.write(path.join(out, "clips", `${name}.glb`), doc);
}
/** A recorded movement on its own skeleton, read once per frame. */
function recorded(file, still) {
  const made = fbx(`${ANIMATIONS}/${file}.max.fbx`), take = made.animations[0], mixer = new THREE.AnimationMixer(made), frames = Math.round(take.duration * 30), bones = [], turns = {}, hips = [], times = [];
  made.traverse((o) => { if (o.isBone && moves(o.name)) bones.push(o); });
  mixer.clipAction(take).play();
  for (const b of bones) turns[b.name] = [];
  const top = made.getObjectByName("Bip01"), last = new Map(), was = top.position.clone();
  for (let f = 0; f <= frames; f++) {
    // The end is just before the start of the next round, because the mixer goes back to the start exactly there.
    mixer.setTime(Math.min(f / 30, take.duration - 1e-4));
    times.push(f / 30);
    for (const b of bones) { const q = b.quaternion.clone(), p = last.get(b); if (p && p.dot(q) < 0) q.set(-q.x, -q.y, -q.z, -q.w); last.set(b, q); turns[b.name].push(...q.toArray()); }
    // Nobody drifts: the walker decides where they are.
    hips.push((still ? was.x : top.position.x) * 0.01, top.position.y * 0.01, (still ? was.z : top.position.z) * 0.01);
  }
  return { bones: bones.map((b) => b.name), times, turns, hips };
}

/** A jump, posed by hand on a body that starts and ends in the idle stance. The walker reads it by time: off the ground at 0.53, tucked at 0.83, feet down at 1.1 and standing at 1.85. */
function jump(body, idle) {
  const get = (n) => body.getObjectByName(n), top = get("Bip01");
  const settle = () => { idle.bones.forEach((b) => { const o = get(b); o?.quaternion.fromArray(idle.turns[b], 0); }); top.position.fromArray(idle.hips).multiplyScalar(100); body.updateMatrixWorld(true); };
  const world = (n) => get(n).getWorldPosition(new THREE.Vector3());
  const tilt = (n, x) => { const o = get(n), over = o.parent.getWorldQuaternion(new THREE.Quaternion()); o.quaternion.premultiply(over).premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), x)).premultiply(over.invert()); body.updateMatrixWorld(true); };
  const aim = (from, to, x, y, z) => {
    const o = get(from), now = world(to).sub(world(from)).normalize(), over = o.parent.getWorldQuaternion(new THREE.Quaternion());
    o.quaternion.premultiply(over).premultiply(new THREE.Quaternion().setFromUnitVectors(now, new THREE.Vector3(x, y, z).normalize())).premultiply(over.invert());
    body.updateMatrixWorld(true);
  };
  settle();
  const sole = Math.min(world("Bip01_L_Foot").y, world("Bip01_R_Foot").y);
  // `lean` bends the body forward, `thigh` and `shin` swing the legs forward and back, `arms` swings them forward, and `out` lifts them to the sides.
  const KEYS = [
    [0, null], [0.32, { lean: 0.55, thigh: 1.0, shin: -0.6, arms: -0.7, out: 0.2, elbow: 0.5, ground: true }], [0.53, { lean: 0.06, thigh: 0.05, shin: -0.15, arms: 1.5, out: 0.35, elbow: 0.5, toes: true, high: 0.9 }],
    [0.83, { lean: 0.22, thigh: 1.15, shin: -0.75, arms: 0.55, out: 0.75, elbow: 0.8, high: 0.9, split: 0.3 }], [1.1, { lean: 0.12, thigh: 0.35, shin: -0.3, arms: 0.35, out: 0.7, elbow: 0.5, ground: true }],
    [1.28, { lean: 0.5, thigh: 0.95, shin: -0.6, arms: 0.3, out: 0.45, elbow: 0.7, ground: true }], [1.6, { lean: 0.12, thigh: 0.25, shin: -0.2, arms: 0.05, out: 0.2, elbow: 0.3, ground: true }], [1.85, null],
  ];
  const times = [], turns = Object.fromEntries(idle.bones.map((b) => [b, []])), hips = [];
  for (const [t, p] of KEYS) {
    settle();
    if (p) {
      tilt("Bip01_Spine", p.lean * 0.6); tilt("Bip01_Spine1", p.lean * 0.4); tilt("Bip01_Neck", -p.lean * 0.6);
      for (const [s, side] of [["L", 1], ["R", -1]]) {
        const thigh = p.thigh + (p.split ?? 0) * side, foot = get(`Bip01_${s}_Foot`).getWorldQuaternion(new THREE.Quaternion());
        aim(`Bip01_${s}_Thigh`, `Bip01_${s}_Calf`, side * 0.12, -Math.cos(thigh), Math.sin(thigh));
        aim(`Bip01_${s}_Calf`, `Bip01_${s}_Foot`, side * 0.04, -Math.cos(p.shin), Math.sin(p.shin));
        const f = get(`Bip01_${s}_Foot`);
        f.quaternion.copy(f.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(foot));
        body.updateMatrixWorld(true);
        if (!p.ground) tilt(`Bip01_${s}_Foot`, p.toes ? 0.8 : 0.45);
        aim(`Bip01_${s}_UpperArm`, `Bip01_${s}_Forearm`, side * Math.sin(p.out), -Math.cos(p.arms) * Math.cos(p.out), Math.sin(p.arms) * Math.cos(p.out));
        aim(`Bip01_${s}_Forearm`, `Bip01_${s}_Hand`, side * Math.sin(p.out) * 0.5, -Math.cos(p.arms + p.elbow), Math.sin(p.arms + p.elbow));
      }
      top.position.y = p.ground ? top.position.y + sole - Math.min(world("Bip01_L_Foot").y, world("Bip01_R_Foot").y) : p.high * 100;
    }
    times.push(t);
    for (const b of idle.bones) turns[b].push(...(get(b)?.quaternion.toArray() ?? idle.turns[b].slice(0, 4)));
    hips.push(...top.position.toArray().map((x) => x * 0.01));
  }
  for (const list of Object.values(turns)) for (let i = 4; i < list.length; i += 4) if (list[i] * list[i - 4] + list[i + 1] * list[i - 3] + list[i + 2] * list[i - 2] + list[i + 3] * list[i - 1] < 0) for (let k = 0; k < 4; k++) list[i + k] *= -1;
  return { bones: idle.bones, times, turns, hips };
}

fs.mkdirSync(path.join(out, "clips"), { recursive: true });
let first;
for (const [id, where] of Object.entries(PEOPLE)) { const made = await person(id, where); first ??= made; console.log(id, where); }
const idle = recorded("all_animations_max_motextr_static/m_idle_breathe_01"), run = recorded("all_animations_max_motextr_xy/m_run_neutral_01", true), leap = jump(first, idle);
for (const [name, m] of Object.entries({ idle, run, jump: leap })) await clip(name, m.bones, m.times, m.turns, m.hips);
