import sys
import os
import json
import urllib.parse
from datetime import datetime
from PyQt6.QtCore import QUrl, Qt, QTimer
from PyQt6.QtGui import QIcon, QKeySequence, QShortcut, QPainter, QPolygonF, QColor, QPen, QPainterPath
from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout,
    QHBoxLayout, QLineEdit, QPushButton, QComboBox, QLabel,
    QProgressBar, QFileDialog, QDialog, QListWidget, QListWidgetItem,
    QScrollArea, QTextEdit, QMenu, QMessageBox
)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import (
    QWebEnginePage, QWebEngineProfile, QWebEngineSettings, QWebEngineUrlRequestInterceptor
)

APP_NAME = "Drimf Browser"
HOME_URL = "drimf://home"
SEARCH_PREFIX = "drimf://search"


def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


DATA_DIR = os.path.join(os.path.expanduser("~"), ".drimf_browser")
PROFILE_DIR = os.path.join(DATA_DIR, "profile")
CACHE_DIR = os.path.join(DATA_DIR, "cache")
os.makedirs(PROFILE_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

BOOKMARKS_FILE = os.path.join(DATA_DIR, "bookmarks.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")
DOWNLOADS_FILE = os.path.join(DATA_DIR, "downloads.json")
NOTES_FILE = os.path.join(DATA_DIR, "notes.txt")
SESSION_FILE = os.path.join(DATA_DIR, "session.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")

BLOCKED_DOMAINS = (
    "doubleclick.net", "googlesyndication.com", "adservice.google.com",
    "googletagmanager.com", "mc.yandex.ru/metrika", "top-fwz1.mail.ru",
    "adnxs.com", "criteo.com", "taboola.com", "outbrain.com"
)

THEMES = {
    "dark": {
        "bg": "#0b0b0d", "bar": "#141418", "btn": "#1f1f26", "btn_hover": "#2d2d38",
        "text": "#f4f4f5", "input": "#09090b", "accent": "#6366f1", "border": "#27272a",
        "btn_text": "#f4f4f5",
        "back": "←", "fwd": "→", "reload": "↻", "stop": "✕", "home": "⌂", "newtab": "+",
        "history": "История", "downloads": "Загрузки", "badge": "DRIMF OLED"
    },
    "light": {
        "bg": "#f4f4f5", "bar": "#ffffff", "btn": "#e4e4e7", "btn_hover": "#d4d4d8",
        "text": "#18181b", "input": "#f4f4f5", "accent": "#2563eb", "border": "#d4d4d8",
        "btn_text": "#18181b",
        "back": "←", "fwd": "→", "reload": "↻", "stop": "✕", "home": "⌂", "newtab": "+",
        "history": "История", "downloads": "Загрузки", "badge": "DRIMF LIGHT"
    },
    "initial-d": {
        "bg": "#0a0a0a", "bar": "#111111", "btn": "#f5f5f5", "btn_hover": "#dc2626",
        "text": "#f5f5f5", "input": "#161616", "accent": "#dc2626", "border": "#dc2626",
        "btn_text": "#0a0a0a",
        "back": "◀ Drift", "fwd": "Boost ▶", "reload": "↻ Rev", "stop": "■ Brake",
        "home": "Akina", "newtab": "+Stage", "history": "Заезды", "downloads": "Детали",
        "badge": "AE86 藤原とうふ店"
    }
}


class DrimfInterceptor(QWebEngineUrlRequestInterceptor):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.block_ads = True

    def interceptRequest(self, info):
        if not self.block_ads:
            return
        url = info.requestUrl().toString().lower()
        if any(domain in url for domain in BLOCKED_DOMAINS):
            info.block(True)


def build_ae86_svg(accent: str) -> str:
    return f"""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 100" width="280" height="100">
      <defs>
        <linearGradient id="bodyGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#ffffff"/>
          <stop offset="58%" stop-color="#e5e7eb"/>
          <stop offset="60%" stop-color="#18181b"/>
          <stop offset="100%" stop-color="#09090b"/>
        </linearGradient>
        <linearGradient id="glassGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#27272a"/>
          <stop offset="100%" stop-color="#09090b"/>
        </linearGradient>
        <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="3" result="blur"/>
          <feMerge>
            <feMergeNode in="blur"/>
            <feMergeNode in="SourceGraphic"/>
          </feMerge>
        </filter>
      </defs>
      <ellipse cx="140" cy="84" rx="116" ry="8" fill="#000000" opacity="0.55"/>
      <path d="M22,64 L32,48 L72,42 L106,20 L176,18 L224,38 L254,46 L260,64 L256,74 L26,74 Z"
            fill="url(#bodyGrad)" stroke="#d4d4d8" stroke-width="1.5" stroke-linejoin="round"/>
      <path d="M26,58 L258,58" stroke="{accent}" stroke-width="2.5" filter="url(#glow)"/>
      <path d="M84,41 L110,23 L142,22 L142,41 Z" fill="url(#glassGrad)" stroke="#52525b" stroke-width="1"/>
      <path d="M148,22 L173,21 L209,38 L148,41 Z" fill="url(#glassGrad)" stroke="#52525b" stroke-width="1"/>
      <line x1="145" y1="21" x2="145" y2="57" stroke="#18181b" stroke-width="2"/>
      <rect x="132" y="47" width="10" height="3" rx="1" fill="#18181b"/>
      <path d="M26,49 L44,47 L42,54 L24,55 Z" fill="#fef08a" filter="url(#glow)"/>
      <rect x="22" y="59" width="10" height="4" rx="1" fill="#f59e0b"/>
      <rect x="249" y="49" width="9" height="8" rx="1" fill="#dc2626" filter="url(#glow)"/>
      <text x="148" y="54" font-family="'Segoe UI', sans-serif" font-size="6.5"
            font-weight="700" fill="#e4e4e7" letter-spacing="0.6">藤原とうふ店</text>
      <g transform="translate(74, 72)">
        <circle r="17" fill="#0a0a0a" stroke="#27272a" stroke-width="2"/>
        <circle r="11" fill="#e4e4e7"/>
        <circle r="8.5" fill="#18181b"/>
        <g stroke="#d4d4d8" stroke-width="1.8">
          <line x1="-7" y1="0" x2="7" y2="0"/><line x1="0" y1="-7" x2="0" y2="7"/>
          <line x1="-5" y1="-5" x2="5" y2="5"/><line x1="-5" y1="5" x2="5" y2="-5"/>
        </g>
        <circle r="2.5" fill="{accent}"/>
      </g>
      <g transform="translate(206, 72)">
        <circle r="17" fill="#0a0a0a" stroke="#27272a" stroke-width="2"/>
        <circle r="11" fill="#e4e4e7"/>
        <circle r="8.5" fill="#18181b"/>
        <g stroke="#d4d4d8" stroke-width="1.8">
          <line x1="-7" y1="0" x2="7" y2="0"/><line x1="0" y1="-7" x2="0" y2="7"/>
          <line x1="-5" y1="-5" x2="5" y2="5"/><line x1="-5" y1="5" x2="5" y2="-5"/>
        </g>
        <circle r="2.5" fill="{accent}"/>
      </g>
    </svg>
    """.strip()


def build_home_html(theme_key: str, bookmarks: list, engine: str) -> str:
    t = THEMES.get(theme_key, THEMES["initial-d"])
    accent = t["accent"]
    is_ae86 = theme_key == "initial-d"
    ae86_uri = "data:image/svg+xml;utf8," + urllib.parse.quote(build_ae86_svg(accent))

    subtitle = (
        "AE86 藤原とうふ店 • DRIMF ENGINE" if is_ae86
        else ("DRIMF BROWSER • LIGHT" if theme_key == "light" else "DRIMF BROWSER • OLED")
    )
    placeholder = "Поиск Drimf или !yt / !gh / !ya / !calc…"

    stage_html = (
        f"""
        <div class="stage" id="stage">
          <div class="scan-bar"></div>
          <div class="layer active" id="clockLayer">
            <div class="clock" id="clock" data-digits="00:00">00:00</div>
          </div>
          <div class="layer" id="carLayer">
            <img class="ae86-img" src="{ae86_uri}" alt="AE86">
          </div>
        </div>
        """
        if is_ae86
        else '<div class="clock-solo" id="clock">00:00</div>'
    )

    tiles = []
    for bm in bookmarks[:8]:
        if not isinstance(bm, dict) or "url" not in bm:
            continue
        title = (bm.get("title") or bm["url"]).replace("<", "&lt;").replace(">", "&gt;")
        url = bm["url"].replace('"', "&quot;")
        letter = (title[:1] or "★").upper()
        tiles.append(f"""
        <a class="tile" href="{url}">
          <div class="tile-icon">{letter}</div>
          <div class="tile-title">{title}</div>
        </a>""")

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: {t['bg']}; color: {t['text']};
    font-family: 'Segoe UI', system-ui, sans-serif;
    min-height: 100vh; display: flex; flex-direction: column;
    align-items: center; justify-content: center; padding: 28px; overflow: hidden;
  }}
  .stage {{
    position: relative; width: 360px; height: 112px;
    display: flex; align-items: center; justify-content: center; margin-bottom: 10px;
  }}
  .layer {{
    position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
    opacity: 0; pointer-events: none;
  }}
  .layer.active {{ opacity: 1; pointer-events: auto; }}
  .clock, .clock-solo {{
    font-size: 68px; font-weight: 800; font-family: 'Courier New', monospace;
    letter-spacing: 5px; text-shadow: 2px 0 {accent}, -2px 0 #22d3ee;
  }}
  .clock-solo {{ margin-bottom: 10px; }}
  .ae86-img {{ height: 96px; filter: drop-shadow(0 0 12px {accent}); }}
  .scan-bar {{
    position: absolute; left: -12%; width: 124%; height: 2px; top: 0; opacity: 0; z-index: 10;
    background: linear-gradient(90deg, transparent, #22d3ee 25%, {accent} 50%, #f5f5f5 75%, transparent);
    box-shadow: 0 0 10px {accent}; pointer-events: none;
  }}
  .glitch-now .layer {{ opacity: 1; animation: cp-jitter 0.14s steps(2) infinite; }}
  .glitch-now .scan-bar {{ opacity: 1; animation: cp-sweep 0.42s linear forwards; }}
  @keyframes cp-sweep {{ 0% {{ top: 0%; }} 100% {{ top: 100%; }} }}
  @keyframes cp-jitter {{
    0% {{ transform: translate(-4px, 2px) skewX(-8deg); }}
    50% {{ transform: translate(5px, -3px) skewX(9deg); }}
    100% {{ transform: translate(-2px, -1px) skewX(-4deg); }}
  }}
  .subtitle {{
    font-size: 12px; font-weight: 700; letter-spacing: 3px; color: {accent};
    margin-bottom: 24px; text-transform: uppercase;
  }}
  .search {{ width: 100%; max-width: 580px; display: flex; gap: 8px; margin-bottom: 30px; }}
  .search-field {{ flex: 1; display: flex; }}
  .search input {{
    width: 100%; background: {t['input']}; color: {t['text']};
    border: 2px solid {t['border']}; border-radius: 10px; padding: 13px 16px; font-size: 15px; outline: none;
  }}
  .search input:focus {{ border-color: {accent}; }}
  .search-btn {{
    width: 58px; min-width: 58px; border: none; border-radius: 10px;
    background: {accent}; cursor: pointer; display: flex; align-items: center; justify-content: center;
  }}
  .loupe-mask {{
    width: 56px; height: 50px; background: {t['bg']};
    -webkit-mask: url(#loupe-cutout); mask: url(#loupe-cutout);
  }}
  .search--initial-d {{ gap: 6px; }}
  .search--initial-d .search-field {{
    transform: skewX(-12deg); background: {t['input']}; border: 2px solid {accent}; border-radius: 0;
  }}
  .search--initial-d input {{
    border: none; border-radius: 0; background: transparent; transform: skewX(12deg); padding: 13px 18px;
  }}
  .search--initial-d .search-btn {{
    border-radius: 0; transform: skewX(-12deg); background: {t['bg']}; border: 2px solid {accent};
  }}
  .search--initial-d .loupe-mask {{ transform: skewX(12deg); background: {accent}; }}
  .tiles {{
    width: 100%; max-width: 660px;
    display: grid; grid-template-columns: repeat(auto-fill, minmax(124px, 1fr)); gap: 12px;
  }}
  .tile {{
    background: {t['bar']}; border: 1px solid {t['border']}; border-radius: 12px;
    padding: 16px 12px; text-decoration: none; color: {t['text']};
    display: flex; flex-direction: column; align-items: center; gap: 8px;
  }}
  .tile:hover {{ border-color: {accent}; transform: translateY(-2px); }}
  .tile-icon {{
    width: 40px; height: 40px; border-radius: 10px; background: {accent}; color: #fff;
    display: flex; align-items: center; justify-content: center; font-weight: 800;
  }}
  .tile-title {{
    font-size: 12px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%;
  }}
  .meta {{ margin-top: 18px; font-size: 11px; opacity: 0.7; }}
</style>
</head>
<body>
  <svg width="0" height="0" style="position:absolute" aria-hidden="true">
    <defs>
      <mask id="loupe-cutout" maskUnits="userSpaceOnUse" x="0" y="0" width="56" height="50">
        <rect x="0" y="0" width="56" height="50" fill="#ffffff"/>
        <circle cx="26" cy="23" r="9.5" fill="none" stroke="#000000" stroke-width="3.2"/>
        <line x1="33" y1="30" x2="41" y2="38" stroke="#000000" stroke-width="3.4" stroke-linecap="round"/>
      </mask>
    </defs>
  </svg>
  {stage_html}
  <div class="subtitle">{subtitle}</div>
  <form class="search search--{theme_key}" onsubmit="go(event)">
    <div class="search-field">
      <input id="q" type="text" placeholder="{placeholder}" autofocus />
    </div>
    <button type="submit" class="search-btn" aria-label="Найти">
      <span class="loupe-mask"></span>
    </button>
  </form>
  <div class="tiles">{''.join(tiles)}</div>
  <div class="meta">Движок: {engine} • Локальный индекс Drimf активен</div>
<script>
  const clockEl = document.getElementById("clock");
  function realTime() {{
    const d = new Date();
    return String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
  }}
  let glitching = false;
  function renderClock() {{
    if (glitching) return;
    const t = realTime();
    clockEl.textContent = t;
    if (clockEl.dataset) clockEl.dataset.digits = t;
  }}
  renderClock();
  setInterval(renderClock, 1000);

  const ENABLE_AE86 = {str(is_ae86).lower()};
  if (ENABLE_AE86) {{
    const stage = document.getElementById("stage");
    const clockLayer = document.getElementById("clockLayer");
    const carLayer = document.getElementById("carLayer");
    let showCar = false;
    setInterval(() => {{
      glitching = true;
      stage.classList.add("glitch-now");
      const scramble = setInterval(() => {{
        const r = () => Math.floor(Math.random() * 10);
        const s = `${{r()}}${{r()}}:${{r()}}${{r()}}`;
        clockEl.textContent = s;
        clockEl.dataset.digits = s;
      }}, 45);
      setTimeout(() => {{
        clearInterval(scramble);
        showCar = !showCar;
        clockLayer.classList.toggle("active", !showCar);
        carLayer.classList.toggle("active", showCar);
        stage.classList.remove("glitch-now");
        glitching = false;
        renderClock();
      }}, 420);
    }}, 3000);
  }}

  function go(e) {{
    e.preventDefault();
    const v = document.getElementById("q").value.trim();
    if (!v) return;
    window.location.href = "drimf://search?q=" + encodeURIComponent(v);
  }}
</script>
</body>
</html>"""


def build_search_html(query: str, bookmarks: list, history: list, theme_key: str, engine: str) -> str:
    t = THEMES.get(theme_key, THEMES["initial-d"])
    q_low = query.lower()
    matches = []
    seen = set()
    for item in (bookmarks + history):
        if not isinstance(item, dict) or "url" not in item:
            continue
        title = item.get("title") or item["url"]
        url = item["url"]
        if url in seen:
            continue
        if not q_low or q_low in title.lower() or q_low in url.lower():
            seen.add(url)
            matches.append((title, url))

    cards = "".join(
        f'<a class="card" href="{u.replace(chr(34), "&quot;")}">'
        f'<div class="title">{title.replace("<", "&lt;")}</div>'
        f'<div class="url">{u.replace("<", "&lt;")}</div></a>'
        for title, u in matches[:20]
    ) or '<div class="empty">В локальной базе Drimf совпадений нет.</div>'

    enc_q = urllib.parse.quote(query)
    if engine == "yandex":
        ext_url = f"https://ya.ru/search/?text={enc_q}"
    elif engine == "duckduckgo":
        ext_url = f"https://duckduckgo.com/?q={enc_q}"
    else:
        ext_url = f"https://www.google.com/search?q={enc_q}"

    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><style>
  body {{ background:{t['bg']}; color:{t['text']}; font-family:'Segoe UI',sans-serif; padding:28px; }}
  .top {{ display:flex; gap:12px; align-items:center; flex-wrap:wrap; margin-bottom:22px; }}
  .badge {{ background:{t['accent']}; color:#fff; padding:6px 12px; border-radius:8px; font-weight:800; }}
  .btn {{ background:{t['bar']}; color:{t['text']}; border:1px solid {t['border']}; padding:8px 14px; border-radius:8px; text-decoration:none; font-weight:700; }}
  .card {{ display:block; background:{t['bar']}; border:1px solid {t['border']}; border-radius:10px; padding:14px 16px; margin-bottom:10px; text-decoration:none; color:{t['text']}; }}
  .card:hover {{ border-color:{t['accent']}; }}
  .title {{ font-weight:700; margin-bottom:4px; }}
  .url {{ font-size:12px; opacity:0.75; }}
</style></head><body>
  <div class="top">
    <div class="badge">DRIMF SEARCH</div>
    <div>Запрос: <b>{query.replace("<", "&lt;")}</b></div>
    <a class="btn" href="{ext_url}">Искать в вебе ({engine})</a>
    <a class="btn" href="drimf://home">На табло</a>
  </div>
  {cards}
</body></html>"""


class SkewAddressBar(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.skew_enabled = False
        self.accent = "#dc2626"
        self.fill_color = "#161616"
        self.setTextMargins(12, 2, 12, 2)

    def set_skew(self, enabled: bool, fill_color: str, accent: str):
        self.skew_enabled = enabled
        self.fill_color = fill_color
        self.accent = accent
        self.setTextMargins(18 if enabled else 10, 2, 18 if enabled else 10, 2)
        self.update()

    def paintEvent(self, event):
        if not self.skew_enabled:
            super().paintEvent(event)
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        shift = 8.0
        poly = QPolygonF([
            QPointF(r.left() + shift, r.top()),
            QPointF(r.right(), r.top()),
            QPointF(r.right() - shift, r.bottom()),
            QPointF(r.left(), r.bottom()),
        ])
        painter.setBrush(QColor(self.fill_color))
        painter.setPen(QPen(QColor(self.accent), 2))
        painter.drawPolygon(poly)
        painter.end()
        super().paintEvent(event)


class LoupeCutoutButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.skew_enabled = False
        self.bg_color = "#0a0a0a"
        self.accent = "#dc2626"
        self.setFixedSize(50, 32)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_style(self, skew: bool, bg_color: str, accent: str):
        self.skew_enabled = skew
        self.bg_color = bg_color
        self.accent = accent
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        if self.skew_enabled:
            shift = 7.0
            poly = QPolygonF([
                QPointF(r.left() + shift, r.top()),
                QPointF(r.right(), r.top()),
                QPointF(r.right() - shift, r.bottom()),
                QPointF(r.left(), r.bottom()),
            ])
            painter.setBrush(QColor(self.bg_color))
            painter.setPen(QPen(QColor(self.accent), 2))
            painter.drawPolygon(poly)
            loupe_color = QColor(self.accent)
        else:
            painter.setBrush(QColor(self.accent))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(r, 6, 6)
            loupe_color = QColor(self.bg_color)

        cx, cy = r.center().x() - 1.5, r.center().y() - 1.5
        painter.setPen(QPen(loupe_color, 2.3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QPointF(cx, cy), 6.2, 6.2)
        painter.drawLine(QPointF(cx + 4.5, cy + 4.5), QPointF(cx + 10.5, cy + 10.5))
        painter.end()


def load_json(path, default):
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if type(default) is type(data):
                    return data
    except Exception:
        pass
    return default


def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


class BrowserPage(QWebEnginePage):
    def __init__(self, window, profile, parent=None):
        super().__init__(profile, parent)
        self.browser_window = window

    def createWindow(self, _type):
        return self.browser_window.add_tab("about:blank", "Новая вкладка").page()


class BrowserTab(QWebEngineView):
    def __init__(self, window, profile):
        super().__init__()
        self.is_loading = False
        self.setPage(BrowserPage(window, profile, self))


class DrimfBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        icon_file = resource_path("icon.ico")
        if os.path.exists(icon_file):
            self.setWindowIcon(QIcon(icon_file))

        self.bookmarks = load_json(BOOKMARKS_FILE, [
            {"title": "Яндекс", "url": "https://ya.ru"},
            {"title": "YouTube", "url": "https://www.youtube.com"},
            {"title": "GitHub", "url": "https://github.com"},
            {"title": "Roblox", "url": "https://www.roblox.com"},
        ])
        self.history = load_json(HISTORY_FILE, [])
        self.downloads = load_json(DOWNLOADS_FILE, [])
        self.settings = load_json(SETTINGS_FILE, {
            "theme": "initial-d",
            "engine": "yandex",
            "block_ads": True,
            "width": 1320,
            "height": 840,
        })

        self.current_theme = self.settings.get("theme", "initial-d")
        if self.current_theme not in THEMES:
            self.current_theme = "initial-d"
        self.search_engine = self.settings.get("engine", "yandex")

        # Постоянный профиль браузера (сохраняет куки, кэш, авторизации, localStorage)
        self.profile = QWebEngineProfile("DrimfProfile", self)
        self.profile.setPersistentStoragePath(PROFILE_DIR)
        self.profile.setCachePath(CACHE_DIR)
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)
        self.interceptor = DrimfInterceptor(self)
        self.interceptor.block_ads = bool(self.settings.get("block_ads", True))
        self.profile.setUrlRequestInterceptor(self.interceptor)
        self.profile.downloadRequested.connect(self.on_download_requested)

        s = self.profile.settings()
        s.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
        s.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        s.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)

        self.resize(
            max(860, int(self.settings.get("width", 1320) or 1320)),
            max(620, int(self.settings.get("height", 840) or 840)),
        )

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.toolbar = QWidget()
        nav = QHBoxLayout(self.toolbar)
        nav.setContentsMargins(8, 6, 8, 6)
        nav.setSpacing(5)

        self.btn_back = QPushButton("←")
        self.btn_fwd = QPushButton("→")
        self.btn_reload = QPushButton("↻")
        self.btn_home = QPushButton("⌂")
        self.btn_newtab = QPushButton("+")
        self.btn_bookmark = QPushButton("☆")
        self.btn_mute = QPushButton("🔊")
        self.btn_mute.setToolTip("Звук вкладки")
        self.btn_tools = QPushButton("Яндекс-тулзы")
        self.btn_history = QPushButton("История")
        self.btn_downloads = QPushButton("Загрузки")
        self.sec_label = QLabel("⚡")
        self.url_bar = SkewAddressBar()
        self.url_bar.setPlaceholderText("Поиск Drimf или адрес сайта...")
        self.btn_search = LoupeCutoutButton()
        self.badge = QLabel()

        self.engine_box = QComboBox()
        self.engine_box.addItem("Drimf + Яндекс", "yandex")
        self.engine_box.addItem("Drimf + DuckDuckGo", "duckduckgo")
        self.engine_box.addItem("Drimf + Google", "google")
        e_idx = self.engine_box.findData(self.search_engine)
        if e_idx != -1:
            self.engine_box.setCurrentIndex(e_idx)

        self.theme_box = QComboBox()
        self.theme_box.addItem("Чёрная OLED", "dark")
        self.theme_box.addItem("Белая", "light")
        self.theme_box.addItem("Initial D (AE86)", "initial-d")
        t_idx = self.theme_box.findData(self.current_theme)
        if t_idx != -1:
            self.theme_box.setCurrentIndex(t_idx)

        for w in [
            self.btn_back, self.btn_fwd, self.btn_reload, self.btn_home,
            self.sec_label, self.url_bar, self.btn_search, self.btn_bookmark,
            self.btn_mute, self.btn_newtab, self.btn_tools, self.btn_history,
            self.btn_downloads, self.badge, self.engine_box, self.theme_box
        ]:
            nav.addWidget(w)

        self.progress = QProgressBar()
        self.progress.setMaximumHeight(3)
        self.progress.setTextVisible(False)
        self.progress.hide()

        self.bm_scroll = QScrollArea()
        self.bm_scroll.setWidgetResizable(True)
        self.bm_scroll.setMaximumHeight(34)
        self.bm_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.bm_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.bm_container = QWidget()
        self.bm_layout = QHBoxLayout(self.bm_container)
        self.bm_layout.setContentsMargins(8, 2, 8, 2)
        self.bm_layout.setSpacing(6)
        self.bm_layout.addStretch()
        self.bm_scroll.setWidget(self.bm_container)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.on_tab_changed)

        main_layout.addWidget(self.toolbar)
        main_layout.addWidget(self.progress)
        main_layout.addWidget(self.bm_scroll)
        main_layout.addWidget(self.tabs)

        self.btn_back.clicked.connect(lambda: self.current_browser() and self.current_browser().back())
        self.btn_fwd.clicked.connect(lambda: self.current_browser() and self.current_browser().forward())
        self.btn_reload.clicked.connect(self.reload_or_stop)
        self.btn_home.clicked.connect(self.go_home)
        self.btn_newtab.clicked.connect(self.add_home_tab)
        self.btn_bookmark.clicked.connect(self.toggle_bookmark)
        self.btn_mute.clicked.connect(self.toggle_mute)
        self.btn_tools.clicked.connect(self.open_tools_menu)
        self.btn_history.clicked.connect(self.show_history)
        self.btn_downloads.clicked.connect(self.show_downloads)
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        self.btn_search.clicked.connect(self.navigate_to_url)
        self.engine_box.currentIndexChanged.connect(self.on_engine_change)
        self.theme_box.currentIndexChanged.connect(self.on_theme_change)

        self.setup_shortcuts()
        self.apply_theme(self.current_theme)
        self.refresh_bookmarks_bar()
        self.restore_session()

    def setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+T"), self).activated.connect(self.add_home_tab)
        QShortcut(QKeySequence("Ctrl+W"), self).activated.connect(lambda: self.close_tab(self.tabs.currentIndex()))
        QShortcut(QKeySequence("Ctrl+L"), self).activated.connect(lambda: (self.url_bar.setFocus(), self.url_bar.selectAll()))
        QShortcut(QKeySequence("Ctrl+R"), self).activated.connect(self.reload_or_stop)
        QShortcut(QKeySequence("F5"), self).activated.connect(self.reload_or_stop)
        QShortcut(QKeySequence("Ctrl+H"), self).activated.connect(self.show_history)
        QShortcut(QKeySequence("Ctrl+D"), self).activated.connect(self.toggle_bookmark)
        QShortcut(QKeySequence("Ctrl+Shift+T"), self).activated.connect(self.restore_session)
        QShortcut(QKeySequence("F11"), self).activated.connect(lambda: self.showNormal() if self.isFullScreen() else self.showFullScreen())

    def current_browser(self):
        w = self.tabs.currentWidget()
        return w if isinstance(w, BrowserTab) else None

    def add_tab(self, url=HOME_URL, label="Новая вкладка"):
        browser = BrowserTab(self, self.profile)
        idx = self.tabs.addTab(browser, label)
        self.tabs.setCurrentIndex(idx)

        browser.loadStarted.connect(lambda b=browser: self.on_load_started(b))
        browser.urlChanged.connect(lambda qurl, b=browser: self.on_url_changed(qurl, b))
        browser.titleChanged.connect(lambda title, b=browser: self.on_title_changed(title, b))
        browser.iconChanged.connect(lambda icon, b=browser: self.on_icon_changed(icon, b))
        browser.loadProgress.connect(lambda p, b=browser: self.on_load_progress(p, b))
        browser.loadFinished.connect(lambda ok, b=browser: self.on_load_finished(ok, b))

        self.open_target(browser, url)
        return browser

    def add_home_tab(self):
        return self.add_tab(HOME_URL, "Табло Drimf")

    def open_target(self, browser, target: str):
        if not browser:
            return
        if target == HOME_URL or target == "about:blank":
            browser.setHtml(build_home_html(self.current_theme, self.bookmarks, self.search_engine), QUrl(HOME_URL))
        elif target.startswith(SEARCH_PREFIX):
            parsed = urllib.parse.urlparse(target)
            q = urllib.parse.parse_qs(parsed.query).get("q", [""])[0]
            self.open_search_page(browser, q)
        else:
            browser.setUrl(QUrl(target))

    def open_search_page(self, browser, query: str):
        q = query.strip()
        low = q.lower()
        if low.startswith("!yt "):
            browser.setUrl(QUrl("https://www.youtube.com/results?search_query=" + urllib.parse.quote(q[4:].strip())))
            return
        if low.startswith("!gh "):
            browser.setUrl(QUrl("https://github.com/search?q=" + urllib.parse.quote(q[4:].strip())))
            return
        if low.startswith("!ya "):
            browser.setUrl(QUrl("https://ya.ru/search/?text=" + urllib.parse.quote(q[4:].strip())))
            return
        if low.startswith("!ddg "):
            browser.setUrl(QUrl("https://duckduckgo.com/?q=" + urllib.parse.quote(q[5:].strip())))
            return
        if low.startswith("!calc "):
            expr = q[6:].strip()
            safe = "".join(c for c in expr if c in "0123456789+-*/(). ")
            try:
                res = str(eval(safe, {"__builtins__": {}}, {}))
            except Exception:
                res = "Ошибка выражения"
            html = f"<html><body style='background:#0a0a0a;color:#f5f5f5;font-family:sans-serif;padding:40px'><h2>Drimf Calc</h2><p style='font-size:32px;color:#dc2626'>{res}</p><a href='drimf://home' style='color:#fff'>Назад</a></body></html>"
            browser.setHtml(html, QUrl(f"{SEARCH_PREFIX}?q={urllib.parse.quote(q)}"))
            return

        html = build_search_html(q, self.bookmarks, self.history, self.current_theme, self.search_engine)
        browser.setHtml(html, QUrl(f"{SEARCH_PREFIX}?q={urllib.parse.quote(q)}"))

    def close_tab(self, idx: int):
        if idx < 0 or self.tabs.count() <= 1:
            return
        w = self.tabs.widget(idx)
        self.tabs.removeTab(idx)
        if w:
            w.stop()
            w.deleteLater()

    def reload_or_stop(self):
        b = self.current_browser()
        if not b:
            return
        u = b.url().toString()
        if u == HOME_URL:
            self.open_target(b, HOME_URL)
        elif u.startswith(SEARCH_PREFIX):
            self.open_target(b, u)
        elif b.is_loading:
            b.stop()
        else:
            b.reload()

    def go_home(self):
        self.open_target(self.current_browser(), HOME_URL)

    def navigate_to_url(self):
        b = self.current_browser()
        if not b:
            return
        text = self.url_bar.text().strip()
        if not text:
            return
        if text == HOME_URL:
            self.open_target(b, HOME_URL)
        elif text.startswith(("http://", "https://", "file://")):
            b.setUrl(QUrl(text))
        elif text.startswith("localhost") or ("." in text and " " not in text):
            scheme = "http://" if text.startswith("localhost") else "https://"
            b.setUrl(QUrl(scheme + text))
        else:
            self.open_search_page(b, text)

    def toggle_mute(self):
        b = self.current_browser()
        if not b:
            return
        muted = not b.page().isAudioMuted()
        b.page().setAudioMuted(muted)
        self.btn_mute.setText("🔇" if muted else "🔊")

    def open_tools_menu(self):
        menu = QMenu(self)
        act_tr_ya = menu.addAction("Перевести страницу (Яндекс Переводчик)")
        act_notes = menu.addAction("Заметки Drimf")
        act_shot = menu.addAction("Скриншот вкладки")
        act_ads = menu.addAction("Блокировщик рекламы: " + ("ВКЛ" if self.interceptor.block_ads else "ВЫКЛ"))
        menu.addSeparator()
        act_export = menu.addAction("Экспорт базы (JSON)")
        act_import = menu.addAction("Импорт базы (JSON)")

        chosen = menu.exec(self.btn_tools.mapToGlobal(self.btn_tools.rect().bottomLeft()))
        b = self.current_browser()
        if chosen == act_tr_ya and b:
            cur_url = b.url().toString()
            if cur_url.startswith("http"):
                b.setUrl(QUrl("https://translate.yandex.ru/translate?url=" + urllib.parse.quote(cur_url)))
        elif chosen == act_notes:
            self.show_notes()
        elif chosen == act_shot and b:
            path, _ = QFileDialog.getSaveFileName(self, "Сохранить скриншот", "drimf_shot.png", "PNG (*.png)")
            if path:
                b.grab().save(path, "PNG")
        elif chosen == act_ads:
            self.interceptor.block_ads = not self.interceptor.block_ads
            self.settings["block_ads"] = self.interceptor.block_ads
            save_json(SETTINGS_FILE, self.settings)
        elif chosen == act_export:
            path, _ = QFileDialog.getSaveFileName(self, "Экспорт профиля", "drimf_backup.json", "JSON (*.json)")
            if path:
                save_json(path, {
                    "bookmarks": self.bookmarks,
                    "history": self.history,
                    "settings": self.settings,
                })
        elif chosen == act_import:
            path, _ = QFileDialog.getOpenFileName(self, "Импорт профиля", "", "JSON (*.json)")
            if path:
                data = load_json(path, {})
                if isinstance(data.get("bookmarks"), list):
                    self.bookmarks = data["bookmarks"]
                    save_json(BOOKMARKS_FILE, self.bookmarks)
                    self.refresh_bookmarks_bar()
                if isinstance(data.get("history"), list):
                    self.history = data["history"]
                    save_json(HISTORY_FILE, self.history)

    def show_notes(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Заметки Drimf")
        dlg.resize(540, 380)
        lay = QVBoxLayout(dlg)
        area = QTextEdit()
        if os.path.exists(NOTES_FILE):
            with open(NOTES_FILE, "r", encoding="utf-8") as f:
                area.setPlainText(f.read())
        btn = QPushButton("Сохранить")
        def save_n():
            with open(NOTES_FILE, "w", encoding="utf-8") as f:
                f.write(area.toPlainText())
            dlg.accept()
        btn.clicked.connect(save_n)
        lay.addWidget(area)
        lay.addWidget(btn)
        dlg.exec()

    def sync_reload_button(self, browser):
        t = THEMES[self.current_theme]
        self.btn_reload.setText(t["stop"] if (browser and browser.is_loading) else t["reload"])

    def on_load_started(self, browser):
        browser.is_loading = True
        if browser == self.current_browser():
            self.sync_reload_button(browser)

    def on_url_changed(self, qurl: QUrl, browser):
        if browser == self.current_browser():
            s = qurl.toString()
            self.url_bar.setText("" if s == HOME_URL else s)
            self.update_bookmark_star(s)
            self.btn_mute.setText("🔇" if browser.page().isAudioMuted() else "🔊")

    def on_tab_changed(self, idx: int):
        b = self.tabs.widget(idx)
        if isinstance(b, BrowserTab):
            s = b.url().toString()
            self.url_bar.setText("" if s == HOME_URL else s)
            self.update_bookmark_star(s)
            self.sync_reload_button(b)
            self.btn_mute.setText("🔇" if b.page().isAudioMuted() else "🔊")
            self.progress.setVisible(b.is_loading)

    def on_title_changed(self, title: str, browser):
        idx = self.tabs.indexOf(browser)
        if idx != -1:
            short = (title[:18] + "…") if len(title) > 18 else title
            self.tabs.setTabText(idx, short or "Вкладка")
            self.tabs.setTabToolTip(idx, title or "")

    def on_icon_changed(self, icon: QIcon, browser):
        idx = self.tabs.indexOf(browser)
        if idx != -1:
            self.tabs.setTabIcon(idx, icon)

    def on_load_progress(self, p: int, browser):
        if browser == self.current_browser():
            if 0 < p < 100:
                self.progress.setValue(p)
                self.progress.show()
            else:
                self.progress.hide()

    def on_load_finished(self, ok: bool, browser):
        browser.is_loading = False
        if browser == self.current_browser():
            self.progress.hide()
            self.sync_reload_button(browser)
        if not ok:
            return
        url = browser.url().toString()
        if not url.startswith("http"):
            return
        title = browser.title() or url
        last = self.history[0].get("url") if (self.history and isinstance(self.history[0], dict)) else None
        if last != url:
            self.history.insert(0, {"title": title, "url": url, "time": datetime.now().strftime("%d.%m %H:%M")})
            self.history = self.history[:250]
            save_json(HISTORY_FILE, self.history)

    def update_bookmark_star(self, url: str):
        is_bm = any(isinstance(b, dict) and b.get("url") == url for b in self.bookmarks)
        self.btn_bookmark.setText("★" if is_bm else "☆")

    def toggle_bookmark(self):
        b = self.current_browser()
        if not b:
            return
        url = b.url().toString()
        if not url.startswith("http"):
            return
        exists = any(isinstance(item, dict) and item.get("url") == url for item in self.bookmarks)
        if exists:
            self.bookmarks = [item for item in self.bookmarks if not (isinstance(item, dict) and item.get("url") == url)]
        else:
            self.bookmarks.append({"title": (b.title() or url)[:24], "url": url})
        save_json(BOOKMARKS_FILE, self.bookmarks)
        self.update_bookmark_star(url)
        self.refresh_bookmarks_bar()
        if url == HOME_URL:
            self.open_target(b, HOME_URL)

    def refresh_bookmarks_bar(self):
        while self.bm_layout.count():
            item = self.bm_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for bm in self.bookmarks:
            if not isinstance(bm, dict) or "url" not in bm:
                continue
            title = bm.get("title") or bm["url"]
            url = bm["url"]
            btn = QPushButton(title)
            btn.setToolTip(url)
            btn.setProperty("bookmarkBtn", True)
            btn.clicked.connect(lambda _=False, u=url: self.current_browser() and self.current_browser().setUrl(QUrl(u)))
            self.bm_layout.addWidget(btn)
        self.bm_layout.addStretch()

    def show_history(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("История")
        dlg.resize(640, 420)
        lay = QVBoxLayout(dlg)
        lst = QListWidget()
        for e in self.history:
            if isinstance(e, dict) and "url" in e:
                it = QListWidgetItem(f"[{e.get('time','')}] {e.get('title') or e['url']} — {e['url']}")
                it.setData(Qt.ItemDataRole.UserRole, e["url"])
                lst.addItem(it)
        lst.itemDoubleClicked.connect(lambda it: (self.add_tab(it.data(Qt.ItemDataRole.UserRole), "Вкладка"), dlg.accept()))
        btn = QPushButton("Очистить")
        btn.clicked.connect(lambda: (self.history.clear(), save_json(HISTORY_FILE, self.history), lst.clear()))
        lay.addWidget(lst)
        lay.addWidget(btn)
        dlg.exec()

    def on_download_requested(self, download):
        suggested = download.suggestedFileName() or "file"
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить файл", suggested)
        if not path:
            download.cancel()
            return
        folder, filename = os.path.split(path)
        download.setDownloadDirectory(folder)
        download.setDownloadFileName(filename)
        download.accept()
        self.downloads.insert(0, {"name": filename, "path": path, "status": "Скачивается…"})
        save_json(DOWNLOADS_FILE, self.downloads[:100])
        download.isFinishedChanged.connect(lambda p=path: self._mark_done(p))

    def _mark_done(self, path):
        for d in self.downloads:
            if d["path"] == path:
                d["status"] = "Готово"
                break
        save_json(DOWNLOADS_FILE, self.downloads[:100])

    def show_downloads(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Загрузки")
        dlg.resize(560, 340)
        lay = QVBoxLayout(dlg)
        lst = QListWidget()
        for d in self.downloads:
            lst.addItem(f"{d['name']} — {d['status']} ({d['path']})")
        if not self.downloads:
            lst.addItem("Загрузок пока нет.")
        lay.addWidget(lst)
        dlg.exec()

    def on_engine_change(self):
        self.search_engine = self.engine_box.currentData()
        self.settings["engine"] = self.search_engine
        save_json(SETTINGS_FILE, self.settings)
        cur = self.current_browser()
        if cur and cur.url().toString() == HOME_URL:
            self.open_target(cur, HOME_URL)

    def on_theme_change(self):
        key = self.theme_box.currentData()
        self.apply_theme(key)
        self.settings["theme"] = key
        save_json(SETTINGS_FILE, self.settings)

    def apply_theme(self, key: str):
        t = THEMES[key]
        self.current_theme = key
        is_ae86 = key == "initial-d"
        self.btn_back.setText(t["back"])
        self.btn_fwd.setText(t["fwd"])
        self.btn_home.setText(t["home"])
        self.btn_newtab.setText(t["newtab"])
        self.btn_history.setText(t["history"])
        self.btn_downloads.setText(t["downloads"])
        self.badge.setText(t["badge"])
        self.sync_reload_button(self.current_browser())

        self.url_bar.set_skew(is_ae86, t["input"], t["accent"])
        self.btn_search.set_style(is_ae86, t["bg"], t["accent"])

        self.setStyleSheet(f"""
            QMainWindow, QWidget {{ background:{t['bg']}; color:{t['text']}; font-family:'Segoe UI',sans-serif; font-size:13px; }}
            QPushButton {{ background:{t['btn']}; color:{t['btn_text']}; border:1px solid {t['border']}; border-radius:4px; padding:5px 9px; font-weight:bold; }}
            QPushButton:hover {{ background:{t['btn_hover']}; color:#fff; }}
            QPushButton[bookmarkBtn="true"] {{ padding:2px 8px; font-size:12px; font-weight:normal; }}
            QLineEdit {{ background:{t['input']}; color:{t['text']}; border:{'none' if is_ae86 else f'1px solid {t["border"]}'}; border-radius:4px; padding:5px 10px; }}
            QComboBox {{ background:{t['btn']}; color:{t['btn_text']}; border:1px solid {t['border']}; border-radius:4px; padding:4px 8px; font-weight:bold; }}
            QTabBar::tab {{ background:{t['bar']}; color:{t['text']}; padding:6px 14px; border-right:1px solid {t['border']}; }}
            QTabBar::tab:selected {{ background:{t['accent']}; color:#fff; font-weight:bold; }}
            QProgressBar {{ background:{t['bar']}; border:none; }}
            QProgressBar::chunk {{ background:{t['accent']}; }}
            QScrollArea {{ background:{t['bar']}; border-bottom:1px solid {t['border']}; }}
            QLabel {{ color:{t['accent']}; font-weight:bold; padding:0 4px; }}
        """)

        cur = self.current_browser()
        if cur and cur.url().toString() == HOME_URL:
            self.open_target(cur, HOME_URL)

    def save_session(self):
        tabs_data = []
        for i in range(self.tabs.count()):
            w = self.tabs.widget(i)
            if isinstance(w, BrowserTab):
                u = w.url().toString() or HOME_URL
                tabs_data.append({"url": u, "title": self.tabs.tabText(i)})
        save_json(SESSION_FILE, {
            "active": self.tabs.currentIndex(),
            "tabs": tabs_data,
        })

    def restore_session(self):
        sess = load_json(SESSION_FILE, {})
        tabs = sess.get("tabs") if isinstance(sess, dict) else None
        if not tabs:
            self.add_home_tab()
            return
        for item in tabs:
            if isinstance(item, dict) and item.get("url"):
                self.add_tab(item["url"], item.get("title") or "Вкладка")
        active = int(sess.get("active", 0) or 0)
        if 0 <= active < self.tabs.count():
            self.tabs.setCurrentIndex(active)

    def closeEvent(self, event):
        self.save_session()
        if not self.isMaximized() and not self.isFullScreen():
            self.settings["width"] = self.width()
            self.settings["height"] = self.height()
            save_json(SETTINGS_FILE, self.settings)
        for i in range(self.tabs.count()):
            w = self.tabs.widget(i)
            if isinstance(w, BrowserTab):
                w.stop()
                w.deleteLater()
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = DrimfBrowser()
    win.show()
    sys.exit(app.exec())
