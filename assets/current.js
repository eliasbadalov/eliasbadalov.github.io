// The photograph-like folds are rasterised once. Only a small mesh moves at runtime.
(() => {
  const host = document.querySelector('.ambient');
  if (!host) return;
  const image = host.querySelector('img');
  const canvas = host.querySelector('canvas');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const forced = matchMedia('(forced-colors: active)');
  const dark = matchMedia('(prefers-color-scheme: dark)');
  const saveData = Boolean(navigator.connection?.saveData);
  const vertex = `
    attribute vec2 position;
    uniform vec2 span;
    uniform float phase;
    varying vec2 uv;
    void main() {
      vec2 p = position * .5 + .5;
      p.y = 1. - p.y;
      vec2 base = p * span + (1. - span) * vec2(.66, .50);
      float shore = sin(3.14159 * base.y);
      float bend = .026 * sin(phase + 6.2 * base.x + 1.5 * base.y)
                 + .014 * sin(2. * phase - 4.6 * base.x + 3. * base.y);
      float drift = .013 * sin(phase - 5.4 * base.y + 2.6 * base.x);
      uv = base + vec2(drift * sin(3.14159 * base.x), bend * shore);
      gl_Position = vec4(position, 0., 1.);
    }`;
  const fragment = `
    #ifdef GL_FRAGMENT_PRECISION_HIGH
    precision highp float;
    #else
    precision mediump float;
    #endif
    varying vec2 uv;
    uniform sampler2D surface;
    void main() { gl_FragColor = texture2D(surface, uv); }`;

  let visible = !('IntersectionObserver' in window);
  let frame = 0;
  let previous = 0;
  let gl, program, phaseUniform, spanUniform, indexCount, texture;
  let source = '';
  let failed = false;
  const active = () => visible && !document.hidden && !reduced.matches && !forced.matches && !saveData && !failed;

  function initialize() {
    gl = canvas.getContext('webgl', { alpha: false, antialias: false, depth: false,
      stencil: false, powerPreference: 'low-power', preserveDrawingBuffer: false });
    if (!gl) return false;
    function shader(type, code) {
      const item = gl.createShader(type);
      gl.shaderSource(item, code);
      gl.compileShader(item);
      if (!gl.getShaderParameter(item, gl.COMPILE_STATUS)) throw new Error('Shader unavailable');
      return item;
    }
    program = gl.createProgram();
    for (const stage of [shader(gl.VERTEX_SHADER, vertex), shader(gl.FRAGMENT_SHADER, fragment)]) {
      gl.attachShader(program, stage);
      gl.deleteShader(stage);
    }
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return false;
    gl.useProgram(program);
    const points = [];
    const indices = [];
    const cols = 44, rows = 26;
    for (let y = 0; y <= rows; y++) {
      for (let x = 0; x <= cols; x++) {
        points.push(x / cols * 2 - 1,y / rows * 2 - 1);
        if (x < cols && y < rows) {
          const a = y * (cols + 1) + x, b = a + cols + 1;
          indices.push(a,a+1,b,b,a+1,b+1);
        }
      }
    }
    indexCount = indices.length;
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(indices), gl.STATIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(points), gl.STATIC_DRAW);
    const attribute = gl.getAttribLocation(program, 'position');
    gl.enableVertexAttribArray(attribute);
    gl.vertexAttribPointer(attribute, 2, gl.FLOAT, false, 0, 0);
    phaseUniform = gl.getUniformLocation(program, 'phase');
    spanUniform = gl.getUniformLocation(program, 'span');
    texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    for (const axis of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, axis, gl.CLAMP_TO_EDGE);
    for (const filter of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, filter, gl.LINEAR);
    return true;
  }

  function resize() {
    if (!gl || !program) return;
    const { width, height } = host.getBoundingClientRect();
    if (!width || !height) return;
    const scale = Math.min(devicePixelRatio || 1, 1.25, Math.sqrt(1100000 / (width * height)));
    const w = Math.max(1, Math.round(width * scale));
    const h = Math.max(1, Math.round(height * scale));
    if (canvas.width !== w) canvas.width = w;
    if (canvas.height !== h) canvas.height = h;
    gl.viewport(0, 0, canvas.width, canvas.height);
    const aspect = width / height / (image.naturalWidth / image.naturalHeight);
    gl.uniform2f(spanUniform, Math.min(1,aspect), Math.min(1,1/aspect));
  }

  function draw(now) {
    frame = 0;
    if (!active()) return;
    if (now - previous >= 1000 / 30 - 1) {
      gl.uniform1f(phaseUniform, Date.now() % 72000 * (2 * Math.PI / 72000));
      gl.drawElements(gl.TRIANGLES, indexCount, gl.UNSIGNED_SHORT, 0);
      previous = now;
      canvas.classList.add('flowing');
    }
    frame = requestAnimationFrame(draw);
  }

  function sync() {
    cancelAnimationFrame(frame);
    frame = 0;
    host.classList.toggle('gentle-motion', failed && visible && !document.hidden && !reduced.matches && !forced.matches && !saveData);
    if (!active()) {
      if (reduced.matches || forced.matches || failed) canvas.classList.remove('flowing');
      return;
    }
    if (!image.complete || !image.naturalWidth) return;
    try {
      if (!program && !initialize()) throw new Error('Static surface');
      if (source !== image.currentSrc) {
        gl.bindTexture(gl.TEXTURE_2D, texture);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, image);
        source = image.currentSrc;
        resize();
      }
      frame = requestAnimationFrame(draw);
    } catch {
      failed = true;
      sync();
    }
  }

  image.addEventListener('load', sync);
  canvas.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    failed = true;
    sync();
  });
  canvas.addEventListener('webglcontextrestored', () => {
    gl = program = null;
    failed = false;
    source = '';
    sync();
  });
  if ('IntersectionObserver' in window) new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    sync();
  }).observe(host);
  if ('ResizeObserver' in window) new ResizeObserver(resize).observe(host);
  else window.addEventListener('resize', resize);
  for (const preference of [reduced, forced, dark]) preference.addEventListener('change', sync);
  document.addEventListener('visibilitychange', sync);
  window.addEventListener('pageshow', sync);
  sync();
})();
