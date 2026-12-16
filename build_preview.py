#!/usr/bin/env python3
"""Build preview.html - one page to flip through all 16 Unraid themes.

Reads themes/*.css, pulls the custom properties out of :root, and injects them
into a mock WebUI so colours can be judged without touching a real box.

Run:  python3 build_preview.py
"""

import json
import pathlib
import re

HERE = pathlib.Path(__file__).parent
THEMES = HERE / "themes"
ORDER = ["blue", "green", "red", "purple", "orange", "space", "pink", "yellow"]
LABEL = {c: c.capitalize() for c in ORDER}


def vars_of(path):
    text = path.read_text(encoding="utf-8")
    root = text[text.index(":root {"):text.index("}", text.index(":root {"))]
    out = {}
    for key, value in re.findall(r"(--[a-z0-9-]+):\s*([^;]+);", root):
        out[key] = value.strip()
    return out


def main():
    data = {}
    for colour in ORDER:
        for mode in ("dark", "light"):
            path = THEMES / f"{colour}-{mode}.css"
            data[f"{colour}-{mode}"] = vars_of(path)

    html = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Unraid glass themes — preview</title>
<style>
  body { margin:0; font-family: clear-sans, system-ui, Segoe UI, sans-serif; background:#0b0d11; color:#e5e7eb; }
  .toolbar { display:flex; flex-wrap:wrap; gap:8px; align-items:center; padding:12px 16px; background:#11141a;
             border-bottom:1px solid #242a35; position:sticky; top:0; z-index:5; }
  .toolbar button { font:inherit; font-size:13px; padding:6px 12px; border-radius:999px; cursor:pointer;
                    border:1px solid #2b3341; background:#161a22; color:#cbd5e1; }
  .toolbar button.on { background:#1d4ed8; border-color:#1d4ed8; color:#fff; }
  .sep { width:1px; height:22px; background:#2b3341; margin:0 6px; }
  .hint { font-size:12.5px; color:#8b98a8; padding:10px 16px 0; }
  #mock { --radius:10px; }
</style></head><body>

<div class="toolbar" id="bar"></div>
<p class="hint">Mock của WebUI Unraid 7.3 (phần light-DOM: header, menu, displaybox, bảng, nút, input, footer).
Widget dashboard là web component shadow-DOM nên chỉ ăn token màu, không mock được hình dáng — nhưng đúng thứ tự
ưu tiên khi đánh giá bảng màu.</p>

<div id="mock"></div>

<script>
const THEMES = __DATA__;
const ORDER = __ORDER__;
const LABEL = __LABEL__;
let colour = 'blue', mode = 'dark';

function apply() {
  const vars = THEMES[colour + '-' + mode] || {};
  const style = document.documentElement.style;
  for (const [k, v] of Object.entries(vars)) style.setProperty(k, v);
  style.setProperty('--mock-wallpaper', `url('themes/assets/epic-calm-${colour}.jpg')`);
  for (const b of document.querySelectorAll('[data-colour]'))
    b.classList.toggle('on', b.dataset.colour === colour);
  for (const b of document.querySelectorAll('[data-mode]'))
    b.classList.toggle('on', b.dataset.mode === mode);
}

// The markup below is a static template literal in build_preview.py and the only
// interpolated values are hex colours pulled from our own generated theme files,
// so innerHTML here carries no untrusted input.
function renderMock() {
  document.getElementById('mock').innerHTML = `
  <div style="min-height:100vh; background-image:linear-gradient(var(--ut-scrim),var(--ut-scrim)),var(--mock-wallpaper);
              background-size:cover; background-position:center;">
    <div id="header" style="display:flex; align-items:center; gap:14px; height:56px; padding:0 18px;
         background-color:var(--header-background-color); color:var(--header-text-color);
         border-bottom:1px solid var(--border-color); backdrop-filter:blur(14px) saturate(140%);">
      <b style="letter-spacing:.08em; font-size:13px;">AZUREDRAGON</b>
      <span style="font-size:12px; opacity:.85;">Main · Shares · Users · Settings · Plugins · Docker · Tools</span>
      <span style="margin-left:auto; font-size:12px; opacity:.85;">root@tower</span>
    </div>
    <div style="display:flex; gap:22px; padding:32px 32px 40px;">
      <div id="menu" style="width:186px; padding:12px; border-radius:var(--radius);
           background-color:var(--mild-background-color); border:1px solid var(--border-color);
           backdrop-filter:blur(14px) saturate(140%); color:var(--text-color); font-size:12.5px;">
        <div class="nav-item" style="padding:6px 8px; border-radius:6px; background:var(--hover-table-row-background-color);">Tổng quan</div>
        <div class="nav-item" style="padding:6px 8px;">Thư mục chia sẻ</div>
        <div class="nav-item" style="padding:6px 8px;">Người dùng</div>
        <div class="nav-item" style="padding:6px 8px;">Cài đặt</div>
        <div class="nav-item" style="padding:6px 8px;">Plugins</div>
        <div class="nav-item" style="padding:6px 8px;">Docker</div>
      </div>
      <div id="displaybox" style="flex:1; max-width:72%; padding:20px; border-radius:var(--radius);
           background-color:var(--mild-background-color); border:1px solid var(--border-color);
           box-shadow:var(--small-shadow); backdrop-filter:blur(14px) saturate(140%); color:var(--text-color);">
        <div style="font-size:15px; margin-bottom:10px;">Thư mục chia sẻ</div>
        <table class="tablesorter" style="width:100%; border-collapse:collapse; font-size:12.5px;">
          <thead><tr>
            <th style="text-align:left; padding:8px 10px; background-color:var(--table-header-background-color);
                border-bottom:1px solid var(--table-border-color); color:var(--alt-text-color);">Tên</th>
            <th style="text-align:left; padding:8px 10px; background-color:var(--table-header-background-color);
                border-bottom:1px solid var(--table-border-color); color:var(--alt-text-color);">Dung lượng</th>
            <th style="text-align:left; padding:8px 10px; background-color:var(--table-header-background-color);
                border-bottom:1px solid var(--table-border-color); color:var(--alt-text-color);">Trạng thái</th>
          </tr></thead>
          <tbody>
            <tr><td style="padding:8px 10px; border-bottom:1px solid var(--dynamix-tablesorter-tbody-row-border-color);">appdata</td>
                <td style="padding:8px 10px; border-bottom:1px solid var(--dynamix-tablesorter-tbody-row-border-color);">412 GB</td>
                <td style="padding:8px 10px; border-bottom:1px solid var(--dynamix-tablesorter-tbody-row-border-color);">
                  <a href="#" style="color:var(--link-text-color);">healthy</a></td></tr>
            <tr style="background-color:var(--dynamix-tablesorter-tbody-row-alt-bg-color);">
                <td style="padding:8px 10px; border-bottom:1px solid var(--dynamix-tablesorter-tbody-row-border-color);">Media</td>
                <td style="padding:8px 10px; border-bottom:1px solid var(--dynamix-tablesorter-tbody-row-border-color);">8.4 TB</td>
                <td style="padding:8px 10px; border-bottom:1px solid var(--dynamix-tablesorter-tbody-row-border-color);">
                  <a href="#" style="color:var(--link-text-color);">healthy</a></td></tr>
            <tr><td style="padding:8px 10px;">Backups</td><td style="padding:8px 10px;">1.2 TB</td>
                <td style="padding:8px 10px; color:var(--disabled-text-color);">sleeping</td></tr>
          </tbody>
        </table>
        <div style="display:flex; gap:8px; margin-top:14px; align-items:center;">
          <button style="font:inherit; font-size:12.5px; padding:6px 14px; border-radius:6px; cursor:pointer;
                  background-color:var(--button-background); border:1px solid var(--button-border);
                  color:var(--button-text-color);">Áp dụng</button>
          <input type="text" value="tower.local" style="font:inherit; font-size:12.5px; padding:6px 10px;
                  border-radius:6px; background-color:var(--input-bg-color); color:var(--text-color);
                  border:1px solid var(--input-border-color); width:180px;">
        </div>
      </div>
      <div style="flex:1; max-width:24%; align-self:flex-start; padding:16px; border-radius:var(--radius);
           background-color:var(--mild-background-color); border:1px solid var(--border-color);
           backdrop-filter:blur(14px) saturate(140%); color:var(--text-color); font-size:12.5px;">
        <div style="font-weight:600; margin-bottom:8px;">Trạng thái</div>
        <div style="color:var(--alt-text-color);">Array: <span style="color:var(--link-text-color);">Started</span></div>
        <div style="color:var(--alt-text-color); margin-top:4px;">Parity: hợp lệ</div>
        <div style="color:var(--alt-text-color); margin-top:4px;">Temp: 41 °C</div>
      </div>
    </div>
    <div id="footer" style="padding:10px 18px; font-size:12px; color:var(--footer-text);
         background-color:var(--footer-background-color); border-top:1px solid var(--border-color);">
      Unraid 7.3.5 · AzureDragon · theme: ${LABEL[colour]} ${mode}
    </div>
  </div>`;
}

function buildBar() {
  const bar = document.getElementById('bar');
  bar.innerHTML = '';
  for (const c of ORDER) {
    const b = document.createElement('button');
    b.textContent = LABEL[c]; b.dataset.colour = c;
    b.onclick = () => { colour = c; apply(); renderMock(); };
    bar.appendChild(b);
  }
  const sep = document.createElement('div'); sep.className = 'sep'; bar.appendChild(sep);
  for (const m of ['dark', 'light']) {
    const b = document.createElement('button');
    b.textContent = m === 'dark' ? 'Tối' : 'Sáng'; b.dataset.mode = m;
    b.onclick = () => { mode = m; apply(); renderMock(); };
    bar.appendChild(b);
  }
}

buildBar(); apply(); renderMock();
</script>
</body></html>"""

    html = (html
            .replace("__DATA__", json.dumps(data))
            .replace("__ORDER__", json.dumps(ORDER))
            .replace("__LABEL__", json.dumps(LABEL)))
    out = HERE / "preview.html"
    out.write_text(html, encoding="utf-8")
    print(f"{out}  {out.stat().st_size / 1024:.0f} KB  ({len(data)} themes)")


if __name__ == "__main__":
    main()
