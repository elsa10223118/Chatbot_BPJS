import base64
import logging
from io import BytesIO
from pathlib import Path

import numpy as np
import streamlit as st
from PIL import Image

from src.predict import predict_intent

logger = logging.getLogger(__name__)

ASSISTANT_AVATAR = ":material/health_and_safety:"
USER_AVATAR = ":material/person:"
CHAT_PLACEHOLDER = "Ketik pertanyaan seputar BPJS Kesehatan..."

OPENING_MESSAGE = (
    "Halo! Selamat Datang di Sahabat BPJS.\n\n"
    "Ada yang bisa kami bantu? Silakan tanyakan informasi seputar BPJS Kesehatan."
)
FALLBACK_ANSWER = (
    "Maaf, pertanyaannya belum bisa saya pahami. Coba tulis pertanyaan seputar "
    "layanan BPJS Kesehatan, misalnya cara daftar peserta, iuran, atau cek "
    "status kepesertaan."
)
ERROR_ANSWER = (
    "Maaf, saya belum bisa memproses pertanyaan saat ini. Silakan coba beberapa "
    "saat lagi atau hubungi Care Center 165."
)

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
ASSET_SUFFIXES = (".png", ".png.jpeg", ".jpg", ".jpeg", ".webp")


def _asset_path(name: str) -> Path | None:
    for suffix in ASSET_SUFFIXES:
        path = ASSETS_DIR / f"{name}{suffix}"
        if path.is_file():
            return path
    return None


@st.cache_data(show_spinner=False)
def asset_uri(name: str) -> str:
    """Baca aset dari folder assets, buang latar hitam JPEG, lalu jadikan data URI."""
    path = _asset_path(name)
    if path is None:
        logger.warning("Aset tidak ditemukan: assets/%s.png", name)
        return ""
    try:
        with Image.open(path) as source:
            image = source.convert("RGB")
        pixels = np.asarray(image, dtype=np.float32)
        brightness = pixels.max(axis=2)
        alpha = np.clip((brightness - 20.0) / 65.0, 0.0, 1.0)
        safe_alpha = np.maximum(alpha, 1e-3)[..., None]
        rgb = np.where(
            alpha[..., None] > 0,
            np.clip(pixels / safe_alpha, 0.0, 255.0),
            0.0,
        )
        rgba = np.dstack(
            [rgb.astype(np.uint8), (alpha * 255.0).astype(np.uint8)]
        )
        processed = Image.fromarray(rgba, "RGBA")
        bbox = processed.getbbox()
        if bbox:
            processed = processed.crop(bbox)
        buffer = BytesIO()
        processed.save(buffer, format="PNG", optimize=True)
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    except (OSError, ValueError):
        logger.exception("Gagal memproses aset %s", path.name)
        return ""
    return f"data:image/png;base64,{encoded}"


def css_url(name: str) -> str:
    uri = asset_uri(name)
    return f'url("{uri}")' if uri else "none"

TOPICS = [
    {
        "id": "pendaftaran",
        "title": "Pendaftaran Peserta",
        "asset": "pendaftaran",
        "prompt": "Bagaimana cara mendaftar jadi peserta BPJS?",
    },
    {
        "id": "iuran",
        "title": "Informasi Iuran",
        "asset": "iuran",
        "prompt": "Berapa besaran iuran BPJS Kesehatan?",
    },
    {
        "id": "status",
        "title": "Status Kepesertaan",
        "asset": "status",
        "prompt": "Bagaimana cara cek status kepesertaan?",
    },
    {
        "id": "pembayaran",
        "title": "Pembayaran Iuran",
        "asset": "pembayaran",
        "prompt": "Di mana saya bisa membayar iuran?",
    },
    {
        "id": "layanan",
        "title": "Layanan Kesehatan",
        "asset": "layanan",
        "prompt": "Bagaimana prosedur berobat dengan BPJS?",
    },
    {
        "id": "ubah_data",
        "title": "Perubahan Data Peserta",
        "asset": "ubah-data",
        "prompt": "Bagaimana cara mengubah data peserta BPJS?",
    },
]

FOOTER_TEXT_1 = (
    "Sahabat BPJS merupakan media informasi seputar layanan BPJS Kesehatan."
)
FOOTER_TEXT_2 = (
    "Untuk informasi lebih lanjut, silakan mengunjungi kanal resmi BPJS Kesehatan."
)

