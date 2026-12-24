"""Pack the code-drawn art, validated map bundle and pixelfx frames into one playable HTML file."""
import base64
import io
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
BUNDLE = json.loads((ROOT / "map" / "map-bundle.json").read_text(encoding="utf-8"))
PALETTE = json.loads((ROOT / "art" / "palette.json").read_text(encoding="utf-8"))["colors"]


def data_url(path_or_img):
    if isinstance(path_or_img, (str, Path)):
        raw = Path(path_or_img).read_bytes()
    else:
        buf = io.BytesIO()
        path_or_img.save(buf, format="PNG", optimize=True)
        raw = buf.getvalue()
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def compact_fx(label, count_out):
    """Take evenly spaced frames from a pixelfx sheet and pack them into one compact sheet."""
    folder = ROOT / "fx" / label
    sheet = Image.open(folder / "sheet.png").convert("RGBA")
    meta = json.loads((folder / "sheet.json").read_text(encoding="utf-8"))
    boxes = [f["frame"] for f in meta["frames"]]
    n = len(boxes)
    idxs = [round(i * (n - 1) / max(1, count_out - 1)) for i in range(count_out)]
    boxes = [boxes[i] for i in idxs]
    w, h = boxes[0]["w"], boxes[0]["h"]
    cols = min(12, count_out)
    rows = (count_out + cols - 1) // cols
    out = Image.new("RGBA", (cols * w, rows * h), (0, 0, 0, 0))
    for i, b in enumerate(boxes):
        col, row = i % cols, i // cols
        crop = sheet.crop((b["x"], b["y"], b["x"] + w, b["y"] + h))
        out.paste(crop, (col * w, row * h))
    # pixelfx paints additive glow on an opaque dark backing: cut the backing away so only
    # sunbeams, glints, droplets and feathers float over the bright noon market.
    px = out.load()
    for yy in range(out.height):
        for xx in range(out.width):
            r, g, b, a = px[xx, yy]
            if a < 200 or (0.299 * r + 0.587 * g + 0.114 * b) < 125:
                px[xx, yy] = (0, 0, 0, 0)
    fx = json.loads((folder / "fx.json").read_text(encoding="utf-8"))
    return {
        "url": data_url(out), "w": w, "h": h, "cols": cols, "frames": count_out,
        "fps": round(fx["effect"]["fps"] * count_out / fx["effect"]["frames"], 2),
        "loop": fx["effect"]["loop"],
    }


def main():
    images = {"ground": data_url(ROOT / "art" / "ground.png")}
    for png in sorted((ROOT / "art" / "props").glob("*.png")):
        images["prop_" + png.stem] = data_url(png)
    # Six supplied walk frames (background cut out, sized to 43x66) replace the code-drawn hero.
    walk_names = [
        "frame_1_start_contact.png", "frame_2_down.png", "frame_3_passing.png",
        "frame_4_contact.png", "frame_5_down.png", "frame_6_passing.png",
    ]
    for i, name in enumerate(walk_names):
        images["walk_" + str(i)] = data_url(ROOT / "pictures" / name)

    fx = {}
    for key, label, n in [
        ("noonRays", "noon-rays", 40),
        ("ripples", "cistern-ripples", 24),
        ("splash", "water-splash", 24),
        ("pigeonFlap", "pigeon-flap", 24),
        ("feathers", "feather-burst", 24),
        ("glint", "sun-glint", 24),
        ("scuff", "sand-scuff", 12),
    ]:
        item = compact_fx(label, n)
        images["fx_" + key] = item.pop("url")
        item["label"] = key
        fx[key] = item

    world = {
        "width": BUNDLE["world"]["width"], "height": BUNDLE["world"]["height"],
        "actorRadius": BUNDLE["collision"]["actorRadius"],
        "solids": BUNDLE["collision"]["solids"],
        "rects": BUNDLE["collision"]["rects"],
        "objects": [{k: o[k] for k in ("id", "prop", "x", "y", "anchor_px", "sortY", "occlusion", "flip_x")}
                    for o in BUNDLE["objects"]],
        "interactions": BUNDLE["interactions"],
        "spawn": BUNDLE["spawns"][0],
        "qa": BUNDLE["qa"],
    }
    credits = (ROOT / "fx" / "noon-rays" / "CREDITS.txt").read_text(encoding="utf-8")
    payload = json.dumps({"images": images, "fx": fx, "world": world, "palette": PALETTE,
                          "framePaths": ["walk_" + str(i) for i in range(6)]},
                         separators=(",", ":"), ensure_ascii=False)

    html = HTML_TEMPLATE.replace("__PAYLOAD__", payload).replace("__CREDITS__", credits.replace("</", "<\\/"))
    out = ROOT / "game.html"
    out.write_text(html, encoding="utf-8")
    print("wrote", out, f"{out.stat().st_size / 1024:.0f} KB")


