// ブラウザの中で本物の Python（Pyodide）を動かす Web Worker。
// 画面とは別の場所で動かすので、無限ループになっても画面は固まらない（画面側が時間切れで止める）。
importScripts("https://cdn.jsdelivr.net/pyodide/v0.29.5/full/pyodide.js");

const SETUP = `
import io, contextlib

_images = []

def show(img, title=""):
    """画像（numpy の配列）を画面に表示する。cv2.imshow と同じく BGR の順として扱う"""
    import numpy as np
    a = np.asarray(img)
    if a.dtype == np.bool_:
        a = a.astype(np.uint8) * 255
    elif a.dtype != np.uint8:
        a = np.clip(a, 0, 255).astype(np.uint8)
    if a.ndim == 2:
        rgb = np.stack([a, a, a], axis=-1)
    elif a.ndim == 3 and a.shape[2] == 1:
        rgb = np.repeat(a, 3, axis=2)
    elif a.ndim == 3 and a.shape[2] >= 3:
        rgb = a[:, :, 2::-1]
    else:
        raise ValueError("画像として表示できない形です: " + str(a.shape))
    h, w = rgb.shape[:2]
    rgba = np.concatenate([rgb, np.full((h, w, 1), 255, np.uint8)], axis=2)
    _images.append((str(title), int(w), int(h), rgba.tobytes()))

def _run(src):
    _images.clear()
    buf = io.StringIO()
    err = None
    line = None
    g = {"__name__": "__main__", "show": show}
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            exec(compile(src, "<code>", "exec"), g)
        except BaseException as e:
            tb = e.__traceback__
            while tb is not None:
                if tb.tb_frame.f_code.co_filename == "<code>":
                    line = tb.tb_lineno
                tb = tb.tb_next
            if isinstance(e, SyntaxError):
                line = e.lineno
            err = f"{type(e).__name__}: {e}"
    return buf.getvalue(), err, line, list(_images)
`;

// cv2 を読み込んだら、画面に出せるように imshow などを差しかえる
const PATCH_CV2 = `
import cv2
cv2.imshow = lambda name, img: show(img, name)
cv2.waitKey = lambda *a, **k: -1
cv2.destroyAllWindows = lambda *a, **k: None
`;

let py = null;
let cv2Patched = false;
const status = (text) => self.postMessage({ type: "status", text });

const ready = (async () => {
  py = await loadPyodide();
  py.runPython(SETUP);
  try {
    const res = await fetch("sample.png");
    if (res.ok) py.FS.writeFile("sample.png", new Uint8Array(await res.arrayBuffer()));
  } catch {}
})();

self.onmessage = async (e) => {
  const msg = e.data;
  try {
    await ready;
  } catch (err) {
    self.postMessage({ type: "result", id: msg.id, fatal: "Python を読み込めませんでした（通信を確かめてください）" });
    return;
  }
  if (msg.type === "file") {
    py.FS.writeFile(msg.name, new Uint8Array(msg.data));
    self.postMessage({ type: "result", id: msg.id, out: "" });
    return;
  }
  if (msg.type === "ping") {
    self.postMessage({ type: "result", id: msg.id, out: "" });
    return;
  }
  try {
    await py.loadPackagesFromImports(msg.src, {
      messageCallback: (m) => { const name = /Loading (.+)/.exec(m); if (name) status(name[1].split(",")[0] + " を読み込み中"); },
      errorCallback: () => {},
    });
    if (!cv2Patched && /\bcv2\b/.test(msg.src) && py.loadedPackages["opencv-python"]) {
      py.runPython(PATCH_CV2);
      cv2Patched = true;
    }
  } catch (err) {
    self.postMessage({ type: "result", id: msg.id, fatal: "ライブラリを読み込めませんでした: " + String(err && err.message || err).split("\n")[0] });
    return;
  }
  self.postMessage({ type: "started", id: msg.id });
  const proxy = py.globals.get("_run")(msg.src);
  const [out, error, line, imgs] = proxy.toJs({ create_proxies: false });
  proxy.destroy();
  const images = imgs.map(([title, w, h, bytes]) => ({ title, w, h, data: bytes.buffer }));
  self.postMessage({ type: "result", id: msg.id, out, error, line, images }, images.map((i) => i.data));
};