TYPING_HTML = """
<div class="typing-indicator" role="status" aria-live="polite">
  <span class="typing-dots" aria-hidden="true"><span></span><span></span><span></span></span>
  <span class="typing-label">Sahabat BPJS sedang mengetik...</span>
</div>
"""

def image_markup(name: str, css_class: str, alt: str = "") -> str:
    uri = asset_uri(name)
    if not uri:
        return f'<span class="{css_class} asset-missing">{name}.png</span>'
    return f'<img class="{css_class}" src="{uri}" alt="{alt}">'


def header_html() -> str:
    logo = image_markup("logo", "brand-logo-img", "Logo BPJS Kesehatan")
    return f"""
<header class="site-header">
  <div class="header-inner">
    <div class="header-brand">
      <span class="brand-logo">{logo}</span>
      <span class="brand-org">BPJS<br>Kesehatan</span>
    </div>
    <span class="header-divider" aria-hidden="true"></span>
    <div class="brand-text">
      <div class="brand-name">Sahabat BPJS</div>
      <div class="brand-subtitle">Layanan Informasi BPJS Kesehatan</div>
    </div>
  </div>
</header>
"""


DECOR_HTML = """
<div class="page-decor" aria-hidden="true">
  <span class="decor-plus decor-plus-left"></span>
  <span class="decor-plus decor-plus-right"></span>
  <span class="decor-wave"></span>
</div>
"""


TOPICS_HEAD_HTML = """
<div class="topics-head">
  <span class="topics-line" aria-hidden="true"></span>
  <h2 class="topics-title">Topik yang sering ditanyakan</h2>
  <span class="topics-line" aria-hidden="true"></span>
</div>
"""


def footer_html() -> str:
    info = image_markup("info", "footer-info-img")
    return f"""
<footer class="app-footer">
  <div class="footer-inner">
    <span class="footer-icon" aria-hidden="true">{info}</span>
    <span class="footer-divider" aria-hidden="true"></span>
    <div class="footer-copy">
      <p>{FOOTER_TEXT_1}</p>
      <p>{FOOTER_TEXT_2}</p>
    </div>
  </div>
</footer>
"""