HTML_TEMPLATE = r"""<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ตลาดสิทธิ์น้ำกลางทะเลทรายตอนเที่ยง</title>
<style>
  :root { --ink:#3b2a22; --sand:#e8d3a8; --paper:#f7ecd4; --indigo:#2f4d78; --copper:#b96b3b; }
  * { box-sizing: border-box; }
  body { margin:0; padding:14px; background:#d8be8e; color:var(--ink);
         font-family:ui-sans-serif,system-ui,"Noto Sans Thai",sans-serif; display:flex;
         justify-content:center; }
  .wrap { width:min(1024px,100%); }
  header { display:flex; flex-wrap:wrap; align-items:baseline; gap:10px; margin-bottom:10px; }
  h1 { font-size:1.15rem; margin:0; letter-spacing:.01em; }
  .tag { font-size:.75rem; background:var(--paper); border:1px solid #b69268; border-radius:999px; padding:3px 10px; }
  .stage { position:relative; border:3px solid var(--ink); border-radius:6px; overflow:hidden;
           background:var(--sand); box-shadow:0 6px 0 #b69268; }
  canvas { display:block; width:100%; height:auto; image-rendering:pixelated; }
  .hud { position:absolute; top:10px; left:10px; right:10px; display:flex; justify-content:space-between;
         align-items:flex-start; pointer-events:none; gap:8px; }
  .chip { background:rgba(247,236,212,.92); border:2px solid var(--ink); border-radius:4px;
          padding:5px 9px; font-size:.8rem; font-weight:600; box-shadow:2px 2px 0 rgba(59,42,34,.35); }
  .hint { position:absolute; bottom:10px; left:50%; transform:translateX(-50%);
          background:rgba(47,77,120,.94); color:#fbf8ee; border:2px solid var(--ink); border-radius:4px;
          padding:5px 12px; font-size:.82rem; display:none; white-space:nowrap; }
  .dialogue { position:absolute; left:12px; right:12px; bottom:12px; background:var(--paper);
              border:3px solid var(--ink); border-radius:6px; padding:12px 14px; display:none;
              box-shadow:4px 4px 0 rgba(59,42,34,.4); }
  .dialogue .who { font-weight:700; color:var(--indigo); font-size:.88rem; margin-bottom:4px; }
  .dialogue .text { font-size:.9rem; line-height:1.5; margin-bottom:10px; }
  .choices { display:flex; flex-wrap:wrap; gap:8px; }
  button { font:inherit; font-size:.84rem; cursor:pointer; border:2px solid var(--ink);
           background:#f0c98f; color:var(--ink); border-radius:4px; padding:6px 11px; font-weight:600; }
  button:hover { background:#ffe8a8; }
  button.primary { background:var(--indigo); color:#fff; }
  button.primary:hover { background:#3c6094; }
  .controls { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between;
              gap:10px; margin-top:10px; font-size:.82rem; }
  .dpad { display:grid; grid-template-columns:repeat(3,42px); grid-template-rows:repeat(2,42px); gap:4px; }
  .dpad button { padding:0; font-size:1rem; }
  .pad-up { grid-column:2; grid-row:1; } .pad-left { grid-column:1; grid-row:2; }
  .pad-down { grid-column:2; grid-row:2; } .pad-right { grid-column:3; grid-row:2; }
  .actions { display:flex; gap:8px; align-items:center; flex-wrap:wrap; }
  details { margin-top:10px; font-size:.78rem; color:#6d4c3b; }
  summary { cursor:pointer; }
  pre { white-space:pre-wrap; font-size:.72rem; background:var(--paper); padding:8px; border-radius:4px; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>ตลาดสิทธิ์น้ำกลางทะเลทรายตอนเที่ยง</h1>
    <span class="tag">32-colour noon pixel art · code-drawn (codeart2d) + pixelfx</span>
    <span class="tag" id="claims-tag">ใบสิทธิ์น้ำ 0 / 3</span>
  </header>
  <div class="stage">
    <canvas id="c" width="512" height="384"></canvas>
    <div class="hud">
      <div class="chip" id="status">คนกรีดยาง · เดินผ่านตลาดสิทธิ์น้ำ</div>
      <div class="chip">เที่ยงวัน ☀</div>
    </div>
    <div class="hint" id="hint">กด E / Space เพื่อคุย</div>
    <div class="dialogue" id="dlg">
      <div class="who" id="who"></div>
      <div class="text" id="text"></div>
      <div class="choices" id="choices"></div>
    </div>
  </div>
  <div class="controls">
    <div class="dpad">
      <button class="pad-up" data-dir="up" aria-label="ขึ้น">▲</button>
      <button class="pad-left" data-dir="left" aria-label="ซ้าย">◀</button>
      <button class="pad-down" data-dir="down" aria-label="ลง">▼</button>
      <button class="pad-right" data-dir="right" aria-label="ขวา">▶</button>
    </div>
    <div class="actions">
      <button id="talk" class="primary">คุย / กระทำ (E)</button>
      <button id="restart">เริ่มใหม่</button>
      <span style="color:#6d4c3b">เดินด้วย WASD หรือลูกศร · เก็บใบสิทธิ์น้ำ 3 ใบแล้วไปจดที่เสาหลักมุมบ่อ</span>
    </div>
  </div>
  <details>
    <summary>เครดิตภาพและเอฟเฟกต์ (code-drawn / pixelfx MIT)</summary>
    <p>ภาพฉาก พื้น และพร็อปทั้งหมดวาดด้วยโค้ดผ่าน codeart2d (ไม่ใช้โมเดลภาพ) ·
       ท่าเดินตัวละคร 6 เฟรมจากโฟลเดอร์ <code>pictures</code> (ตัดพื้นหลังให้โปร่งใส) ·
       เอฟเฟกต์แสงเที่ยง ระลอกน้ำ นกกระพือปีก ขนนก น้ำกระเด็น ประกายแดด และฝุ่นเท้า มาจาก
       <strong>pixelfx</strong> (MIT) โดย Patch, Hugo Duprez และ rehan-remade ·
       แผนที่ตรวจการเดินถึงด้วย layout_build.py (QA pass)</p>
    <pre>__CREDITS__</pre>
  </details>
</div>
<script>
const DATA = __PAYLOAD__;
const {images, fx, world} = DATA;
const c = document.getElementById('c'), ctx = c.getContext('2d');
ctx.imageSmoothingEnabled = false;
const img = {};
let ready = 0;
const total = Object.keys(images).length;

// 1. รายชื่อไฟล์ภาพทั้ง 6 เฟรม (ท่าเดินของตัวละครจากโฟลเดอร์ pictures)
const framePaths = DATA.framePaths;
const frames = [];
let loadedCount = 0;

for (const [k, url] of Object.entries(images)) {
  const im = new Image();
  im.src = url;
  im.onload = () => {
    ready++;
    if (framePaths.includes(k)) {
      frames[framePaths.indexOf(k)] = im;
      loadedCount++;
    }
    if (ready === total && loadedCount === framePaths.length) start();
  };
  img[k] = im;
}

// 2. ข้อมูลตัวละคร (ขนาดเฟรมจริง 43x66 px ในโลกเกม)
const player = {
  width: 43,
  height: 66,
  facingRight: true,
  isMoving: false
};

// 3. ตัวแปรสำหรับควบคุมแอนิเมชัน (ตามโค้ดต้นฉบับ)
let currentFrame = 0;
let frameTimer = 0;
const frameInterval = 120; // มิลลิวินาทีต่อเฟรม ยิ่งน้อยยิ่งเดินเร็ว
const keys = {};
const held = {up:false,down:false,left:false,right:false};
addEventListener('keydown', e => {
  const k = e.key.toLowerCase();
  if (['arrowup','arrowdown','arrowleft','arrowright',' ','e'].includes(k)) e.preventDefault();
  keys[k] = true;
  if (k === 'e' || k === ' ') interact();
});
addEventListener('keyup', e => { keys[e.key.toLowerCase()] = false; });
for (const b of document.querySelectorAll('[data-dir]')) {
  const d = b.dataset.dir;
  const on = e => { e.preventDefault(); held[d] = true; };
  const off = e => { e.preventDefault(); held[d] = false; };
  b.addEventListener('pointerdown', on); b.addEventListener('pointerup', off);
  b.addEventListener('pointerleave', off); b.addEventListener('pointercancel', off);
}
document.getElementById('talk').onclick = interact;

let state, last = 0, scuffTimer = 0;
function fresh() {
  player.facingRight = true;
  player.isMoving = false;
  currentFrame = 0;
  frameTimer = 0;
  return {x: world.spawn.x, y: world.spawn.y, facing:'up', moving:false,
          claims:new Set(), done:false, quest:'เริ่มเดินสำรวจตลาด',
          oneShot:[], pigeonJoy:0};
}
function frameOf(f, t, once=false) {
  const period = f.frames / f.fps;
  let i = once ? Math.floor(t * f.fps) : Math.floor((t % period) * f.fps);
  if (once) return i < f.frames ? i : -1;
  return i % f.frames;
}
function drawFx(f, t, x, y, alpha=1, once=false) {
  const i = once ? frameOf(f, t, true) : frameOf(f, t);
  if (i < 0) return;
  const col = i % f.cols, row = Math.floor(i / f.cols);
  ctx.save(); ctx.globalAlpha = alpha;
  ctx.drawImage(img['fx_' + f.label], col*f.w, row*f.h, f.w, f.h, Math.round(x), Math.round(y), f.w, f.h);
  ctx.restore();
}
function fire(label, x, y) { state.oneShot.push({label, x, y, t: performance.now()/1000}); }

function blocked(x, y) {
  const r = world.actorRadius;
  const pts = [[x,y]];
  for (let i=0;i<8;i++) { const a = i*Math.PI/4; pts.push([x+Math.cos(a)*r, y+Math.sin(a)*r]); }
  for (const [px,py] of pts) {
    if (px < r+2 || py < r+2 || px > world.width-r-2 || py > world.height-r-2) return true;
    for (const s of world.solids)
      if (px >= s.x && px < s.x+s.w && py >= s.y && py < s.y+s.h) return true;
    for (const q of world.rects)
      if (px >= q[0] && px < q[0]+q[2] && py >= q[1] && py < q[1]+q[3]) return true;
  }
  return false;
}

function nearest() {
  let best = null, bd = 1e9;
  for (const it of world.interactions) {
    const d = Math.hypot(it.x - state.x, it.y - state.y);
    if (d <= it.reach + 6 && d < bd) { bd = d; best = it; }
  }
  return best;
}
function setDialogue(who, text, choices) {
  document.getElementById('who').textContent = who;
  document.getElementById('text').textContent = text;
  const box = document.getElementById('choices'); box.innerHTML = '';
  for (const ch of choices) {
    const b = document.createElement('button');
    b.textContent = ch.label;
    if (ch.primary) b.className = 'primary';
    b.onclick = () => { closeDialogue(); ch.fn && ch.fn(); };
    box.appendChild(b);
  }
  document.getElementById('dlg').style.display = 'block';
}
function closeDialogue() { document.getElementById('dlg').style.display = 'none'; }
function updateHud() {
  document.getElementById('claims-tag').textContent = `ใบสิทธิ์น้ำ ${state.claims.size} / 3`;
  document.getElementById('status').textContent = state.done
    ? 'ผู้ถือใบสิทธิ์บ่อน้ำเงา'
    : (state.claims.size ? `ถือใบสิทธิ์ ${state.claims.size} ใบ · ไปที่เสาหลัก` : 'คนกรีดยาง · เดินผ่านตลาดสิทธิ์น้ำ');
}
function grant(name, who, line) {
  if (!state.claims.has(name)) {
    state.claims.add(name);
    fire('glint', state.x - 64, state.y - 64);
    state.pigeonJoy = 1;
    fire('feathers', state.x - 80, state.y - 80);
    updateHud();
    return setDialogue(who, line + '\n(ได้รับใบสิทธิ์น้ำ 1 ใบ)', [{label:'ขอบคุณ', primary:true}]);
  }
  setDialogue(who, 'ใบสิทธิ์ของท่านอยู่ในมือข้าแล้ว จงไปจดทะเบียนที่เสาหลักที่มุมบ่อ', [{label:'ไปต่อ', primary:true}]);
}
function interact() {
  const it = nearest();
  if (!it) return;
  const id = it.id;
  if (id.includes('stall')) {
    return setDialogue('พ่อค้าผ้าใบ', 'ตอนเที่ยงแดดจัด ผ้าใบขนแกะสานนี้กันเงาได้ดีกว่าน้ำเสียอีก จะซื้อสักผืนไหม?',
      [{label:'ขอฟังข่าวตลาดแทน', primary:true, fn:()=>setDialogue('พ่อค้าผ้าใบ','สามพ่อค้ากำลังถกเถียงเรื่องสิทธิ์บ่อน้ำเงา ใครได้สามใบไปจดที่เสาหลักก็ครองบ่อได้จนพรุ่งนี้เที่ยง',[{label:'เข้าใจ',primary:true}])},
       {label:'เดินต่อ'}]);
  }
  if (id.includes('loft')) {
    state.pigeonJoy = 1;
    fire('pigeonFlap', 360-56, 100-40);
    fire('feathers', state.x - 80, state.y - 80);
    return setDialogue('เล้านกพิราบ', 'นกในเล้าร้องตอบท่าน กลิ่นดินเหนียวอุ่นและยางสดยังติดอยู่ที่มือ',
      [{label:'ปล่อยนกบินสักครู่', primary:true, fn:()=>{fire('pigeonFlap', 300, 40); fire('feathers', state.x-80, state.y-80);}},
       {label:'เดินต่อ'}]);
  }
  if (id.includes('well_boy') || id.includes('cistern')) {
    fire('splash', 256 - 88, 176);
    return setDialogue('เด็กตักน้ำ', 'ตักน้ำจากบ่อต้องมีใบสิทธิ์ก่อนนะ ท่านมีกี่ใบแล้ว? วันนี้พ่อค้าทางตะวันตก ตะวันออก และเหนือถือใบอยู่',
      [{label:'ขอตักนิดหนึ่ง', primary:true, fn:()=>{fire('splash', 256-88, 176); setDialogue('เด็กตักน้ำ','น้ำเย็นกว่าที่คิด … แต่สิทธิ์น้ำยังต้องไปจดที่เสาหลัก',[{label:'ขอบคุณ',primary:true}]);}},
       {label:'เดินต่อ'}]);
  }
  if (id.includes('claim-nw') || id.includes('claim-se') || id.includes('ledger')) {
    if (state.done) return setDialogue('เสาหลักสิทธิ์น้ำ', 'ชื่อท่านถูกจดไว้แล้วในแผ่นดินเหนียว บ่อน้ำเงาเป็นของท่านจนกว่าจะถึงพรุ่งนี้เที่ยง',
      [{label:'เดินต่อ', primary:true}]);
    if (state.claims.size < 3)
      return setDialogue('เสาหลักสิทธิ์น้ำ', `รอยบากบนเสามี ${state.claims.size} / 3 ใบ ยังขาดอีก ${3-state.claims.size} ใบจากพ่อค้าทั้งสามทิศ`,
        [{label:'รับทราบ', primary:true}]);
    state.done = true;
    fire('glint', 196-64, 168-64);
    fire('feathers', state.x-80, state.y-80);
    updateHud();
    return setDialogue('เสาหลักสิทธิ์น้ำ', 'สามใบครบแล้ว! เจ้าหน้าที่จดชื่อคนกรีดยางลงบนดินเหนียว นกพิราบในเล้ากระพือปีกประกาศสิทธิ์บ่อน้ำเงาให้ทั่วตลาด',
      [{label:'รับใบสิทธิ์บ่อน้ำเงา', primary:true}]);
  }
  if (id.includes('merchant-west') || id.startsWith('merchant_blue')) {
    return setDialogue('พ่อค้าตะวันตก (ผ้าคราม)',
      'ข้าไม่ยอมขายสิทธิ์ให้คนที่ไม่มีอะไรแลก … แต่ถ้าท่านส่งสารให้ลูกข้าด้วยนกพิราบได้ ข้าก็ยอมเซ็นใบให้',
      [{label:'ให้นกพิราบส่งสาร', primary:true, fn:()=>{fire('pigeonFlap', state.x-56, state.y-40); grant('west','พ่อค้าตะวันตก','นกพิราบบินกลับมาพร้อมคำตอบ พ่อค้ายิ้มและยื่นใบดินเหนียวให้');}},
       {label:'ถามเรื่องราคาน้ำ', fn:()=>setDialogue('พ่อค้าตะวันตก','ราคาน้ำเที่ยงวันแพงกว่าตอนเช้าสองเท่า เพราะเงาแพงกว่าน้ำอีก',[{label:'เข้าใจ',primary:true}])}]);
  }
  if (id.includes('merchant-east') || id.startsWith('merchant_red')) {
    return setDialogue('พ่อค้าตะวันออก (หม้อดิน)',
      'บ่อนี้ขุดร่วมกันสามตระกูล จะให้ใครคนเดียวครองได้ยังไง? … เว้นแต่จะมีคนกลางที่นกไม่กลัว',
      [{label:'อาสาเป็นคนกลาง', primary:true, fn:()=>{fire('pigeonFlap', state.x-56, state.y-40); grant('east','พ่อค้าตะวันออก','ทั้งสองตระกูลหยุดเถียง นกพิราบบินผ่านเหมือนตราประทับกลาง และใบสิทธิ์ถูกส่งมา');}},
       {label:'เดินต่อ'}]);
  }
  if (id.includes('merchant-north') || id.startsWith('merchant_green')) {
    return setDialogue('พ่อค้าเหนือ (แผ่นดินเหนียว)',
      'ข้าจดทุกอย่างลงแผ่นดินเหนียว ใครมีเมล็ดอินทผลัมมาแลกสักกำมือ ข้าก็ขอให้ใบสิทธิ์ได้',
      [{label:'แลกเมล็ดอินทผลัมจากตะกร้า', primary:true, fn:()=>grant('north','พ่อค้าเหนือ','รอยนิ้วมือประทับลงบนดินเหนียว ใบสิทธิ์ใบที่สามตกอยู่ในมือท่านแล้ว')},
       {label:'เดินต่อ'}]);
  }
  setDialogue('คนในตลาด', 'เฉพาะเที่ยงวันเท่านั้นที่เงาของผ้าใบสั้นที่สุด และน้ำในบ่อยังเย็นอยู่', [{label:'เดินต่อ', primary:true}]);
}

function start() {
  state = fresh(); updateHud(); last = performance.now()/1000;
  requestAnimationFrame(tick);
}
function tick(nowMs) {
  const t = nowMs/1000, dt = Math.min(.05, t-last); last = t;
  const deltaTime = dt * 1000;
  if (document.getElementById('dlg').style.display !== 'block') {
    let dx = (keys['d']||keys['arrowright']||held.right?1:0) - (keys['a']||keys['arrowleft']||held.left?1:0);
    let dy = (keys['s']||keys['arrowdown']||held.down?1:0) - (keys['w']||keys['arrowup']||held.up?1:0);
    player.isMoving = false;
    if (dx || dy) {
      const m = Math.hypot(dx,dy); dx/=m; dy/=m;
      const speed = 66;
      if (!blocked(state.x+dx*speed*dt, state.y)) state.x += dx*speed*dt;
      if (!blocked(state.x, state.y+dy*speed*dt)) state.y += dy*speed*dt;
      if (dx > 0) player.facingRight = true;
      else if (dx < 0) player.facingRight = false;
      state.facing = dy < 0 ? 'up' : (dy > 0 ? 'down' : (player.facingRight ? 'right' : 'left'));
      player.isMoving = true;
      state.moving = true;
      scuffTimer -= dt;
      if (scuffTimer <= 0) { fire('scuff', state.x-25, state.y-24); scuffTimer = .42; }
    } else { player.isMoving = false; state.moving = false; }
  }
  // อัปเดตเฟรมการเดิน 6 เฟรม (โค้ดจากตัวอย่าง)
  if (player.isMoving) {
    frameTimer += deltaTime;
    if (frameTimer >= frameInterval) {
      currentFrame = (currentFrame + 1) % frames.length;
      frameTimer = 0;
    }
  } else {
    currentFrame = 0;
    frameTimer = 0;
  }
  // draw
  ctx.clearRect(0,0,512,384);
  ctx.drawImage(img.ground,0,0);
  // ambient noon sun rays (pixelfx)
  drawFx(fx.noonRays, t, 96, 100, .55);
  drawFx(fx.noonRays, t+1.7, 96, 220, .35);
  // cistern water ripples (pixelfx)
  drawFx(fx.ripples, t, 188, 166, .9);
  drawFx(fx.ripples, t+0.9, 232, 194, .8);
  drawFx(fx.glint, t, 196-64, 168-64, .5);
  // periodic pigeon flap over loft
  if (Math.floor(t/9) % 2 === 0) drawFx(fx.pigeonFlap, t, 360-56, 100-40, .8);
  // low props + rugs first
  const drawables = [];
  for (const o of world.objects) drawables.push({y:o.sortY, kind:'obj', o});
  drawables.push({y:state.y, kind:'hero'});
  drawables.sort((a,b)=>a.y-b.y);
  for (const d of drawables) {
    if (d.kind === 'obj') {
      const o = d.o, im = img['prop_'+o.prop];
      const x = Math.round(o.x - o.anchor_px[0]), y = Math.round(o.y - o.anchor_px[1]);
      ctx.save();
      if (o.flip_x) { ctx.translate(x+im.width, y); ctx.scale(-1,1); ctx.drawImage(im,0,0); }
      else ctx.drawImage(im,x,y);
      ctx.restore();
    } else {
      // เงาใต้เท้าบนพื้นดินเหนียว
      ctx.fillStyle = '#a8845c';
      ctx.fillRect(Math.round(state.x - 9), Math.round(state.y - 2), 18, 3);
      // วาดเฟรมท่าเดิน 6 ภาพ พร้อมกลับด้านเมื่อเดินซ้าย (ตามโค้ดที่ให้มา)
      const im = frames[currentFrame];
      if (im) {
        const px = Math.round(state.x - player.width / 2);
        const py = Math.round(state.y - player.height);
        ctx.save();
        if (!player.facingRight) {
          ctx.translate(px + player.width, py);
          ctx.scale(-1, 1);
          ctx.drawImage(im, 0, 0, player.width, player.height);
        } else {
          ctx.drawImage(im, px, py, player.width, player.height);
        }
        ctx.restore();
      }
      if (state.pigeonJoy > 0) state.pigeonJoy = Math.max(0, state.pigeonJoy-dt);
    }
  }
  // one-shot pixelfx
  state.oneShot = state.oneShot.filter(e => t - e.t < fx[e.label].frames/fx[e.label].fps + .1);
  for (const e of state.oneShot) drawFx(fx[e.label], t-e.t, e.x, e.y, .9, true, e.t);
  // near-interaction hint
  const near = nearest();
  const hint = document.getElementById('hint');
  if (near && document.getElementById('dlg').style.display !== 'block') {
    hint.style.display = 'block';
    hint.textContent = 'กด E / Space เพื่อคุยหรือกระทำ';
  } else hint.style.display = 'none';
  requestAnimationFrame(tick);
}
document.getElementById('restart').onclick = () => { closeDialogue(); state = fresh(); updateHud(); };
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
