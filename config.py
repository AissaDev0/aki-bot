"""
Configuración centralizada de Ruki.
Carga variables de entorno y define constantes globales.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ─── Token & Bot Identity ────────────────────────────────────────────
BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT_PREFIX = "!"
BOT_NAME = "Aki"

# ─── Colores del tema ────────────────────────────────────────────────
BOT_COLOR = 0x9B59B6          # Púrpura principal
BOT_COLOR_SUCCESS = 0x2ECC71  # Verde éxito
BOT_COLOR_ERROR = 0xE74C3C    # Rojo error
BOT_COLOR_WARNING = 0xF39C12  # Naranja advertencia
BOT_COLOR_LOVE = 0xFF6B9D     # Rosa amor

# ─── Base de datos ───────────────────────────────────────────────────
DB_PATH = "data/ruki.db"

# ─── Sistema de XP ──────────────────────────────────────────────────
XP_COOLDOWN = 60              # Segundos entre ganancia de XP
XP_PER_MESSAGE = (15, 25)     # Rango (min, max) de XP por mensaje

# ─── Administración ─────────────────────────────────────────────────
OWNER_IDS = []                # IDs de los dueños del bot
LOG_CHANNEL_ID = None         # Canal para logs (configurar después)

# ─── Custom API (OpenAI Compatible) ──────────────────────────────────
API_BASE_URL = "https://inference.do-ai.run/v1"
API_KEY = os.getenv("API_KEY")
API_MODEL = "llama-4-maverick"