STYLES = """
<style>
:root {
  --navy: #173B63;
  --dark-blue: #174A78;
  --primary: #1769A6;
  --light: #DCEBFA;
  --very-light: #F0F7FF;
  --white: #FFFFFF;
  --text: #172D4F;
  --input-border: #C6D5E6;
  --placeholder: #7B8FA6;
  --gutter: clamp(0.85rem, 5vw, 5rem);
}

html, body, .stApp {
  font-family: "Source Sans 3", "Segoe UI", Tahoma, system-ui, sans-serif;
  color: var(--text);
}

.stApp {
  background: var(--very-light);
  overflow-x: hidden;
}

[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] {
  display: none !important;
}

[data-testid="stMain"] {
  overflow-x: hidden !important;
}

.block-container,
[data-testid="stMainBlockContainer"] {
  position: relative;
  z-index: 1;
  max-width: 1500px !important;
  padding: 0 var(--gutter) 0 !important;
  gap: 0 !important;
}

[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {
  gap: 0 !important;
}

[data-testid="stMarkdownContainer"] {
  margin-bottom: 0 !important;
}

/* ---------- Page decorations ---------- */
.page-decor {
  position: fixed;
  inset: 0;
  z-index: 0;
  overflow: hidden;
  pointer-events: none;
}

.decor-plus {
  position: absolute;
  background-image: __PLUS_BG__;
  background-repeat: no-repeat;
  background-position: center;
  background-size: contain;
}

.decor-plus-left {
  top: 43%;
  left: max(6px, calc(var(--gutter) * 0.14));
  width: clamp(40px, calc(var(--gutter) * 0.86), 86px);
  aspect-ratio: 1;
}

.decor-plus-right {
  top: 61%;
  right: max(-10px, calc(var(--gutter) * -0.08));
  width: clamp(34px, calc(var(--gutter) * 0.62), 62px);
  aspect-ratio: 1;
}

.decor-wave {
  position: absolute;
  right: 0;
  bottom: 0;
  width: min(460px, 36vw);
  aspect-ratio: 1200 / 529;
  background-image: __WAVE_FOOTER_BG__;
  background-repeat: no-repeat;
  background-position: right bottom;
  background-size: contain;
}

/* ---------- Header ---------- */
.st-key-site_header {
  width: 100vw !important;
  max-width: 100vw !important;
  margin: 0 0 0 calc(50% - 50vw) !important;
  padding: 0 !important;
  gap: 0 !important;
}

.site-header {
  position: relative;
  width: 100%;
  background-color: var(--navy);
  background-image: __WAVE_HEADER_BG__;
  background-repeat: no-repeat;
  background-position: right center;
  background-size: auto 100%;
  color: var(--white);
  box-shadow: 0 2px 12px rgba(23, 59, 99, 0.14);
  overflow: hidden;
}

.header-inner {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 1.1rem;
  width: min(1380px, calc(100% - 2 * var(--gutter) + 2rem));
  margin: 0 auto;
  padding: 0.95rem 0;
  box-sizing: border-box;
}

.header-brand {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  gap: 0.7rem;
}

.brand-logo {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  width: 62px;
  height: 62px;
  padding: 9px;
  border-radius: 50%;
  background: var(--white);
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.12);
}

.brand-logo-img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.asset-missing {
  color: var(--navy);
  font-size: 0.58rem;
  font-weight: 700;
  line-height: 1.15;
  text-align: center;
  overflow-wrap: anywhere;
}

.brand-org {
  color: var(--white);
  font-size: 1.45rem;
  font-weight: 800;
  line-height: 1.12;
  letter-spacing: 0.005em;
  white-space: nowrap;
}

.header-divider {
  flex: 0 0 1px;
  width: 1px;
  height: 44px;
  border-radius: 1px;
  background: rgba(255, 255, 255, 0.68);
}

.brand-text {
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.brand-name {
  color: var(--white);
  font-size: 2rem;
  font-weight: 800;
  line-height: 1.1;
  letter-spacing: 0.005em;
  white-space: nowrap;
}

.brand-subtitle {
  margin-top: 0.18rem;
  color: rgba(255, 255, 255, 0.86);
  font-size: 0.9rem;
  font-weight: 400;
  line-height: 1.35;
  letter-spacing: 0.005em;
  white-space: nowrap;
}

/* ---------- Main chat panel ---------- */
.st-key-chat_panel {
  position: relative;
  z-index: 1;
  display: flex !important;
  flex-direction: column !important;
  justify-content: space-between !important;
  gap: 0 !important;
  min-height: clamp(440px, calc(100vh - 205px), 900px);
  margin-top: 1rem;
  padding: 0 !important;
  border: 1px solid var(--light);
  border-radius: 24px;
  background: var(--white);
  box-shadow: 0 12px 34px rgba(23, 59, 99, 0.07);
  overflow: hidden;
}

.st-key-chat_thread {
  flex: 1 1 auto;
  gap: 0.85rem !important;
  padding: 1.5rem 1.65rem 1rem !important;
  justify-content: flex-start !important;
}

/* ---------- Conversation ---------- */
[data-testid="stChatMessage"] {
  width: fit-content !important;
  max-width: min(86%, 840px);
  margin: 0 !important;
  padding: 0 !important;
  gap: 0.6rem;
  align-items: flex-start;
  border: none !important;
  background: transparent !important;
  box-shadow: none !important;
}

[class*="st-key-msg_user_"] [data-testid="stChatMessage"] {
  margin-left: auto !important;
  flex-direction: row-reverse;
}

[data-testid="stChatMessage"] [data-testid="stChatMessageContent"] {
  min-width: 0;
  max-width: 100%;
  padding: 0.95rem 1.25rem;
  border-radius: 18px 18px 18px 8px;
  background: var(--light);
  color: var(--text);
  overflow-wrap: anywhere;
  box-shadow: 0 1px 2px rgba(23, 59, 99, 0.04);
}

[class*="st-key-msg_user_"] [data-testid="stChatMessageContent"] {
  border-radius: 18px 18px 6px 18px;
  background: var(--primary);
}

[data-testid="stChatMessageContent"] p {
  margin: 0 0 0.45rem;
  color: inherit;
  font-size: 1.03rem;
  line-height: 1.65;
}

[data-testid="stChatMessageContent"] p:last-child {
  margin-bottom: 0;
}

[data-testid="stChatMessageContent"] ul,
[data-testid="stChatMessageContent"] ol {
  margin: 0.1rem 0 0.45rem;
  padding-left: 1.3rem;
}

[data-testid="stChatMessageContent"] li {
  margin-bottom: 0.2rem;
  font-size: 0.94rem;
  line-height: 1.6;
}

[class*="st-key-msg_user_"] [data-testid="stChatMessageContent"],
[class*="st-key-msg_user_"] [data-testid="stChatMessageContent"] * {
  color: var(--white) !important;
}

[data-testid="stChatMessageAvatarCustom"] {
  flex: 0 0 42px;
  width: 42px !important;
  height: 42px !important;
  min-width: 42px;
  display: flex !important;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--light) !important;
  border-radius: 50% !important;
  background-color: var(--very-light) !important;
  background-image: __LOGO_BG__;
  background-repeat: no-repeat;
  background-position: center;
  background-size: 28px 28px;
  color: var(--primary) !important;
  box-shadow: none;
  overflow: hidden;
}

[data-testid="stChatMessageAvatarCustom"] [data-testid="stIconMaterial"] {
  display: none !important;
}

[class*="st-key-msg_user_"] [data-testid="stChatMessageAvatarCustom"] {
  border: none !important;
  background-color: var(--dark-blue) !important;
  background-image: none;
  color: var(--white) !important;
}

[class*="st-key-msg_user_"]
  [data-testid="stChatMessageAvatarCustom"]
  [data-testid="stIconMaterial"] {
  display: inline-block !important;
  font-size: 20px !important;
}

/* Typing indicator */
.typing-indicator {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.1rem 0;
}

.typing-dots {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.typing-dots span {
  display: inline-block;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--primary);
  animation: sb-typing 1.2s ease-in-out infinite;
}

.typing-dots span:nth-child(2) { animation-delay: 0.15s; }
.typing-dots span:nth-child(3) { animation-delay: 0.3s; }

.typing-label {
  color: var(--text);
  font-size: 0.86rem;
  font-weight: 400;
}

@keyframes sb-typing {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
  30% { transform: translateY(-4px); opacity: 1; }
}

/* ---------- Topic buttons ---------- */
.st-key-topics_section {
  gap: 1.05rem !important;
  margin-top: 1.55rem;
}

.topics-head {
  display: flex;
  align-items: center;
  gap: 0.85rem;
  width: 100%;
}

.topics-line {
  flex: 1 1 auto;
  height: 1px;
  min-width: 18px;
  border-radius: 1px;
  background: #C5D9F0;
}

.topics-head h2.topics-title {
  flex: 0 0 auto;
  margin: 0 !important;
  padding: 0 !important;
  color: var(--dark-blue) !important;
  font-size: 1.24rem !important;
  font-weight: 800 !important;
  line-height: 1.4 !important;
  letter-spacing: 0.005em;
  white-space: nowrap;
}

.st-key-topics_grid {
  display: grid !important;
  grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
  gap: 0.8rem !important;
  align-items: stretch !important;
}

.st-key-topics_grid > div {
  min-width: 0 !important;
}

[class*="st-key-topic_"] {
  min-width: 0 !important;
  width: 100%;
  height: 100%;
}

[class*="st-key-topic_"] .stButton {
  width: 100%;
  height: 100%;
  margin: 0;
}

[class*="st-key-topic_"] button {
  display: flex !important;
  align-items: center !important;
  justify-content: flex-start !important;
  gap: 0.7rem !important;
  box-sizing: border-box !important;
  width: 100% !important;
  height: 100% !important;
  min-height: 64px !important;
  margin: 0 !important;
  padding: 0.55rem 0.85rem !important;
  border: 1px solid var(--light) !important;
  border-radius: 14px !important;
  background-color: var(--white) !important;
  color: var(--navy) !important;
  box-shadow: none !important;
  text-align: left !important;
  white-space: normal !important;
  transition: border-color 0.18s ease, background-color 0.18s ease,
    box-shadow 0.18s ease, transform 0.18s ease !important;
}

[class*="st-key-topic_"] button::before {
  content: "";
  flex: 0 0 40px;
  width: 40px;
  height: 40px;
  background-color: transparent;
  background-repeat: no-repeat;
  background-position: center;
  background-size: contain;
}

__TOPIC_ICON_CSS__

[class*="st-key-topic_"] button [data-testid="stMarkdownContainer"] {
  flex: 1 1 auto;
  min-width: 0;
  width: auto;
  margin: 0 !important;
  padding: 0 !important;
  text-align: left !important;
}

[class*="st-key-topic_"] button p {
  margin: 0 !important;
  padding: 0 !important;
  color: var(--navy) !important;
  font-size: 1rem !important;
  font-weight: 600 !important;
  line-height: 1.3 !important;
  text-align: left !important;
  white-space: normal !important;
  overflow-wrap: anywhere;
}

[class*="st-key-topic_"] button:hover {
  border-color: var(--primary) !important;
  background-color: var(--very-light) !important;
  box-shadow: 0 4px 12px rgba(23, 59, 99, 0.08) !important;
  transform: translateY(-1px);
}

[class*="st-key-topic_"] button:focus-visible {
  outline: 2px solid var(--primary) !important;
  outline-offset: 2px !important;
}

/* ---------- Composer (reset + input + send) ---------- */
.st-key-composer {
  display: grid !important;
  grid-template-columns: 46px minmax(0, 1fr) !important;
  align-items: center !important;
  gap: 0.7rem !important;
  box-sizing: border-box;
  width: 100%;
  margin: 0 !important;
  padding: 1rem 1.65rem 1.1rem !important;
  border-top: 1px solid var(--light);
  background: var(--white);
}

.st-key-composer > div {
  min-width: 0 !important;
  margin: 0 !important;
}

.st-key-reset_chat button {
  width: 46px !important;
  height: 46px !important;
  min-height: 46px !important;
  padding: 0 !important;
  display: inline-flex !important;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--light) !important;
  border-radius: 14px !important;
  background-color: var(--white) !important;
  background-image: __RESET_BG__;
  background-repeat: no-repeat;
  background-position: center;
  background-size: 22px 22px;
  color: var(--dark-blue) !important;
  box-shadow: 0 1px 3px rgba(23, 59, 99, 0.05);
  transition: background-color 0.18s ease, border-color 0.18s ease !important;
}

.st-key-reset_chat button:hover {
  border-color: var(--primary) !important;
  background-color: var(--very-light) !important;
}

.st-key-reset_chat button:focus-visible {
  outline: 3px solid rgba(23, 105, 166, 0.25) !important;
  outline-offset: 2px;
}

.st-key-reset_chat button p,
.st-key-reset_chat button [data-testid="stMarkdownContainer"] {
  position: absolute !important;
  width: 1px !important;
  height: 1px !important;
  margin: -1px !important;
  padding: 0 !important;
  overflow: hidden !important;
  clip: rect(0, 0, 0, 0) !important;
  white-space: nowrap !important;
  border: 0 !important;
}

.st-key-reset_chat button [data-testid="stIconMaterial"],
.st-key-reset_chat button svg {
  display: none !important;
}

.st-key-composer [data-testid="stChatInput"],
.st-key-composer .st-key-chat_input {
  width: 100% !important;
  padding: 0 !important;
  background: transparent !important;
}

.st-key-composer [data-testid="stChatInput"] > div {
  display: flex !important;
  flex-direction: row !important;
  flex-wrap: nowrap !important;
  align-items: center !important;
  gap: 0.5rem !important;
  min-height: 52px;
  padding: 0.26rem 0.32rem 0.26rem 0.95rem !important;
  border: 1px solid var(--input-border) !important;
  border-radius: 16px !important;
  background: var(--white) !important;
  box-shadow: none !important;
  transition: border-color 0.18s ease, box-shadow 0.18s ease;
}

.st-key-composer [data-testid="stChatInput"] > div:focus-within {
  border-color: var(--primary) !important;
  box-shadow: 0 0 0 3px rgba(23, 105, 166, 0.12) !important;
}

/* Keep the input area and send action on a single horizontal row at every width */
.st-key-composer [data-testid="stChatInput"] > div > div:first-child {
  display: flex !important;
  flex-direction: row !important;
  flex-wrap: nowrap !important;
  align-items: center !important;
  gap: 0.45rem !important;
  flex: 1 1 auto !important;
  width: auto !important;
  min-width: 0 !important;
}

.st-key-composer [data-testid="stChatInput"] div:has(> [data-testid="stChatInputTextArea"]) {
  flex: 1 1 auto !important;
  width: auto !important;
  min-width: 0 !important;
}

.st-key-composer
  [data-testid="stChatInput"]
  > div
  > div:first-child
  > div:last-child:not([data-testid="stChatInputWaveform"]) {
  display: flex !important;
  align-items: center !important;
  justify-content: flex-end !important;
  flex: 0 0 auto !important;
  width: auto !important;
  gap: 0 !important;
}

.st-key-composer [data-testid="stChatInput"] div:has(> [data-testid="stChatInputSubmitButton"]) {
  flex: 0 0 auto !important;
  width: auto !important;
}

.st-key-composer [data-testid="stChatInputWaveform"] {
  display: none !important;
}

.st-key-composer [data-testid="stChatInputTextArea"] {
  box-sizing: border-box !important;
  width: 100% !important;
  height: 38px !important;
  min-height: 38px !important;
  max-height: 38px !important;
  padding: 0.46rem 0 !important;
  color: var(--text) !important;
  font-size: 0.95rem !important;
  line-height: 1.5 !important;
  caret-color: var(--primary) !important;
  overflow-y: auto !important;
  resize: none !important;
}

.st-key-composer [data-testid="stChatInputTextArea"]::placeholder {
  color: var(--placeholder) !important;
  opacity: 1 !important;
}

.st-key-composer [data-testid="stChatInputSubmitButton"] {
  flex: 0 0 42px;
  width: 42px !important;
  height: 42px !important;
  min-width: 42px !important;
  min-height: 42px !important;
  padding: 0 !important;
  display: inline-flex !important;
  align-items: center;
  justify-content: center;
  border: none !important;
  border-radius: 50% !important;
  background-color: var(--navy) !important;
  background-image: __KIRIM_BG__;
  background-repeat: no-repeat;
  background-position: center;
  background-size: 22px 22px;
  color: var(--white) !important;
  box-shadow: 0 3px 8px rgba(23, 59, 99, 0.2) !important;
  transition: background-color 0.18s ease, transform 0.18s ease !important;
}

.st-key-composer [data-testid="stChatInputSubmitButton"]:hover {
  background-color: var(--dark-blue) !important;
}

.st-key-composer [data-testid="stChatInputSubmitButton"]:active {
  transform: scale(0.96);
}

.st-key-composer [data-testid="stChatInputSubmitButton"]:focus-visible {
  outline: 3px solid rgba(23, 105, 166, 0.28) !important;
  outline-offset: 2px;
}

.st-key-composer [data-testid="stChatInputSubmitButton"]:disabled {
  opacity: 1;
  cursor: default;
}

.st-key-composer [data-testid="stChatInputSubmitButton"] [data-testid="stIconMaterial"],
.st-key-composer [data-testid="stChatInputSubmitButton"] svg {
  display: none !important;
}

/* ---------- Footer ---------- */
.app-footer {
  position: relative;
  z-index: 1;
  box-sizing: border-box;
  width: 100vw;
  max-width: 100vw;
  margin: 1rem 0 0 calc(50% - 50vw);
  padding: 0.9rem 0;
  background-color: var(--light);
  background-image: __WAVE_FOOTER_BG__;
  background-repeat: no-repeat;
  background-position: right bottom;
  background-size: auto 100%;
  color: var(--text);
  overflow: hidden;
}

.footer-inner {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.85rem;
  width: fit-content;
  max-width: calc(100% - 2 * var(--gutter));
  margin: 0 auto;
  box-sizing: border-box;
}

.footer-icon {
  flex: 0 0 auto;
  width: 34px;
  height: 34px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.footer-info-img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.footer-divider {
  flex: 0 0 1px;
  width: 1px;
  height: 38px;
  background: rgba(23, 59, 99, 0.35);
}

.footer-copy {
  min-width: 0;
}

.footer-copy p {
  margin: 0 !important;
  color: var(--text);
  font-size: 0.8rem;
  line-height: 1.55;
}

.footer-copy p + p {
  margin-top: 0.08rem !important;
}

/* ---------- Responsive ---------- */
@media (max-width: 900px) {
  :root {
    --gutter: clamp(0.85rem, 4vw, 2.5rem);
  }

  .st-key-topics_grid {
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
  }

  .decor-plus-left {
    left: 2px;
    width: 34px;
  }

  .decor-plus-right {
    right: -6px;
    width: 28px;
  }

  .decor-wave {
    width: min(320px, 42vw);
  }
}

@media (max-width: 760px) {
  :root {
    --gutter: 0.85rem;
  }

  .header-inner {
    gap: 0.55rem;
    padding: 0.65rem 0;
  }

  .header-brand {
    gap: 0.45rem;
  }

  .brand-logo {
    width: 42px;
    height: 42px;
    padding: 6px;
  }

  .brand-org {
    font-size: 0.98rem;
  }

  .header-divider {
    height: 32px;
  }

  .brand-name {
    font-size: 1.25rem;
  }

  .brand-subtitle {
    margin-top: 0.06rem;
    font-size: 0.68rem;
  }

  .decor-plus {
    display: none;
  }

  .st-key-chat_panel {
    margin-top: 0.75rem;
    min-height: clamp(440px, calc(100vh - 195px), 720px);
    border-radius: 20px;
  }

  .st-key-chat_thread {
    gap: 0.7rem !important;
    padding: 1.05rem 0.95rem 0.85rem !important;
  }

  [data-testid="stChatMessage"] {
    max-width: 90%;
    gap: 0.5rem;
  }

  [data-testid="stChatMessageAvatarCustom"] {
    flex-basis: 36px;
    width: 36px !important;
    height: 36px !important;
    min-width: 36px;
    background-size: 24px 24px;
  }

  [data-testid="stChatMessage"] [data-testid="stChatMessageContent"] {
    padding: 0.72rem 0.86rem;
    border-radius: 16px 16px 16px 7px;
  }

  [class*="st-key-msg_user_"] [data-testid="stChatMessageContent"] {
    border-radius: 16px 16px 7px 16px;
  }

  [data-testid="stChatMessageContent"] p,
  [data-testid="stChatMessageContent"] li {
    font-size: 0.9rem;
    line-height: 1.62;
  }

  .st-key-topics_section {
    gap: 0.8rem !important;
    margin-top: 0.8rem;
  }

  .topics-head {
    gap: 0.6rem;
  }

  .topics-head h2.topics-title {
    font-size: 1.02rem !important;
  }

  .st-key-topics_grid {
    gap: 0.6rem !important;
  }

  [class*="st-key-topic_"] button {
    min-height: 60px !important;
    gap: 0.55rem !important;
    padding: 0.5rem 0.62rem !important;
    border-radius: 12px !important;
  }

  [class*="st-key-topic_"] button::before {
    flex-basis: 34px;
    width: 34px;
    height: 34px;
  }

  [class*="st-key-topic_"] button p {
    font-size: 0.86rem !important;
    line-height: 1.25 !important;
  }

  .st-key-composer {
    grid-template-columns: 42px minmax(0, 1fr) !important;
    gap: 0.5rem !important;
    padding: 0.75rem 0.9rem 0.85rem !important;
  }

  .st-key-reset_chat button {
    width: 42px !important;
    height: 42px !important;
    min-height: 42px !important;
    background-size: 20px 20px;
  }

  .st-key-composer [data-testid="stChatInput"] > div {
    min-height: 46px;
    padding: 0.18rem 0.24rem 0.18rem 0.7rem !important;
    border-radius: 13px !important;
  }

  .st-key-composer [data-testid="stChatInputTextArea"] {
    height: 34px !important;
    min-height: 34px !important;
    max-height: 34px !important;
    padding: 0.38rem 0 !important;
    font-size: 0.9rem !important;
  }

  .st-key-composer [data-testid="stChatInputSubmitButton"] {
    flex-basis: 38px;
    width: 38px !important;
    height: 38px !important;
    min-width: 38px !important;
    min-height: 38px !important;
    background-size: 19px 19px;
  }

  .app-footer {
    margin-top: 0.75rem;
    padding: 0.75rem 0;
    background-size: auto 100%;
  }

  .footer-inner {
    align-items: flex-start;
    gap: 0.65rem;
  }

  .footer-icon {
    width: 26px;
    height: 26px;
    margin-top: 1px;
  }

  .footer-divider {
    height: 100%;
    min-height: 32px;
    align-self: stretch;
  }

  .footer-copy p {
    font-size: 0.75rem;
    line-height: 1.5;
  }
}

@media (max-width: 420px) {
  :root {
    --gutter: 0.75rem;
  }

  .header-inner {
    gap: 0.4rem;
  }

  .header-brand {
    gap: 0.35rem;
  }

  .brand-logo {
    width: 38px;
    height: 38px;
    padding: 5px;
  }

  .brand-org {
    font-size: 0.88rem;
  }

  .header-divider {
    height: 30px;
  }

  .brand-name {
    font-size: 1.08rem;
  }

  .brand-subtitle {
    font-size: 0.62rem;
  }

  .st-key-chat_thread {
    padding: 0.95rem 0.85rem 0.8rem !important;
  }

  [class*="st-key-topic_"] button p {
    font-size: 0.8rem !important;
  }

  .st-key-composer {
    padding: 0.7rem 0.75rem 0.8rem !important;
  }

  .footer-copy p {
    font-size: 0.72rem;
  }
}

@media (max-width: 340px) {
  .st-key-topics_grid {
    grid-template-columns: minmax(0, 1fr) !important;
  }

  [class*="st-key-topic_"] button {
    min-height: 54px !important;
  }

  .st-key-chat_thread {
    padding-left: 0.75rem !important;
    padding-right: 0.75rem !important;
  }
}

@media (prefers-reduced-motion: reduce) {
  .typing-dots span,
  [class*="st-key-topic_"] button,
  [data-testid="stChatInputSubmitButton"] {
    animation: none !important;
    transition: none !important;
  }
}
</style>
"""

