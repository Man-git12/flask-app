(function () {
  var canvas = document.getElementById("campus-3d");
  if (!canvas || typeof THREE === "undefined") return;

  var renderer = new THREE.WebGLRenderer({
    canvas: canvas,
    antialias: true,
    alpha: false,
    powerPreference: "high-performance",
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setClearColor(0x8ec8ea, 1);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  if (THREE.sRGBEncoding) renderer.outputEncoding = THREE.sRGBEncoding;

  var scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0x8ec8ea, 28, 70);

  var camera = new THREE.PerspectiveCamera(36, 1, 0.1, 120);
  camera.position.set(11.5, 6.4, 16.5);

  scene.add(new THREE.AmbientLight(0xfff4e6, 0.72));
  var sun = new THREE.DirectionalLight(0xfff1cc, 1.05);
  sun.position.set(10, 18, 12);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  sun.shadow.camera.near = 2;
  sun.shadow.camera.far = 40;
  sun.shadow.camera.left = -18;
  sun.shadow.camera.right = 18;
  sun.shadow.camera.top = 14;
  sun.shadow.camera.bottom = -8;
  scene.add(sun);
  var fill = new THREE.DirectionalLight(0xb9dfff, 0.35);
  fill.position.set(-12, 6, -4);
  scene.add(fill);

  var campus = new THREE.Group();
  scene.add(campus);

  function mat(color, opts) {
    opts = opts || {};
    return new THREE.MeshStandardMaterial({
      color: color,
      roughness: opts.roughness != null ? opts.roughness : 0.78,
      metalness: opts.metalness || 0,
      emissive: opts.emissive || 0x000000,
      emissiveIntensity: opts.emissiveIntensity || 0,
    });
  }

  function mesh(geo, material, x, y, z, parent) {
    var m = new THREE.Mesh(geo, material);
    m.position.set(x, y, z);
    m.castShadow = true;
    m.receiveShadow = true;
    (parent || campus).add(m);
    return m;
  }

  var cream = mat(0xf0d4b0);
  var creamDark = mat(0xe2c19a);
  var brick = mat(0xc9a27a);
  var red = mat(0xb71c1c, { roughness: 0.55 });
  var gold = mat(0xf6c445, { roughness: 0.4 });
  var plaster = mat(0xf7efe3);
  var shutter = mat(0x6a4a32, { roughness: 0.6, metalness: 0.15 });
  var glass = mat(0x7ec8ea, { roughness: 0.15, metalness: 0.2, emissive: 0x1a3a55, emissiveIntensity: 0.08 });
  var frame = mat(0x5c3a22);
  var roofRed = mat(0x9b1b1b, { roughness: 0.5 });
  var grass = mat(0x3f8f4a, { roughness: 0.95 });
  var path = mat(0xd8c2a0, { roughness: 0.9 });
  var wall = mat(0xe8d7c0);

  mesh(new THREE.CircleGeometry(36, 48), grass, 0, 0, 0).rotation.x = -Math.PI / 2;
  mesh(new THREE.BoxGeometry(18, 0.08, 12), path, 0, 0.04, 2.2);

  var W = 10.2;
  var D = 4.4;
  var H = 6.1;
  mesh(new THREE.BoxGeometry(W, H, D), cream, 0, H / 2, 0);
  mesh(new THREE.BoxGeometry(W + 0.18, 0.22, D + 0.18), creamDark, 0, 3.05, 0);
  mesh(new THREE.BoxGeometry(W + 0.4, 0.38, D + 0.4), roofRed, 0, H + 0.12, 0);
  mesh(new THREE.BoxGeometry(W + 0.15, 0.16, D + 0.15), gold, 0, H + 0.32, 0);

  mesh(new THREE.BoxGeometry(4.2, 3.4, 3.2), cream, 6.6, 1.7, -0.3);
  mesh(new THREE.BoxGeometry(4.4, 0.28, 3.4), roofRed, 6.6, 3.5, -0.3);

  function windowUnit(x, y, z, ww, hh) {
    mesh(new THREE.BoxGeometry(ww + 0.12, hh + 0.12, 0.08), frame, x, y, z);
    mesh(new THREE.BoxGeometry(ww, hh, 0.05), glass, x, y, z + 0.03);
    mesh(new THREE.BoxGeometry(0.05, hh, 0.06), frame, x, y, z + 0.05);
    mesh(new THREE.BoxGeometry(ww, 0.05, 0.06), frame, x, y, z + 0.05);
  }

  var frontZ = D / 2 + 0.06;
  [-3.4, -1.7, 0, 1.7, 3.4].forEach(function (x) {
    windowUnit(x, 4.55, frontZ, 0.95, 1.15);
    windowUnit(x, 3.15, frontZ, 0.95, 1.05);
  });

  [-3.2, 0, 3.2].forEach(function (x) {
    mesh(new THREE.BoxGeometry(2.4, 2.15, 0.12), frame, x, 1.2, frontZ);
    mesh(new THREE.BoxGeometry(2.18, 1.95, 0.06), shutter, x, 1.2, frontZ + 0.05);
    mesh(new THREE.BoxGeometry(0.08, 1.95, 0.04), gold, x, 1.2, frontZ + 0.09);
  });

  function makeBoard(lines, w, h) {
    var c = document.createElement("canvas");
    c.width = 1024;
    c.height = 256;
    var ctx = c.getContext("2d");
    ctx.fillStyle = "#9b1520";
    ctx.fillRect(0, 0, 1024, 256);
    ctx.strokeStyle = "#f3c14a";
    ctx.lineWidth = 14;
    ctx.strokeRect(10, 10, 1004, 236);
    ctx.fillStyle = "#fff8e4";
    ctx.textAlign = "center";
    ctx.font = "bold 78px Segoe UI, Arial, sans-serif";
    ctx.fillText(lines[0], 512, 118);
    ctx.font = "32px Segoe UI, Arial, sans-serif";
    ctx.fillStyle = "#ffe082";
    ctx.fillText(lines[1] || "", 512, 175);
    var tex = new THREE.CanvasTexture(c);
    tex.anisotropy = 8;
    var board = mesh(new THREE.BoxGeometry(w, h, 0.12), red, 0, 0, 0);
    var plate = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.08, h - 0.08), new THREE.MeshBasicMaterial({ map: tex }));
    plate.position.set(0, 0, 0.07);
    board.add(plate);
    return board;
  }

  var board1 = makeBoard(["STAR KIDS PUBLIC SCHOOL", "Nursery  •  First to Fifth  •  English Medium"], 7.6, 1.15);
  board1.position.set(0, 5.55, frontZ + 0.08);
  var board2 = makeBoard(["STAR KIDS PUBLIC SCHOOL", "Shambunipet, Warangal"], 6.4, 0.85);
  board2.position.set(0, 2.55, frontZ + 0.08);

  mesh(new THREE.BoxGeometry(0.16, 0.9, 0.16), gold, -3.6, H + 0.7, 0.4);
  mesh(new THREE.BoxGeometry(0.16, 0.9, 0.16), gold, 3.6, H + 0.7, 0.4);

  mesh(new THREE.BoxGeometry(18, 1.15, 0.28), wall, 0, 0.55, 6.4);
  mesh(new THREE.BoxGeometry(1.1, 1.7, 0.18), gold, -1.1, 0.85, 6.5);
  mesh(new THREE.BoxGeometry(1.1, 1.7, 0.18), gold, 1.1, 0.85, 6.5);
  mesh(new THREE.BoxGeometry(2.4, 0.12, 0.18), red, 0, 1.72, 6.5);

  var pole = mesh(new THREE.CylinderGeometry(0.06, 0.07, 4.2, 10), mat(0xeeeeee, { metalness: 0.4, roughness: 0.3 }), -7.4, 2.1, 4.6);
  var flag = new THREE.Group();
  flag.position.set(-6.55, 3.85, 4.6);
  campus.add(flag);
  mesh(new THREE.PlaneGeometry(1.55, 0.28), mat(0xff9933), 0, 0.28, 0, flag).material.side = THREE.DoubleSide;
  mesh(new THREE.PlaneGeometry(1.55, 0.28), mat(0xffffff), 0, 0, 0, flag).material.side = THREE.DoubleSide;
  mesh(new THREE.PlaneGeometry(1.55, 0.28), mat(0x138808), 0, -0.28, 0, flag).material.side = THREE.DoubleSide;

  function tree(x, z, s) {
    mesh(new THREE.CylinderGeometry(0.14 * s, 0.2 * s, 1.3 * s, 8), mat(0x6b3e1f), x, 0.65 * s, z);
    mesh(new THREE.SphereGeometry(0.85 * s, 12, 10), mat(0x2f9e4f, { roughness: 0.85 }), x, 1.7 * s, z);
    mesh(new THREE.SphereGeometry(0.55 * s, 10, 8), mat(0x247a3a, { roughness: 0.85 }), x + 0.35 * s, 1.95 * s, z + 0.1);
  }
  tree(-8.2, 3.4, 1.25);
  tree(-7.2, -2.2, 1.05);
  tree(8.6, 3.8, 1.35);
  tree(8.1, -1.6, 1);
  tree(-4.6, -3.4, 0.85);

  mesh(new THREE.BoxGeometry(3.6, 0.06, 2.4), mat(0x2f9e44), -4.2, 0.08, 3.8);
  mesh(new THREE.BoxGeometry(0.12, 0.7, 2.4), mat(0xe8e8e8), -6, 0.4, 3.8);
  mesh(new THREE.BoxGeometry(0.12, 0.7, 2.4), mat(0xe8e8e8), -2.4, 0.4, 3.8);

  var cloudM = mat(0xffffff, { roughness: 1 });
  function cloud(x, y, z) {
    mesh(new THREE.SphereGeometry(1.1, 10, 8), cloudM, x, y, z).castShadow = false;
    mesh(new THREE.SphereGeometry(0.8, 10, 8), cloudM, x + 1.1, y - 0.1, z).castShadow = false;
    mesh(new THREE.SphereGeometry(0.7, 10, 8), cloudM, x - 1, y - 0.15, z + 0.2).castShadow = false;
  }
  cloud(-10, 9.5, -8);
  cloud(8, 10.2, -10);

  function resize() {
    var parent = canvas.parentElement || document.body;
    var w = Math.max(320, parent.clientWidth);
    var h = Math.max(280, parent.clientHeight);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  window.addEventListener("resize", resize);
  if (window.ResizeObserver) new ResizeObserver(resize).observe(canvas.parentElement);
  resize();

  var t0 = performance.now();
  function tick(now) {
    var t = (now - t0) / 1000;
    var swing = Math.sin(t * 0.22) * 0.18;
    camera.position.x = 11.5 * Math.cos(swing);
    camera.position.z = 16.5 * Math.cos(swing * 0.35) + 2.2;
    camera.position.y = 6.4;
    camera.lookAt(0.4, 2.6, 0);
    flag.rotation.y = Math.sin(t * 1.4) * 0.12;
    renderer.render(scene, camera);
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