TOPIC_ICON_CSS = "\n".join(
    f'.st-key-topic_{topic["id"]} button::before '
    f'{{ background-image: {css_url(topic["asset"])}; }}'
    for topic in TOPICS
)
STYLES = (
    STYLES.replace("__TOPIC_ICON_CSS__", TOPIC_ICON_CSS)
    .replace("__PLUS_BG__", css_url("plus"))
    .replace("__WAVE_HEADER_BG__", css_url("gelombang-header"))
    .replace("__WAVE_FOOTER_BG__", css_url("gelombang-footer"))
    .replace("__RESET_BG__", css_url("reset"))
    .replace("__KIRIM_BG__", css_url("kirim"))
    .replace("__LOGO_BG__", css_url("logo"))
)


def initial_messages() -> list[dict]:
    return [{"role": "assistant", "content": OPENING_MESSAGE}]


def queue_question(question: str) -> None:
    st.session_state.pending_question = question


def queue_chat_question() -> None:
    submitted = st.session_state.get("chat_input")
    if isinstance(submitted, str) and submitted.strip():
        st.session_state.pending_question = submitted.strip()


def reset_conversation() -> None:
    st.session_state.messages = initial_messages()
    st.session_state.pop("pending_question", None)


def answer_question(question: str) -> str:
    try:
        _, answer = predict_intent(question)
    except Exception:
        logger.exception("Gagal memproses pertanyaan")
        return ERROR_ANSWER
    return answer or FALLBACK_ANSWER


def render_message(index: int, role: str, content: str) -> None:
    avatar = ASSISTANT_AVATAR if role == "assistant" else USER_AVATAR
    with st.container(key=f"msg_{role}_{index}"):
        with st.chat_message(role, avatar=avatar):
            st.markdown(content)


def render_turn(question: str) -> None:
    messages = st.session_state.messages

    user_index = len(messages)
    messages.append({"role": "user", "content": question})
    render_message(user_index, "user", question)

    assistant_index = len(messages)
    with st.container(key=f"msg_assistant_{assistant_index}"):
        with st.chat_message("assistant", avatar=ASSISTANT_AVATAR):
            response_placeholder = st.empty()
            response_placeholder.markdown(TYPING_HTML, unsafe_allow_html=True)
            answer = answer_question(question)
            response_placeholder.markdown(answer)

    messages.append({"role": "assistant", "content": answer})


def render_topics() -> None:
    with st.container(key="topics_section"):
        st.markdown(TOPICS_HEAD_HTML, unsafe_allow_html=True)
        with st.container(key="topics_grid"):
            for topic in TOPICS:
                st.button(
                    topic["title"],
                    key=f"topic_{topic['id']}",
                    on_click=queue_question,
                    args=(topic["prompt"],),
                )


st.set_page_config(
    page_title="Sahabat BPJS",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(STYLES, unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = initial_messages()

pending_question = st.session_state.pop("pending_question", None)
pending_question = (
    pending_question.strip() if isinstance(pending_question, str) else ""
)

st.markdown(DECOR_HTML, unsafe_allow_html=True)
with st.container(key="site_header"):
    st.markdown(header_html(), unsafe_allow_html=True)

messages = st.session_state.messages

with st.container(key="chat_panel"):
    with st.container(key="chat_thread"):
        for index, message in enumerate(messages):
            render_message(index, message["role"], message["content"])

        dynamic_slot = st.empty()
        if len(messages) == 1 and not pending_question:
            with dynamic_slot.container():
                render_topics()

    with st.container(key="composer"):
        st.button(
            "Reset percakapan",
            key="reset_chat",
            on_click=reset_conversation,
        )
        st.chat_input(
            CHAT_PLACEHOLDER,
            key="chat_input",
            on_submit=queue_chat_question,
        )

    if pending_question:
        with dynamic_slot.container():
            render_turn(pending_question)

st.markdown(footer_html(), unsafe_allow_html=True)



