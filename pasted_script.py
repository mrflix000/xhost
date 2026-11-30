# ═══════════════════════════════════════════════════════════════
# ⚙️ الإعدادات الرئيسية
# ═══════════════════════════════════════════════════════════════

# إعدادات آمنة: لا تُضمّن أسرار Telegram داخل السورس. حمّلها من .env أو متغيرات البيئة.
import os as _os_early
try:
    from dotenv import load_dotenv as _load_dotenv
    _load_dotenv()
except ImportError:
    pass

TOKEN = _os_early.environ.get("TELEGRAM_BOT_TOKEN", "9163532863:AAFD4ZvSKvuAOx1i64-zuKSgYMw6hhXHjlI").strip()
OWNER_ID = int(_os_early.environ.get("OWNER_ID", "513082878") or "0")
ADMIN_IDS = [int(x.strip()) for x in _os_early.environ.get("ADMIN_IDS", "513082878").split(",") if x.strip().isdigit()]
if OWNER_ID and OWNER_ID not in ADMIN_IDS:
    ADMIN_IDS.insert(0, OWNER_ID)
VIRUSTOTAL_API_KEY = _os_early.environ.get("VIRUSTOTAL_API_KEY", "").strip()

# رابط الاستضافة العام (HTTPS)
WEBAPP_URL = _os_early.environ.get("WEBAPP_URL", "").strip()
# صفحة المحرر المرفوعة على GitHub Pages
EDITOR_URL = _os_early.environ.get("EDITOR_URL", "").strip()
EDITOR_MAX_BYTES = 1024 * 1024   # أقصى حجم للملف المحفوظ من المحرر (1MB)

# ── معلومات المطور ──
DEVELOPER_USERNAME = "@iiiiii8iiiii"
DEVELOPER_NAME = "𝙈Δ𝙍𝑶"
DEVELOPER_BTN_TEXT = "ᗪＥＶ"
CHANNEL_USERNAME = "@T2_E7"
UPDATE_CHANNEL = "https://t.me/T2_E7"


# ── إعدادات الملفات ──
MAX_FILE_SIZE = int(_os_early.environ.get("MAX_FILE_SIZE", str(20 * 1024 * 1024)))
MAX_LOG_SIZE_KB = 100
import os as _os_early
UPLOAD_DIR = _os_early.path.abspath("upload_bots")
DATA_DIR = "data"
SUSPICIOUS_DIR = "suspicious_files"
BACKUPS_DIR = "backups"
DB_PATH = "data/unified_bot.db"

# ── الحماية ──
PROTECTION_ENABLED = True
PROTECTION_LEVEL = "medium"
MAX_WARNINGS = 3

# ── المعاينة ──
PREVIEW_LINES_PER_PAGE = 40

# ── النظام ──
PROCESS_CHECK_INTERVAL = 30
BROADCAST_DELAY = 0.05

# ── 🐳 إعدادات Docker ──
DOCKER_ENABLED = _os_early.environ.get("DOCKER_ENABLED", "true").lower() in ("1", "true", "yes")                    # فعّل/عطّل العزل
DOCKER_FALLBACK_TO_HOST = _os_early.environ.get("DOCKER_FALLBACK_TO_HOST", "false").lower() in ("1", "true", "yes")           # لو Docker مش متاح (زي لوحات Pterodactyl): True = شغّل في sandbox-lite | False = ارفض
SANDBOX_LITE = True                      # عزل بدون Docker لملفات بايثون (audit hook + بيئة نظيفة) — لازم يبقى True مع الـ fallback
SANDBOX_ALLOW_SUBPROCESS = False        # السماح لسكربتات المستخدمين بتشغيل أوامر (subprocess/os.system)
HOST_MODE_ALLOW_JS = False               # ملفات Node بدون Docker مفيهاش عزل → مقفولة افتراضياً
DOCKER_IMAGE = "dark-python:3.11"        # صورة Python مجهّزة بـ ffmpeg و nodejs لدعم التحميل
DOCKER_NODE_IMAGE = "node:20-slim"       # صورة Node.js
DOCKER_PHP_IMAGE = "php:8.2-cli"         # صورة PHP
DOCKER_MEMORY_LIMIT = "512m"             # حد الذاكرة لكل حاوية
DOCKER_CPU_LIMIT = 0.5                   # حد المعالج (نصف كور)
DOCKER_PIDS_LIMIT = 100                  # حد العمليات
DOCKER_NETWORK = "bridge"                # "bridge" = إنترنت خارجي بدون وصول لخدمات السيرفر | "none" = بدون إنترنت | "host" = بدون عزل شبكة (غير مُنصح)
DOCKER_LABEL = "tg_hosting_bot"          # وسم بنعلّم بيه حاوياتنا
DOCKER_ISOLATED_NET = "tgbot_isolated"   # شبكة مخصصة: الحاويات ما تشوفش بعض
DOCKER_ISOLATED_SUBNET = "172.30.0.0/16" # ثابتة عشان قواعد iptables

# ═══════════════════════════════════════════════════════════════
# 📚 الاستيراد
# ═══════════════════════════════════════════════════════════════

import telebot
if not TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is missing. Copy .env.example to .env and configure it.")
import re
import ast
import os
import sys
import uuid
import secrets
import json
import time
import shutil
import zipfile
import tempfile
import sqlite3
import threading
import queue
import subprocess
import logging
import requests
import psutil
try:
    import docker
    import docker.errors
except ImportError:          # pip install docker
    docker = None
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict, deque
from telebot import types
from typing import Dict, List, Optional, Tuple, Set, Any
from flask import Flask, request, jsonify, Response
from threading import Thread

BOT_TOKEN_RE = re.compile(r'\b\d{6,12}:[A-Za-z0-9_-]{30,50}\b')
_BOT_INFO_CACHE: Dict[str, dict] = {}

# ═══════════════════════════════════════════════════════════════
# 🎨 الإيموجيات المميزة
# ═══════════════════════════════════════════════════════════════

E = {
    'fire': '5424972470023104089',
    'check': '6255593645848660539',
    'sparkles': '5325547803936572038',
    'gem': '5427168083074628963',
    'pencil': '5395444784611480792',
    'settings': '5445347129155419150',
    'crown': '5217822164362739968',
    'chart': '5231200819986047254',
    'warning': '6019102674832595118',
    'trophy': '5188344996356448758',
    'people': '5974038293120027938',
    'link': '5805597565625835498',
    'picture': '5375074927252621134',
    'arrow': '5416117059207572332',
    'cross': '5210952531676504517',
    'bulb': '5422439311196834318',
    'bell': '5458603043203327669',
    'python': '5372878077250519677',
    'rocket': '5409069382576322169',
    'lock': '6003424016977628379',
    'unlock': '5447447819214276574',
    'pin': '5406775893031822660',
    'trash': '6039522349517115015',
    'folder': '5323463074055739425',
    'star': '5994575641318528707',
    'money': '5114339200858063941',
    'book': '5424818078833715060',
    'clock': '5820986669670603317',
    'shield': '5445267414562389171',
    'info': '5325547803936572039',
    'cart': '6037083366438737901',
    'eye': '5904219717073114606',
    'plus': '5321514030781713133',
    'channel': '5294185819597215337',
    'pause': '5807414083388971488',
    'play': '5292273506883507805',
    'loading': '5875493159026298633',
    'code': '5940433880585605708',
    'gift': '6032644646587338669',
    'upload': '5805648413743651862',
    'language': '5776233299424843260',
    'server': '6021728265650051545',
    'disk': '6021495890739468607',
    'wrench': '6021787003622791696',
    'terminal': '6021607757457660145',
    'speed': '5940420518942347102',
    'dev': '6032994772321309200',
    'stats': '5938539885907415367',
    'dev_channel': '6021418126061605425',
    'buy_points': '5767199127775481841',
    'points': '6037083366438737901',
    'my_files': '6021375494216226506',
    'stop_all': '5807842691060341877',
    'file_ctrl': '6039348811363520645',
    'w_bolt': '6023761060786346622',
    'w_screen': '6021607757457660145',
    'w_rocket': '5372917041193828849',
}

COLOR_STYLES = {
    "blue": "primary",
    "green": "success",
    "red": "danger",
}
COLOR_NAMES_AR = {"blue": "أزرق", "green": "أخضر", "red": "أحمر"}
COLOR_EMOJI = {"blue": "🔵", "green": "🟢", "red": "🔴"}

LANGUAGE_OPTIONS = [
    ("ar", "🇵🇸 العربية"),
    ("en", "🇬🇧 English"),
    ("ru", "🇷🇺 Русский"),
    ("fr", "🇫🇷 Français"),
]

LANGUAGE_TEXT = {
    "ar": {
        "choose_language": "اختر اللغة",
        "back_to_bot": "رجوع للبوت",
        "language_saved": "تم تغيير اللغة",
        "welcome_title": "أهلًا {name}!",
        "welcome_hint": "مرحبًا بك. استخدم لوحة المستخدم للمتابعة.",
        "banned": "إنت محظور من البوت",
        "contact_developer": "كلّم المطور:",
        "bot_locked": "البوت مقفول مؤقتاً\nجرب تاني بعدين",
        "menu_upload": "رفع ملف",
        "menu_files": "ملفاتي",
        "menu_points": "نقاطي",
        "menu_referral": "الإحالة",
        "menu_buy_points": "شراء نقاط",
        "menu_speed": "السرعة",
        "menu_stats": "إحصائياتي",
        "menu_settings": "الإعدادات",
        "menu_change_language": "تغيير اللغة",
        "menu_developer_channel": "قناة المطور",
        "menu_protection": "الحماية",
        "menu_admin": "لوحة الأدمن",
        "subscription_title": "الاشتراك الإجباري",
        "subscription_body": "لازم تشترك في القنوات دي الأول عشان تكمّل:",
        "subscription_remaining": "فاضل {remaining}/{total}",
        "subscription_follow": "متابعة ({views}/{total})",
        "subscription_skip": "تخطي",
        "subscription_check": "اشتركت خلاص",
        "subscription_verified": "تمام، اتحققنا!",
        "subscription_incomplete": "لسه مكملتش (فاضل {count})",
        "channel_missing": "القناة مش موجودة",
        "subscription_progress": "{views}/{total}",
        "subscription_complete": "مكتمل",
        "subscription_skip_not_allowed": "مش مسموح بالتخطي",
        "subscription_skipped": "تم التخطي",
        "generic_error": "حصل خطأ",
        "captcha_question": "للتحقق أنك إنسان، حل المسألة التالية:\n{left} {operator} {right} = ؟",
        "captcha_wrong": "الإجابة غير صحيحة. المحاولات المتبقية: {remaining}",
        "captcha_wait": "تم إيقاف المحاولات مؤقتًا. أرسل /start بعد {seconds} ثانية.",
        "captcha_expired": "انتهت صلاحية التحقق. أرسل /start لبدء محاولة جديدة.",
        "captcha_verified": "تم التحقق بنجاح.",
        "captcha_started": "أجب عن المسألة للمتابعة.",
        "captcha_session_expired": "انتهت جلسة التسجيل. أرسل /start من جديد.",
        "captcha_required": "أكمل التحقق أولًا عبر /start.",
        "captcha_throttled": "التحقق مزدحم حاليًا. انتظر دقيقة ثم أرسل /start مجددًا.",
    },
    "en": {
        "choose_language": "Choose your language",
        "back_to_bot": "Back to the bot",
        "language_saved": "Language updated",
        "welcome_title": "Welcome, {name}!",
        "welcome_hint": "Use the user panel below to continue.",
        "banned": "You are blocked from using this bot.",
        "contact_developer": "Contact the developer:",
        "bot_locked": "The bot is temporarily unavailable.\nPlease try again later.",
        "menu_upload": "Upload file",
        "menu_files": "My files",
        "menu_points": "My points",
        "menu_referral": "Referral",
        "menu_buy_points": "Buy points",
        "menu_speed": "Speed",
        "menu_stats": "My statistics",
        "menu_settings": "Settings",
        "menu_change_language": "Change language",
        "menu_developer_channel": "Developer channel",
        "menu_protection": "Protection",
        "menu_admin": "Admin panel",
        "subscription_title": "Required subscription",
        "subscription_body": "Join these channels before continuing:",
        "subscription_remaining": "{remaining} of {total} remaining",
        "subscription_follow": "Continue ({views}/{total})",
        "subscription_skip": "Skip",
        "subscription_check": "I've joined",
        "subscription_verified": "Subscription verified!",
        "subscription_incomplete": "Not complete yet ({count} remaining)",
        "channel_missing": "Channel not found",
        "subscription_progress": "{views}/{total}",
        "subscription_complete": "Complete",
        "subscription_skip_not_allowed": "Skipping is not allowed",
        "subscription_skipped": "Skipped",
        "generic_error": "Something went wrong",
        "captcha_question": "To verify you are human, solve:\n{left} {operator} {right} = ?",
        "captcha_wrong": "Incorrect answer. Attempts remaining: {remaining}",
        "captcha_wait": "Attempts are paused. Send /start again in {seconds} seconds.",
        "captcha_expired": "Verification expired. Send /start for a new challenge.",
        "captcha_verified": "Verification successful.",
        "captcha_started": "Answer the math question to continue.",
        "captcha_session_expired": "Your signup session expired. Send /start again.",
        "captcha_required": "Complete verification first with /start.",
        "captcha_throttled": "Verification is busy. Wait a minute, then send /start again.",
    },
    "ru": {
        "choose_language": "Выберите язык",
        "back_to_bot": "Назад в бота",
        "language_saved": "Язык изменён",
        "welcome_title": "Добро пожаловать, {name}!",
        "welcome_hint": "Продолжите с помощью панели пользователя ниже.",
        "banned": "Вам запрещено пользоваться этим ботом.",
        "contact_developer": "Свяжитесь с разработчиком:",
        "bot_locked": "Бот временно недоступен.\nПопробуйте позже.",
        "menu_upload": "Загрузить файл",
        "menu_files": "Мои файлы",
        "menu_points": "Мои баллы",
        "menu_referral": "Приглашения",
        "menu_buy_points": "Купить баллы",
        "menu_speed": "Скорость",
        "menu_stats": "Моя статистика",
        "menu_settings": "Настройки",
        "menu_change_language": "Сменить язык",
        "menu_developer_channel": "Канал разработчика",
        "menu_protection": "Защита",
        "menu_admin": "Панель администратора",
        "subscription_title": "Обязательная подписка",
        "subscription_body": "Чтобы продолжить, подпишитесь на эти каналы:",
        "subscription_remaining": "Осталось {remaining} из {total}",
        "subscription_follow": "Продолжить ({views}/{total})",
        "subscription_skip": "Пропустить",
        "subscription_check": "Я подписался",
        "subscription_verified": "Подписка подтверждена!",
        "subscription_incomplete": "Ещё не выполнено (осталось: {count})",
        "channel_missing": "Канал не найден",
        "subscription_progress": "{views}/{total}",
        "subscription_complete": "Готово",
        "subscription_skip_not_allowed": "Пропуск запрещён",
        "subscription_skipped": "Пропущено",
        "generic_error": "Произошла ошибка",
        "captcha_question": "Подтвердите, что вы человек, решив пример:\n{left} {operator} {right} = ?",
        "captcha_wrong": "Неверный ответ. Осталось попыток: {remaining}",
        "captcha_wait": "Попытки временно приостановлены. Отправьте /start через {seconds} сек.",
        "captcha_expired": "Проверка истекла. Отправьте /start, чтобы получить новый пример.",
        "captcha_verified": "Проверка пройдена.",
        "captcha_started": "Решите пример, чтобы продолжить.",
        "captcha_session_expired": "Сессия регистрации истекла. Отправьте /start ещё раз.",
        "captcha_required": "Сначала пройдите проверку через /start.",
        "captcha_throttled": "Сейчас проверка перегружена. Подождите минуту и отправьте /start ещё раз.",
    },
    "fr": {
        "choose_language": "Choisissez votre langue",
        "back_to_bot": "Retour au bot",
        "language_saved": "Langue mise à jour",
        "welcome_title": "Bienvenue, {name} !",
        "welcome_hint": "Utilisez le panneau utilisateur ci-dessous pour continuer.",
        "banned": "L’accès à ce bot vous est interdit.",
        "contact_developer": "Contactez le développeur :",
        "bot_locked": "Le bot est temporairement indisponible.\nRéessayez plus tard.",
        "menu_upload": "Téléverser un fichier",
        "menu_files": "Mes fichiers",
        "menu_points": "Mes points",
        "menu_referral": "Parrainage",
        "menu_buy_points": "Acheter des points",
        "menu_speed": "Vitesse",
        "menu_stats": "Mes statistiques",
        "menu_settings": "Paramètres",
        "menu_change_language": "Changer de langue",
        "menu_developer_channel": "Canal du développeur",
        "menu_protection": "Protection",
        "menu_admin": "Panneau admin",
        "subscription_title": "Abonnement obligatoire",
        "subscription_body": "Abonnez-vous à ces chaînes pour continuer :",
        "subscription_remaining": "{remaining} restant(s) sur {total}",
        "subscription_follow": "Continuer ({views}/{total})",
        "subscription_skip": "Ignorer",
        "subscription_check": "Je me suis abonné",
        "subscription_verified": "Abonnement vérifié !",
        "subscription_incomplete": "Pas encore terminé ({count} restant(s))",
        "channel_missing": "Chaîne introuvable",
        "subscription_progress": "{views}/{total}",
        "subscription_complete": "Terminé",
        "subscription_skip_not_allowed": "Le saut n’est pas autorisé",
        "subscription_skipped": "Ignoré",
        "generic_error": "Une erreur est survenue",
        "captcha_question": "Pour vérifier que vous êtes humain, résolvez :\n{left} {operator} {right} = ?",
        "captcha_wrong": "Réponse incorrecte. Essais restants : {remaining}",
        "captcha_wait": "Les essais sont suspendus. Envoyez /start dans {seconds} secondes.",
        "captcha_expired": "Vérification expirée. Envoyez /start pour obtenir une nouvelle question.",
        "captcha_verified": "Vérification réussie.",
        "captcha_started": "Répondez au calcul pour continuer.",
        "captcha_session_expired": "Votre session d’inscription a expiré. Envoyez /start à nouveau.",
        "captcha_required": "Effectuez d’abord la vérification avec /start.",
        "captcha_throttled": "La vérification est occupée. Attendez une minute, puis envoyez /start.",
    },
}

def language_text_for(language, key, **values):
    template = LANGUAGE_TEXT.get(language, LANGUAGE_TEXT["ar"])[key]
    class _KeepMissing(dict):
        def __missing__(self, k):
            return "{" + k + "}"
    return template.format_map(_KeepMissing(values))

def language_text(user_id, key, **values):
    return language_text_for(get_user_language(user_id) or "ar", key, **values)

# ═══════════════════════════════════════════════════════════════
# 📝 Logging
# ═══════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
APP_NAME = "GROUP VPS"
APP_VERSION = "3.0.0"
logger = logging.getLogger("GROUP_VPS")

# ═══════════════════════════════════════════════════════════════
# 📁 المجلدات
# ═══════════════════════════════════════════════════════════════

for d in [UPLOAD_DIR, DATA_DIR, SUSPICIOUS_DIR, BACKUPS_DIR]:
    os.makedirs(d, exist_ok=True)

# ═══════════════════════════════════════════════════════════════
# 🚀 Flask
# ═══════════════════════════════════════════════════════════════

app = Flask('')

@app.route('/')
def home():
    return "GROUP VPS | Premium Bot & Project Hosting"

@app.route('/health')
def health():
    return "OK", 200

# ═══════════════════════════════════════════════════════════════
# ✏️ محرر الأكواد (Telegram Web App)
# ═══════════════════════════════════════════════════════════════

def verify_webapp_init_data(init_data, max_age=86400):
    """يتحقق من توقيع initData اللي بيجي من تيليجرام ويرجّع بيانات المستخدم (أو None)"""
    import hmac, hashlib, urllib.parse
    try:
        pairs = dict(urllib.parse.parse_qsl(init_data or "", keep_blank_values=True))
        recv_hash = pairs.pop('hash', None)
        if not recv_hash:
            return None
        check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
        secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
        calc = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(calc, recv_hash):
            return None
        if time.time() - int(pairs.get('auth_date', 0)) > max_age:
            return None
        return json.loads(pairs.get('user', '{}'))
    except Exception:
        return None

def _editor_origin():
    from urllib.parse import urlparse
    editor_page = EDITOR_URL or (
        f"{WEBAPP_URL.rstrip('/')}/editor" if WEBAPP_URL.startswith("https://") else ""
    )
    u = urlparse(editor_page)
    return f"{u.scheme}://{u.netloc}" if u.scheme and u.netloc else ""

@app.before_request
def _editor_preflight():
    if request.method == 'OPTIONS' and request.path.startswith('/api/editor/'):
        return Response(status=204)

@app.after_request
def _editor_cors(resp):
    if request.path.startswith('/api/editor/'):
        origin = request.headers.get('Origin', '')
        if origin and origin == _editor_origin():
            resp.headers['Access-Control-Allow-Origin'] = origin
            resp.headers['Vary'] = 'Origin'
            resp.headers['Access-Control-Allow-Methods'] = 'POST, OPTIONS'
            resp.headers['Access-Control-Allow-Headers'] = 'Content-Type'
            resp.headers['Access-Control-Max-Age'] = '600'
    return resp

def _editor_auth(data):
    """بيرجّع ((uid, owner_id, file_name, ftype), None) أو (None, رسالة_خطأ)"""
    user = verify_webapp_init_data(data.get('initData', ''))
    if not user or 'id' not in user:
        return None, "غير مصرّح — افتح المحرر من زرار تحرير الملف جوه البوت"
    uid = int(user['id'])
    try:
        owner_id = int(data.get('owner'))
    except Exception:
        return None, "طلب غير صحيح"
    if uid != owner_id and not is_admin(uid):
        return None, "معندكش صلاحية على الملف ده"
    if is_banned(uid):
        return None, "حسابك محظور"
    file_name = resolve_file_name(owner_id, str(data.get('f', '')))
    if os.path.basename(file_name) != file_name:
        return None, "اسم ملف غير صالح"
    ftype = next((t for n, t in user_files.get(owner_id, []) if n == file_name), None)
    if not ftype:
        return None, "الملف مش موجود"
    return (uid, owner_id, file_name, ftype), None

@app.route('/editor')
def editor_page():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'editor.html')
    if not os.path.exists(path):
        return "editor.html مش موجود جنب bot.py", 404
    with open(path, 'r', encoding='utf-8') as f:
        html = f.read()
    resp = Response(html, mimetype='text/html')
    resp.headers['Cache-Control'] = 'no-store'
    return resp

@app.route('/api/editor/load', methods=['POST', 'OPTIONS'])
def api_editor_load():
    data = request.get_json(silent=True) or {}
    auth, err = _editor_auth(data)
    if err:
        return jsonify(ok=False, error=err), 403
    uid, owner_id, file_name, ftype = auth
    path = os.path.join(get_user_folder(owner_id), file_name)
    if not os.path.exists(path):
        return jsonify(ok=False, error="الملف مش موجود"), 404
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            code = f.read()
    except Exception:
        return jsonify(ok=False, error="تعذّرت قراءة الملف"), 500
    log_activity(uid, "editor_open", f"{owner_id}/{file_name}")
    return jsonify(ok=True, name=file_name, type=ftype, code=code)

@app.route('/api/editor/save', methods=['POST', 'OPTIONS'])
def api_editor_save():
    """مبيعدّلش الملف على الاستضافة — بيبعت النسخة المعدّلة للمستخدم في الشات،
    وهو يرفعها يدوي عشان تعدّي على المراجعة العادية."""
    import io
    data = request.get_json(silent=True) or {}
    auth, err = _editor_auth(data)
    if err:
        return jsonify(ok=False, error=err), 403
    uid, owner_id, file_name, ftype = auth

    code = data.get('code')
    if not isinstance(code, str):
        return jsonify(ok=False, error="محتوى غير صالح"), 400
    raw = code.encode('utf-8')
    if len(raw) > EDITOR_MAX_BYTES:
        return jsonify(ok=False, error="الملف كبير أوي (الحد 1MB)"), 400

    # تحذير لو الكود فيه خطأ syntax (بنبعت برضه)
    warn = ""
    if ftype == 'py':
        try:
            import ast
            ast.parse(code)
        except SyntaxError as se:
            warn = f"تحذير: خطأ syntax في السطر {se.lineno}"
    elif ftype == 'php':
        try:
            chk = subprocess.run(['php', '-l'], input=raw, capture_output=True, timeout=5)
            if chk.returncode != 0:
                warn = "تحذير: خطأ syntax في ملف PHP"
        except Exception:
            pass

    try:
        bio = io.BytesIO(raw)
        bio.name = file_name
        m = types.InlineKeyboardMarkup()
        m.add(create_emoji_btn("رفع ملف", callback="upload",
                               emoji_id=E['upload'], color=get_btn_color('main_upload')))
        caption = (f"<blockquote>✏️ <b>النسخة المعدّلة</b>\n📄 <code>{file_name}</code>"
                   f"{chr(10) + '⚠️ ' + warn if warn else ''}</blockquote>\n\n"
                   f"<blockquote>ارفع الملف ده يدوي عشان يتراجع ويتفعّل</blockquote>")
        bot.send_document(uid, bio, caption=caption, parse_mode='HTML', reply_markup=m)
    except Exception as ex:
        logger.error(f"editor_send: {ex}")
        return jsonify(ok=False, error="تعذّر إرسال الملف في الشات"), 500

    log_activity(uid, "editor_export", f"{owner_id}/{file_name}")
    return jsonify(ok=True, warn=warn)

def run_flask():
    port = int(os.environ.get("PORT", 197))
    host = os.environ.get("FLASK_HOST", "0.0.0.0")
    app.run(host=host, port=port)

def keep_alive():
    t = Thread(target=run_flask)
    t.daemon = True
    t.start()
    logger.info("✅ Flask started")

_CLOUDFLARED_PROCESS = None

def start_cloudflared_tunnel():
    """تشغيل Quick Tunnel وضبط WEBAPP_URL تلقائياً عند عدم ضبطه مسبقاً."""
    global WEBAPP_URL, _CLOUDFLARED_PROCESS

    configured_url = os.environ.get("WEBAPP_URL", "").strip()
    if configured_url.startswith("https://"):
        WEBAPP_URL = configured_url.rstrip("/")
        os.environ["WEBAPP_URL"] = WEBAPP_URL
        logger.info("🌐 استخدام WEBAPP_URL المضبوط مسبقاً")
        return

    port = int(os.environ.get("PORT", 197))
    cloudflared_bin = os.environ.get("CLOUDFLARED_BIN", "cloudflared")
    try:
        process = subprocess.Popen(
            [
                cloudflared_bin,
                "tunnel",
                "--no-autoupdate",
                "--url",
                f"http://127.0.0.1:{port}",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
    except FileNotFoundError as ex:
        raise RuntimeError(
            "cloudflared غير مثبت أو غير موجود في PATH. ثبّته أو اضبط CLOUDFLARED_BIN."
        ) from ex

    _CLOUDFLARED_PROCESS = process
    output_lines = queue.Queue()

    def read_cloudflared_output():
        if process.stdout is None:
            return
        for output_line in process.stdout:
            output_lines.put(output_line)

    Thread(target=read_cloudflared_output, daemon=True).start()
    deadline = time.monotonic() + 60

    while time.monotonic() < deadline:
        if process.poll() is not None and output_lines.empty():
            break
        try:
            output_line = output_lines.get(timeout=0.25)
        except queue.Empty:
            continue

        match = re.search(
            r"https://[a-z0-9-]+\.trycloudflare\.com",
            output_line,
            re.IGNORECASE,
        )
        if match:
            WEBAPP_URL = match.group(0).rstrip("/")
            os.environ["WEBAPP_URL"] = WEBAPP_URL
            logger.info("🌐 تم ضبط WEBAPP_URL تلقائياً عبر Cloudflare Tunnel")
            return

    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
    _CLOUDFLARED_PROCESS = None
    raise RuntimeError(
        "لم يظهر رابط Cloudflare Tunnel خلال 60 ثانية. تحقق من اتصال الإنترنت وسجل cloudflared."
    )

# ═══════════════════════════════════════════════════════════════
# 🤖 البوت + الحالة العامة
# ═══════════════════════════════════════════════════════════════

bot = telebot.TeleBot(TOKEN)

# ═══════════════════════════════════════════════════════════════
# 🛡 طبقة الحماية من أخطاء تيليجرام
#    - لو تيليجرام رفض رسالة بسبب إيموجي مميز / أيقونة زرار / لون زرار
#      البوت بيعيد المحاولة تلقائياً من غير الزخرفة بدل ما الزرار "يبوظ".
#    - أي خطأ جوه زرار بيتسجل وبيظهر للمستخدم رسالة بدل ما الزرار يفضل يلف.
# ═══════════════════════════════════════════════════════════════
import functools
import copy

VALID_EMOJI_IDS = None   # None = لسه متفحصتش | set() = ممنوع | {ids} = المسموح بس

_TG_EMOJI_RE = re.compile(r"<tg-emoji[^>]*>(.*?)</tg-emoji>", re.S)
_RETRY_ERR_RE = re.compile(r"button|emoji|icon|style|entit|document_invalid|reply markup|reply_markup|parse", re.I)

def _tg_desc(ex):
    return str(getattr(ex, 'description', None) or ex)

def _strip_custom_emoji_text(text):
    if isinstance(text, str):
        return _TG_EMOJI_RE.sub(r"\1", text)
    return text

def _strip_markup_icons(markup):
    """نسخة من الكيبورد من غير أيقونات مميزة ولا ألوان"""
    if markup is None or not hasattr(markup, 'keyboard'):
        return markup
    try:
        mk = copy.deepcopy(markup)
        for row in mk.keyboard:
            for b in row:
                for attr in ('icon_custom_emoji_id', 'style'):
                    try:
                        setattr(b, attr, None)
                    except Exception:
                        pass
        return mk
    except Exception:
        return markup

def _install_safe_api():
    global VALID_EMOJI_IDS

    def make(orig, text_pos, text_kws, is_edit):
        @functools.wraps(orig)
        def wrapper(*args, **kwargs):
            global VALID_EMOJI_IDS
            try:
                return orig(*args, **kwargs)
            except Exception as ex:
                desc = _tg_desc(ex)
                if is_edit and 'message is not modified' in desc.lower():
                    return None
                if not hasattr(ex, 'description') or not _RETRY_ERR_RE.search(desc):
                    raise
                logger.warning(f"⚠️ تيليجرام رفض الرسالة ({desc[:150]}) - بجرب تاني من غير الإيموجي المميز")
                args2 = list(args)
                if text_pos is not None and len(args2) > text_pos:
                    args2[text_pos] = _strip_custom_emoji_text(args2[text_pos])
                kw2 = dict(kwargs)
                for k in text_kws:
                    if k in kw2:
                        kw2[k] = _strip_custom_emoji_text(kw2[k])
                if 'reply_markup' in kw2:
                    kw2['reply_markup'] = _strip_markup_icons(kw2['reply_markup'])
                for v in list(args2) + list(kw2.values()):
                    if hasattr(v, 'seek'):
                        try:
                            v.seek(0)
                        except Exception:
                            pass
                try:
                    res = orig(*args2, **kw2)
                except Exception as ex2:
                    if is_edit and 'message is not modified' in _tg_desc(ex2).lower():
                        return None
                    raise
                # نجحت من غير الإيموجي المميز => الإيموجي هو السبب، نقفله كله عشان مانكررش الغلطة
                if re.search(r"button|emoji|icon|document_invalid", desc, re.I) and VALID_EMOJI_IDS != set():
                    VALID_EMOJI_IDS = set()
                    logger.warning("⚠️ الإيموجي المميز مش شغال مع البوت ده، اتقفل تلقائياً")
                return res
        return wrapper

    bot.send_message = make(bot.send_message, 1, ('text',), False)
    bot.edit_message_text = make(bot.edit_message_text, 0, ('text',), True)
    bot.edit_message_caption = make(bot.edit_message_caption, 0, ('caption',), True)
    bot.send_photo = make(bot.send_photo, None, ('caption',), False)
    bot.send_document = make(bot.send_document, None, ('caption',), False)

def _install_safe_handlers():
    orig_cb = bot.callback_query_handler
    orig_msg = bot.message_handler

    def cb_deco(*dargs, **dkw):
        reg = orig_cb(*dargs, **dkw)
        def outer(fn):
            @functools.wraps(fn)
            def wrapper(call, *a, **k):
                try:
                    callback_data = getattr(call, "data", "") or ""
                    if (
                        not callback_data.startswith(("new_lang_", "human:"))
                        and not captcha_is_verified(call.from_user.id)
                    ):
                        language = get_user_language(call.from_user.id) or "ar"
                        bot.answer_callback_query(
                            call.id,
                            language_text_for(language, "captcha_required"),
                            show_alert=True,
                        )
                        return
                    return fn(call, *a, **k)
                except Exception as ex:
                    logger.exception(f"❌ غلط في الزرار {fn.__name__} (data={getattr(call, 'data', None)}): {ex}")
                    try:
                        bot.answer_callback_query(call.id, "❌ حصل غلط، جرب تاني", show_alert=True)
                    except Exception:
                        pass
            reg(wrapper)
            return fn
        return outer

    def msg_deco(*dargs, **dkw):
        reg = orig_msg(*dargs, **dkw)
        def outer(fn):
            @functools.wraps(fn)
            def wrapper(message, *a, **k):
                try:
                    return fn(message, *a, **k)
                except Exception as ex:
                    logger.exception(f"❌ غلط في الهاندلر {fn.__name__}: {ex}")
            reg(wrapper)
            return fn
        return outer

    bot.callback_query_handler = cb_deco
    bot.message_handler = msg_deco


# ═══════════════════════════════════════════════════════════════
# 💬 اقتباس تلقائي: أي رسالة/كابشن من البوت مفيهوش blockquote بيتغلّف بيه
# ═══════════════════════════════════════════════════════════════
from html import escape as _esc_h

_PRE_SPLIT_RE = re.compile(r'(<pre[\s>].*?</pre>|<blockquote[\s>].*?</blockquote>)', re.S)

def _md_to_html(t):
    """تحويل Markdown القديم البسيط (``` و ` و *bold*) لـ HTML"""
    out = []
    for part in re.split(r'(```.*?```)', t, flags=re.S):
        if len(part) >= 6 and part.startswith('```') and part.endswith('```'):
            inner = re.sub(r'^[A-Za-z0-9_+\-]*\n', '', part[3:-3])
            out.append(f"<pre>{_esc_h(inner.strip(chr(10)))}</pre>")
            continue
        for s in re.split(r'(`[^`\n]+`)', part):
            if len(s) >= 3 and s.startswith('`') and s.endswith('`'):
                out.append(f"<code>{_esc_h(s[1:-1])}</code>")
            else:
                s = _esc_h(s)
                out.append(re.sub(r'\*([^*\n]+)\*', r'<b>\1</b>', s))
    return ''.join(out)

def _wrap_blockquote(body):
    """بيغلّف أي جزء نصي مش جوه blockquote/pre، ويسيب الباقي وفراغاته زي ما هي"""
    chunks = []
    for p in _PRE_SPLIT_RE.split(body):
        if p.startswith('<pre') or p.startswith('<blockquote') or not p.strip():
            chunks.append(p)
        else:
            lead = p[:len(p) - len(p.lstrip())]
            trail = p[len(p.rstrip()):]
            chunks.append(f"{lead}<blockquote>{p.strip()}</blockquote>{trail}")
    return ''.join(chunks)

def _auto_quote_text(text, parse_mode):
    """يرجّع (نص، parse_mode) بعد التغليف — أو نفس المدخلات لو مفيش داعي"""
    if not isinstance(text, str) or not text.strip() or len(text) > 3900:
        return text, parse_mode
    pm = (parse_mode or '').lower()
    if pm == 'html':
        new = _wrap_blockquote(text)
        return (text, parse_mode) if new == text else (new, 'HTML')
    if pm == 'markdown':
        body = _md_to_html(text)
    elif pm == '':
        body = _esc_h(text)
    else:
        return text, parse_mode          # MarkdownV2 وغيره: بنسيبه زي ما هو
    return _wrap_blockquote(body), 'HTML'

def _install_auto_quote():
    def make(orig, text_pos, text_kw, pm_pos):
        @functools.wraps(orig)
        def wrapper(*args, **kwargs):
            try:
                args = list(args)
                if (kwargs.get('entities') is None and kwargs.get('caption_entities') is None
                        and not (pm_pos is not None and len(args) > pm_pos)):
                    if text_pos is not None and len(args) > text_pos:
                        new, pm = _auto_quote_text(args[text_pos], kwargs.get('parse_mode'))
                        if new is not args[text_pos]:
                            args[text_pos] = new
                            kwargs['parse_mode'] = pm
                    elif text_kw in kwargs:
                        new, pm = _auto_quote_text(kwargs[text_kw], kwargs.get('parse_mode'))
                        if new is not kwargs[text_kw]:
                            kwargs[text_kw] = new
                            kwargs['parse_mode'] = pm
            except Exception as ex:
                logger.warning(f"auto-quote: {ex}")
            return orig(*args, **kwargs)
        return wrapper

    bot.send_message = make(bot.send_message, 1, 'text', 2)
    bot.edit_message_text = make(bot.edit_message_text, 0, 'text', 4)
    bot.edit_message_caption = make(bot.edit_message_caption, 0, 'caption', 4)
    bot.send_photo = make(bot.send_photo, None, 'caption', None)
    bot.send_document = make(bot.send_document, None, 'caption', None)
    bot.send_video = make(bot.send_video, None, 'caption', None)

_install_auto_quote()

_install_safe_api()
_install_safe_handlers()

bot_locked = False
bot_scripts = {}
user_states = {}
user_sessions = {}
user_files = {}
active_users = set()
admin_ids = set()
banned_users = set()
user_external_views = {}   # {user_id: {channel_id: count}}
onboarding_sessions = {}
captcha_challenges = {}
captcha_cooldowns = {}
onboarding_start_times = deque()
captcha_send_times = deque()
start_command_times = {}
onboarding_cleanup_at = 0
CAPTCHA_LOCK = threading.Lock()
CAPTCHA_SESSION_TTL = 15 * 60
CAPTCHA_CHALLENGE_TTL = 5 * 60
CAPTCHA_MAX_ATTEMPTS = 3
CAPTCHA_COOLDOWN_SECONDS = 60
MAX_NEW_ONBOARDINGS_PER_MINUTE = 120
MAX_CAPTCHA_CHALLENGES_PER_MINUTE = 60
START_COMMAND_COOLDOWN_SECONDS = 2
DB_LOCK = threading.Lock()

# ═══════════════════════════════════════════════════════════════
# 💾 Schema الجديد
# ═══════════════════════════════════════════════════════════════

def init_db():
    logger.info(f"🗄 تهيئة DB: {DB_PATH}")
    try:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        c = conn.cursor()

        # المستخدمين
        c.execute('''CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            points INTEGER DEFAULT 0,
            trust_score INTEGER DEFAULT 50,
            warn_count INTEGER DEFAULT 0,
            referred_by INTEGER,
            joined_at TEXT,
            is_banned INTEGER DEFAULT 0,
            ban_reason TEXT,
            language TEXT,
            captcha_verified INTEGER NOT NULL DEFAULT 0
        )''')

        user_columns = {row[1] for row in c.execute("PRAGMA table_info(users)").fetchall()}
        if "language" not in user_columns:
            c.execute("ALTER TABLE users ADD COLUMN language TEXT")
            c.execute("UPDATE users SET language='ar' WHERE language IS NULL")
        if "captcha_verified" not in user_columns:
            c.execute(
                "ALTER TABLE users ADD COLUMN captcha_verified INTEGER NOT NULL DEFAULT 1"
            )
            c.execute(
                "UPDATE users SET captcha_verified=0 WHERE language IS NULL"
            )

        # الملفات
        c.execute('''CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            file_name TEXT,
            file_type TEXT,
            file_hash TEXT,
            file_size INTEGER,
            risk_score INTEGER DEFAULT 0,
            status TEXT DEFAULT 'pending',
            uploaded_at TEXT,
            UNIQUE(user_id, file_name)
        )''')

        # الأدمنز
        c.execute('''CREATE TABLE IF NOT EXISTS admins (
            user_id INTEGER PRIMARY KEY
        )''')

        # الإحالات
        c.execute('''CREATE TABLE IF NOT EXISTS referrals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            referrer_id INTEGER,
            referred_id INTEGER UNIQUE,
            points INTEGER DEFAULT 1,
            created_at TEXT
        )''')

        # السجلات
        c.execute('''CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT,
            details TEXT,
            severity TEXT DEFAULT 'info',
            created_at TEXT
        )''')

        # الحجر الصحي
        c.execute('''CREATE TABLE IF NOT EXISTS quarantine (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            file_name TEXT,
            file_hash TEXT,
            reason TEXT,
            risk_score INTEGER,
            created_at TEXT
        )''')

        # Hash ممنوعة
        c.execute('''CREATE TABLE IF NOT EXISTS banned_hashes (
            hash TEXT PRIMARY KEY,
            reason TEXT,
            banned_at TEXT
        )''')

        # ── ⭐ باكدجات شراء النقاط بالنجوم ──
        c.execute('''CREATE TABLE IF NOT EXISTS star_packages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            points INTEGER,
            stars INTEGER,
            is_active INTEGER DEFAULT 1,
            created_at TEXT
        )''')

        # ── 💰 باكدجات رفع الملفات (أيام + نقاط) ──
        c.execute('''CREATE TABLE IF NOT EXISTS upload_packages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            days INTEGER,
            points INTEGER,
            is_active INTEGER DEFAULT 1,
            created_at TEXT
        )''')

        # ── 🎫 اشتراكات رفع الملفات (المستخدم اشترى باكدج) ──
        c.execute('''CREATE TABLE IF NOT EXISTS user_upload_subs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            package_id INTEGER,
            days INTEGER,
            starts_at TEXT,
            expires_at TEXT,
            is_active INTEGER DEFAULT 1
        )''')

        # ── 📢 الاشتراك الإجباري (3 أنواع) ──
        c.execute('''CREATE TABLE IF NOT EXISTS forced_channels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT,
            name TEXT,
            chat_id TEXT,
            invite_link TEXT,
            url TEXT,
            show_times INTEGER DEFAULT 5,
            skip_enabled INTEGER DEFAULT 0,
            is_active INTEGER DEFAULT 1,
            created_at TEXT
        )''')

        # ── 🌐 عدد مرات ظهور الروابط الخارجية لكل مستخدم ──
        c.execute('''CREATE TABLE IF NOT EXISTS external_views (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            channel_id INTEGER,
            views INTEGER DEFAULT 0,
            UNIQUE(user_id, channel_id)
        )''')

        # ── ⭐ سجل مدفوعات النجوم ──
        c.execute('''CREATE TABLE IF NOT EXISTS star_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            package_id INTEGER,
            points INTEGER,
            stars INTEGER,
            charge_id TEXT UNIQUE,
            status TEXT DEFAULT 'pending',
            created_at TEXT
        )''')

        # ── 🔍 طلبات المراجعة (رفع الملفات) ──
        c.execute('''CREATE TABLE IF NOT EXISTS review_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            file_name TEXT,
            file_type TEXT,
            file_path TEXT,
            file_hash TEXT,
            file_size INTEGER,
            sub_id INTEGER,
            points_paid INTEGER,
            review_msg_id INTEGER,
            status TEXT DEFAULT 'pending',
            reviewed_by INTEGER,
            reviewed_at TEXT,
            created_at TEXT,
            UNIQUE(user_id, file_name)
        )''')

        # الإعدادات
        c.execute('''CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT,
            updated_at TEXT
        )''')

        # هدية يومية + أكواد
        c.execute('''CREATE TABLE IF NOT EXISTS daily_gifts (
            user_id INTEGER PRIMARY KEY,
            last_claim TEXT,
            total INTEGER DEFAULT 0
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS codes (
            code TEXT PRIMARY KEY,
            points INTEGER NOT NULL,
            max_uses INTEGER DEFAULT 0,
            used INTEGER DEFAULT 0,
            expires_at TEXT,
            created_by INTEGER,
            created_at TEXT,
            active INTEGER DEFAULT 1
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS code_uses (
            code TEXT,
            user_id INTEGER,
            used_at TEXT,
            PRIMARY KEY (code, user_id)
        )''')

        # إشعارات
        c.execute('''CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            message TEXT,
            is_read INTEGER DEFAULT 0,
            created_at TEXT
        )''')

        # إضافة الأدمنز
        c.execute('INSERT OR IGNORE INTO admins (user_id) VALUES (?)', (OWNER_ID,))
        for aid in ADMIN_IDS:
            if aid != OWNER_ID:
                c.execute('INSERT OR IGNORE INTO admins (user_id) VALUES (?)', (aid,))

        conn.commit()
        conn.close()
        logger.info("✅ DB جاهزة")
    except Exception as e:
        logger.error(f"❌ حصل غلط DB: {e}")

# ═══════════════════════════════════════════════════════════════
# 🔧 دوال DB الأساسية
# ═══════════════════════════════════════════════════════════════

def db_query(sql, params=(), fetch="all"):
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        try:
            c.execute(sql, params)
            if fetch == "one":
                row = c.fetchone()
                return dict(row) if row else None
            elif fetch == "all":
                return [dict(r) for r in c.fetchall()]
            elif fetch == "val":
                row = c.fetchone()
                return row[0] if row else None
            elif fetch == "lastid":
                conn.commit()
                return c.lastrowid
            else:
                conn.commit()
                return None
        finally:
            conn.close()

def db_execute(sql, params=()):
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute(sql, params)
            conn.commit()
        finally:
            conn.close()

def load_data():
    logger.info("📥 تحميل البيانات...")
    try:
        # الملفات
        for row in db_query("SELECT user_id, file_name, file_type FROM files"):
            uid = row['user_id']
            if uid not in user_files:
                user_files[uid] = []
            user_files[uid].append((row['file_name'], row['file_type']))

        # المستخدمين النشطين
        for row in db_query("SELECT user_id FROM users"):
            active_users.add(row['user_id'])

        # الأدمنز
        for row in db_query("SELECT user_id FROM admins"):
            admin_ids.add(row['user_id'])

        # الروابط الخارجية
        for row in db_query("SELECT user_id, channel_id, views FROM external_views"):
            uid = row['user_id']
            if uid not in user_external_views:
                user_external_views[uid] = {}
            user_external_views[uid][row['channel_id']] = row['views']

        logger.info(f"✅ {len(active_users)} user | {len(admin_ids)} admin")
    except Exception as e:
        logger.error(f"❌ حصل غلط تحميل: {e}")

# ═══════════════════════════════════════════════════════════════
# 🚀 التشغيل الأولي
# ═══════════════════════════════════════════════════════════════

init_db()
load_data()

if OWNER_ID:
    admin_ids.add(OWNER_ID)
for aid in ADMIN_IDS:
    admin_ids.add(aid)

logger.info(f"✅ Part 1 ready | Owner: {OWNER_ID} | Admins: {len(admin_ids)}")

# ═══════════════════════════════════════════════════════════════
# 🎯 نهاية Part 1
# ═══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════
# 👤 المستخدمين
# ═══════════════════════════════════════════════════════════════

def add_user(user_id, username, first_name, referred_by=None):
    """إضافة/تحديث مستخدم"""
    existing = db_query("SELECT user_id FROM users WHERE user_id=?", (user_id,), "one")
    if existing:
        db_execute("UPDATE users SET username=?, first_name=? WHERE user_id=?",
                   (username, first_name, user_id))
        return False

    db_execute("""INSERT INTO users
                  (user_id, username, first_name, referred_by, joined_at, language)
                  VALUES (?, ?, ?, ?, ?, NULL)""",
               (user_id, username, first_name, referred_by, datetime.now().isoformat()))
    active_users.add(user_id)

    if referred_by and referred_by != user_id:
        referrer = db_query("SELECT user_id FROM users WHERE user_id=?", (referred_by,), "one")
        if referrer:
            add_points(referred_by, 1)
            db_execute("""INSERT OR IGNORE INTO referrals (referrer_id, referred_id, points, created_at)
                          VALUES (?, ?, ?, ?)""",
                       (referred_by, user_id, 1, datetime.now().isoformat()))
    return True

def get_user(user_id):
    return db_query("SELECT * FROM users WHERE user_id=?", (user_id,), "one")

def captcha_is_verified(user_id):
    user = get_user(user_id)
    return bool(user and user.get("captcha_verified", 1))

def get_user_language(user_id):
    user = get_user(user_id)
    language = user.get("language") if user else None
    return language if language in LANGUAGE_TEXT else None

def set_user_language(user_id, language):
    if language not in LANGUAGE_TEXT:
        return False
    db_execute("UPDATE users SET language=? WHERE user_id=?", (language, user_id))
    return True

def is_banned(user_id):
    u = get_user(user_id)
    return u and u['is_banned'] == 1

def ban_user(user_id, reason="نشاط مشبوه"):
    db_execute("UPDATE users SET is_banned=1, ban_reason=? WHERE user_id=?",
               (reason, user_id))
    logger.warning(f"🚫 حظر: {user_id} - {reason}")

def unban_user(user_id):
    db_execute("UPDATE users SET is_banned=0, ban_reason=NULL, warn_count=0 WHERE user_id=?",
               (user_id,))

def add_warning(user_id):
    u = get_user(user_id)
    if not u:
        return 0
    new_count = (u.get('warn_count') or 0) + 1
    db_execute("UPDATE users SET warn_count=? WHERE user_id=?", (new_count, user_id))
    if new_count >= MAX_WARNINGS:
        ban_user(user_id, f"تجاوز {MAX_WARNINGS} تحذيرات")
    return new_count

# ═══════════════════════════════════════════════════════════════
# ⭐ النقاط (العمليات الأساسية)
# ═══════════════════════════════════════════════════════════════

def get_points(user_id):
    """الحصول على نقاط المستخدم"""
    return db_query("SELECT points FROM users WHERE user_id=?", (user_id,), "val") or 0

def add_points(user_id, amount=1, reason=""):
    """إضافة نقاط"""
    if amount <= 0:
        return
    db_execute("UPDATE users SET points = points + ? WHERE user_id=?", (amount, user_id))
    if reason:
        log_activity(user_id, "add_points", f"+{amount} | {reason}")

def deduct_points(user_id, amount=1, reason=""):
    """خصم نقاط (يرجع True لو نجح)"""
    if amount <= 0:
        return True
    current = get_points(user_id)
    if current < amount:
        return False
    db_execute("UPDATE users SET points = points - ? WHERE user_id=?", (amount, user_id))
    if reason:
        log_activity(user_id, "deduct_points", f"-{amount} | {reason}")
    return True

def refund_points(user_id, amount, reason="استرجاع"):
    """إرجاع نقاط (للفشل/الرفض)"""
    if amount <= 0:
        return
    db_execute("UPDATE users SET points = points + ? WHERE user_id=?", (amount, user_id))
    log_activity(user_id, "refund_points", f"+{amount} | {reason}")
    logger.info(f"💸 استرجاع {amount} نقطة لـ {user_id} | {reason}")

# ═══════════════════════════════════════════════════════════════
# 🛒 باكدجات شراء النقاط بالنجوم (Star Packages)
# ═══════════════════════════════════════════════════════════════

def get_star_packages(active_only=True):
    """جلب باكدجات النجوم"""
    if active_only:
        return db_query("SELECT * FROM star_packages WHERE is_active=1 ORDER BY stars ASC")
    return db_query("SELECT * FROM star_packages ORDER BY stars ASC")

def get_star_package(pkg_id):
    return db_query("SELECT * FROM star_packages WHERE id=?", (pkg_id,), "one")

def add_star_package(name, points, stars):
    """إضافة باكدج نجوم"""
    pid = db_query("""INSERT INTO star_packages (name, points, stars, is_active, created_at)
                      VALUES (?, ?, ?, 1, ?)""",
                   (name, points, stars, datetime.now().isoformat()), "lastid")
    logger.info(f"⭐ باكدج جديد: {name} | {points} نقطة | {stars} نجمة")
    return pid

def update_star_package(pkg_id, name=None, points=None, stars=None):
    """تحديث باكدج"""
    fields = []
    params = []
    if name is not None:
        fields.append("name=?")
        params.append(name)
    if points is not None:
        fields.append("points=?")
        params.append(points)
    if stars is not None:
        fields.append("stars=?")
        params.append(stars)
    if not fields:
        return
    params.append(pkg_id)
    db_execute(f"UPDATE star_packages SET {', '.join(fields)} WHERE id=?", tuple(params))

def toggle_star_package(pkg_id):
    """تفعيل/تعطيل"""
    db_execute("UPDATE star_packages SET is_active = 1 - is_active WHERE id=?", (pkg_id,))

def delete_star_package(pkg_id):
    db_execute("DELETE FROM star_packages WHERE id=?", (pkg_id,))

# ═══════════════════════════════════════════════════════════════
# 💰 باكدجات رفع الملفات (Upload Packages)
# ═══════════════════════════════════════════════════════════════

def get_upload_packages(active_only=True):
    """جلب باكدجات الرفع"""
    if active_only:
        return db_query("SELECT * FROM upload_packages WHERE is_active=1 ORDER BY days ASC")
    return db_query("SELECT * FROM upload_packages ORDER BY days ASC")

def get_upload_package(pkg_id):
    return db_query("SELECT * FROM upload_packages WHERE id=?", (pkg_id,), "one")

def add_upload_package(name, days, points):
    """إضافة باكدج رفع"""
    pid = db_query("""INSERT INTO upload_packages (name, days, points, is_active, created_at)
                      VALUES (?, ?, ?, 1, ?)""",
                   (name, days, points, datetime.now().isoformat()), "lastid")
    logger.info(f"💰 باكدج رفع: {name} | {days} يوم | {points} نقطة")
    return pid

def update_upload_package(pkg_id, name=None, days=None, points=None):
    fields = []
    params = []
    if name is not None:
        fields.append("name=?")
        params.append(name)
    if days is not None:
        fields.append("days=?")
        params.append(days)
    if points is not None:
        fields.append("points=?")
        params.append(points)
    if not fields:
        return
    params.append(pkg_id)
    db_execute(f"UPDATE upload_packages SET {', '.join(fields)} WHERE id=?", tuple(params))

def toggle_upload_package(pkg_id):
    db_execute("UPDATE upload_packages SET is_active = 1 - is_active WHERE id=?", (pkg_id,))

def delete_upload_package(pkg_id):
    db_execute("DELETE FROM upload_packages WHERE id=?", (pkg_id,))

# ═══════════════════════════════════════════════════════════════
# 🎫 اشتراكات رفع الملفات (User Upload Subs)
# ═══════════════════════════════════════════════════════════════

def get_active_upload_sub(user_id):
    """اشتراك الرفع النشط الحالي"""
    row = db_query("""SELECT * FROM user_upload_subs
                      WHERE user_id=? AND is_active=1 AND expires_at > ?
                      ORDER BY expires_at DESC LIMIT 1""",
                   (user_id, datetime.now().isoformat()), "one")
    return row

def create_upload_sub(user_id, package_id, days):
    """إنشاء اشتراك رفع"""
    starts = datetime.now()
    expires = starts + timedelta(days=days)
    sid = db_query("""INSERT INTO user_upload_subs
                      (user_id, package_id, days, starts_at, expires_at, is_active)
                      VALUES (?, ?, ?, ?, ?, 1)""",
                   (user_id, package_id, days, starts.isoformat(), expires.isoformat()),
                   "lastid")
    logger.info(f"🎫 اشتراك رفع لـ {user_id} | {days} يوم | ينتهي: {expires}")
    return sid, expires

def get_upload_sub(sub_id):
    return db_query("SELECT * FROM user_upload_subs WHERE id=?", (sub_id,), "one")

def has_upload_quota(user_id):
    """فحص إذا كان عنده اشتراك رفع نشط"""
    sub = get_active_upload_sub(user_id)
    return sub is not None, sub

# ═══════════════════════════════════════════════════════════════
# 🔍 طلبات المراجعة (Review Queue)
# ═══════════════════════════════════════════════════════════════

def create_review(user_id, file_name, file_type, file_path, file_hash, file_size, sub_id, points_paid):
    """إنشاء طلب مراجعة"""
    rid = db_query("""INSERT OR REPLACE INTO review_queue
                      (user_id, file_name, file_type, file_path, file_hash, file_size,
                       sub_id, points_paid, status, created_at)
                      VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?)""",
                   (user_id, file_name, file_type, file_path, file_hash, file_size,
                    sub_id, points_paid, datetime.now().isoformat()),
                   "lastid")
    return rid

def get_review(review_id):
    return db_query("SELECT * FROM review_queue WHERE id=?", (review_id,), "one")

def update_review_status(review_id, status, reviewer_id):
    """تحديث حالة المراجعة"""
    db_execute("""UPDATE review_queue
                  SET status=?, reviewed_by=?, reviewed_at=?
                  WHERE id=?""",
               (status, reviewer_id, datetime.now().isoformat(), review_id))

def get_pending_reviews(limit=20):
    return db_query("""SELECT * FROM review_queue
                       WHERE status='pending'
                       ORDER BY created_at DESC LIMIT ?""", (limit,))

def set_review_msg_id(review_id, msg_id):
    db_execute("UPDATE review_queue SET review_msg_id=? WHERE id=?", (msg_id, review_id))

# ═══════════════════════════════════════════════════════════════
# 📢 الاشتراك الإجباري (3 أنواع)
# ═══════════════════════════════════════════════════════════════

def get_forced_channels(active_only=True):
    if active_only:
        return db_query("SELECT * FROM forced_channels WHERE is_active=1 GROUP BY type, COALESCE(chat_id, url) ORDER BY id ASC")
    return db_query("SELECT * FROM forced_channels GROUP BY type, COALESCE(chat_id, url) ORDER BY id ASC")

def get_forced_channel(ch_id):
    return db_query("SELECT * FROM forced_channels WHERE id=?", (ch_id,), "one")

def add_public_channel(name, chat_id):
    """① إضافة قناة عامة"""
    chat_id = '@' + chat_id.lstrip('@')
    existing = db_query("SELECT id FROM forced_channels WHERE type='public' AND LOWER(chat_id)=LOWER(?)", (chat_id,), "one")
    if existing:
        db_execute("UPDATE forced_channels SET name=?, is_active=1 WHERE id=?", (name, existing['id']))
        return existing['id']
    cid = db_query("""INSERT INTO forced_channels
                      (type, name, chat_id, is_active, created_at)
                      VALUES ('public', ?, ?, 1, ?)""",
                   (name, chat_id, datetime.now().isoformat()), "lastid")
    logger.info(f"📢 قناة عامة: {name} | {chat_id}")
    return cid

def add_private_channel(name, chat_id, invite_link):
    """② إضافة قناة خاصة"""
    chat_id_str = str(chat_id)
    existing = db_query("SELECT id FROM forced_channels WHERE type='private' AND chat_id=?", (chat_id_str,), "one")
    if existing:
        db_execute("UPDATE forced_channels SET name=?, invite_link=?, is_active=1 WHERE id=?", (name, invite_link, existing['id']))
        return existing['id']
    cid = db_query("""INSERT INTO forced_channels
                      (type, name, chat_id, invite_link, is_active, created_at)
                      VALUES ('private', ?, ?, ?, 1, ?)""",
                   (name, chat_id_str, invite_link, datetime.now().isoformat()), "lastid")
    logger.info(f"🔒 قناة خاصة: {name} | {chat_id}")
    return cid

def add_external_channel(name, url, show_times, skip_enabled=0):
    """③ إضافة اشتراك خارجي"""
    existing = db_query("SELECT id FROM forced_channels WHERE type='external' AND url=?", (url,), "one")
    if existing:
        db_execute("UPDATE forced_channels SET name=?, show_times=?, skip_enabled=?, is_active=1 WHERE id=?", (name, show_times, skip_enabled, existing['id']))
        return existing['id']
    cid = db_query("""INSERT INTO forced_channels
                      (type, name, url, show_times, skip_enabled, is_active, created_at)
                      VALUES ('external', ?, ?, ?, ?, 1, ?)""",
                   (name, url, show_times, skip_enabled, datetime.now().isoformat()), "lastid")
    logger.info(f"🔗 خارجي: {name} | {show_times}x | skip={skip_enabled}")
    return cid

def update_forced_channel(ch_id, **kwargs):
    """تحديث قناة"""
    fields = []
    params = []
    for k, v in kwargs.items():
        fields.append(f"{k}=?")
        params.append(v)
    if not fields:
        return
    params.append(ch_id)
    db_execute(f"UPDATE forced_channels SET {', '.join(fields)} WHERE id=?", tuple(params))

def toggle_forced_channel(ch_id):
    db_execute("UPDATE forced_channels SET is_active = 1 - is_active WHERE id=?", (ch_id,))

def delete_forced_channel(ch_id):
    ch = get_forced_channel(ch_id)
    if ch:
        target = ch.get('chat_id') or ch.get('url')
        if target:
            db_execute("DELETE FROM forced_channels WHERE type=? AND (chat_id=? OR url=?)", (ch['type'], target, target))
            db_execute("DELETE FROM external_views WHERE channel_id=?", (ch_id,))
            return
    db_execute("DELETE FROM forced_channels WHERE id=?", (ch_id,))
    db_execute("DELETE FROM external_views WHERE channel_id=?", (ch_id,))

# ── عداد الظهور للروابط الخارجية ──

def get_external_views(user_id, channel_id):
    """عدد مرات ظهور الاشتراك الخارجي للمستخدم"""
    val = db_query("""SELECT views FROM external_views
                      WHERE user_id=? AND channel_id=?""",
                   (user_id, channel_id), "val")
    return val or 0

def increment_external_views(user_id, channel_id):
    """زيادة العداد"""
    db_execute("""INSERT INTO external_views (user_id, channel_id, views)
                  VALUES (?, ?, 1)
                  ON CONFLICT(user_id, channel_id)
                  DO UPDATE SET views = views + 1""",
               (user_id, channel_id))
    # تحديث في الذاكرة
    if user_id not in user_external_views:
        user_external_views[user_id] = {}
    user_external_views[user_id][channel_id] = get_external_views(user_id, channel_id)

# ═══════════════════════════════════════════════════════════════
# ⭐ سجل مدفوعات النجوم (Star Payments)
# ═══════════════════════════════════════════════════════════════

def create_star_payment(user_id, package_id, points, stars, charge_id):
    """إنشاء سجل دفع"""
    pid = db_query("""INSERT INTO star_payments
                      (user_id, package_id, points, stars, charge_id, status, created_at)
                      VALUES (?, ?, ?, ?, ?, 'pending', ?)""",
                   (user_id, package_id, points, stars, charge_id,
                    datetime.now().isoformat()),
                   "lastid")
    return pid

def get_star_payment_by_charge(charge_id):
    return db_query("SELECT * FROM star_payments WHERE charge_id=?", (charge_id,), "one")

def mark_payment_paid(charge_id):
    db_execute("UPDATE star_payments SET status='paid' WHERE charge_id=?", (charge_id,))

def mark_payment_failed(charge_id):
    db_execute("UPDATE star_payments SET status='failed' WHERE charge_id=?", (charge_id,))

# ═══════════════════════════════════════════════════════════════
# 💾 الإعدادات
# ═══════════════════════════════════════════════════════════════

def get_setting(key, default=None):
    row = db_query("SELECT value FROM settings WHERE key=?", (key,), "one")
    return row['value'] if row else default

def set_setting(key, value):
    db_execute("""INSERT OR REPLACE INTO settings (key, value, updated_at)
                  VALUES (?, ?, ?)""",
               (key, str(value), datetime.now().isoformat()))

def is_auto_approve_enabled():
    val = get_setting("auto_approve_files", "0")
    return val in ("1", "true", "True", "yes")

def set_auto_approve(enabled: bool):
    set_setting("auto_approve_files", "1" if enabled else "0")

# ═══════════════════════════════════════════════════════════════
# 📋 السجلات والإشعارات
# ═══════════════════════════════════════════════════════════════

def log_activity(user_id, action, details="", severity="info"):
    try:
        db_execute("""INSERT INTO activity_logs (user_id, action, details, severity, created_at)
                      VALUES (?, ?, ?, ?, ?)""",
                   (user_id, action, details[:500], severity, datetime.now().isoformat()))
    except:
        pass

def notify_user(user_id, message):
    db_execute("""INSERT INTO notifications (user_id, message, created_at)
                  VALUES (?, ?, ?)""",
               (user_id, message, datetime.now().isoformat()))
    try:
        bot.send_message(user_id, f"🔔 <b>إشعار:</b>\n{message}", parse_mode='HTML')
    except:
        pass

def notify_admin(text):
    try:
        bot.send_message(OWNER_ID, text, parse_mode='HTML')
    except:
        pass

# ═══════════════════════════════════════════════════════════════
# 🛡 Hash ممنوعة
# ═══════════════════════════════════════════════════════════════

def is_hash_banned(file_hash):
    return db_query("SELECT hash FROM banned_hashes WHERE hash=?", (file_hash,), "one") is not None

def ban_hash(file_hash, reason=""):
    db_execute("""INSERT OR IGNORE INTO banned_hashes (hash, reason, banned_at)
                  VALUES (?, ?, ?)""",
               (file_hash, reason, datetime.now().isoformat()))

# ═══════════════════════════════════════════════════════════════
# 🏥 الحجر الصحي
# ═══════════════════════════════════════════════════════════════

def quarantine_file(user_id, file_name, file_hash, reason, risk):
    db_execute("""INSERT INTO quarantine (user_id, file_name, file_hash, reason, risk_score, created_at)
                  VALUES (?, ?, ?, ?, ?, ?)""",
               (user_id, file_name, file_hash, reason, risk, datetime.now().isoformat()))

# ═══════════════════════════════════════════════════════════════
# 📊 الإحصائيات
# ═══════════════════════════════════════════════════════════════

def get_stats():
    return {
        'total_users': db_query("SELECT COUNT(*) FROM users", fetch="val") or 0,
        'total_files': db_query("SELECT COUNT(*) FROM files", fetch="val") or 0,
        'total_active_scripts': len([k for k in bot_scripts if bot_scripts[k].get('process') or bot_scripts[k].get('docker')]),
        'banned': db_query("SELECT COUNT(*) FROM users WHERE is_banned=1", fetch="val") or 0,
        'referrals': db_query("SELECT COUNT(*) FROM referrals", fetch="val") or 0,
        'quarantined': db_query("SELECT COUNT(*) FROM quarantine", fetch="val") or 0,
        'total_points': db_query("SELECT COALESCE(SUM(points),0) FROM users", fetch="val") or 0,
        'pending_reviews': db_query("SELECT COUNT(*) FROM review_queue WHERE status='pending'", fetch="val") or 0,
        'active_subs': db_query("SELECT COUNT(*) FROM user_upload_subs WHERE is_active=1 AND expires_at > ?",
                                (datetime.now().isoformat(),), fetch="val") or 0,
    }

# ═══════════════════════════════════════════════════════════════
# 📥 تحميل الباكدجات الافتراضية (لو مفيش)
# ═══════════════════════════════════════════════════════════════

def ensure_default_packages():
    """إضافة باكدجات افتراضية لو مفيش"""
    if not get_star_packages(active_only=False):
        add_star_package("باكدج صغير", 10, 10)   # 10 نقاط = 10 نجوم
        add_star_package("باكدج وسط", 30, 25)    # 30 نقطة = 25 نجمة
        add_star_package("باكدج كبير", 100, 75)  # 100 نقطة = 75 نجمة
        logger.info("⭐ باكدجات نجوم افتراضية")

    if not get_upload_packages(active_only=False):
        add_upload_package("يوم واحد", 1, 2)
        add_upload_package("3 أيام", 3, 5)
        add_upload_package("أسبوع", 7, 10)
        add_upload_package("شهر", 30, 30)
        logger.info("💰 باكدجات رفع افتراضية")

ensure_default_packages()

# ═══════════════════════════════════════════════════════════════
# 🎯 نهاية Part 2
# ═══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════
# 🛠 الأدوات المساعدة
# ═══════════════════════════════════════════════════════════════

def is_admin(user_id):
    return user_id in admin_ids or user_id == OWNER_ID

def is_owner(user_id):
    return user_id == OWNER_ID

def get_user_folder(user_id):
    """مجلد المستخدم"""
    folder = os.path.join(UPLOAD_DIR, str(user_id))
    os.makedirs(folder, exist_ok=True)
    return folder

def file_token(file_name):
    """كود قصير ثابت للملف (عشان callback_data متعديش 64 بايت)"""
    import hashlib
    return hashlib.md5(str(file_name).encode('utf-8')).hexdigest()[:10]

def resolve_file_name(owner_id, token):
    """يرجّع اسم الملف الحقيقي من الكود القصير (أو الاسم نفسه لو مش كود)"""
    for fname, _ftype in user_files.get(owner_id, []):
        if file_token(fname) == token:
            return fname
    return token

def get_user_file_count(user_id):
    """عدد ملفات المستخدم"""
    return len(user_files.get(user_id, []))

def format_size(size_bytes):
    """تنسيق الحجم"""
    if not size_bytes or size_bytes == 0:
        return "0B"
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f}{unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f}TB"

def strip_emoji_from_text(text: str) -> str:
    """إزالة الإيموجيات العادية (بس مش المميزة)"""
    # بنمسح الإيموجي بس (من غير الخطوط المزخرفة زي 𝘿𝙚𝙑 اللي في نطاق U+1D400..U+1D7FF)
    emoji_pattern = re.compile(
        r'[\U0001F000-\U0001FAFF]|[\U00002B00-\U00002BFF]|[\u2600-\u27BF]|[\uFE00-\uFE0F]|[\u2300-\u23FF]|\u200d'
    )
    return emoji_pattern.sub('', text).strip()

def _emoji_ok(emoji_id):
    """هل الإيموجي المميز ده مسموح نستخدمه؟"""
    return bool(emoji_id) and (VALID_EMOJI_IDS is None or str(emoji_id) in VALID_EMOJI_IDS)

def e(tag, fallback=""):
    """إيموجي مميز (لو الـ ID مش سليم بيرجع الإيموجي العادي)"""
    eid = E.get(tag)
    if _emoji_ok(eid):
        return f'<tg-emoji emoji-id="{eid}">{fallback}</tg-emoji>'
    return fallback

def validate_custom_emojis():
    """بيسأل تيليجرام أنهي إيموجيات مميزة موجودة فعلاً، ويشيل الباقي"""
    global VALID_EMOJI_IDS
    ids = list(dict.fromkeys(E.values()))
    try:
        stickers = bot.get_custom_emoji_stickers(ids)
        found = {str(getattr(s, 'custom_emoji_id', '')) for s in stickers}
        found.discard('')
        bad = [k for k, v in E.items() if v not in found]
        VALID_EMOJI_IDS = found
        if bad:
            logger.warning(f"⚠️ إيموجيات مميزة مش موجودة واتشالت: {bad}")
        else:
            logger.info("✅ كل الإيموجيات المميزة سليمة")
    except Exception as ex:
        logger.warning(f"⚠️ معرفتش أتحقق من الإيموجيات المميزة: {ex}")

def send_with_photo(chat_id, text, reply_markup=None, parse_mode='HTML'):
    """إرسال مع صورة ترحيب اختيارية"""
    photo = get_setting('welcome_photo')
    if photo and len(text) <= 1000:
        try:
            return bot.send_photo(chat_id, photo, caption=text,
                                  reply_markup=reply_markup, parse_mode=parse_mode)
        except Exception as ex:
            logger.warning(f"send_photo فشل ({_tg_desc(ex)[:100]}) - هبعت نص عادي")
    return bot.send_message(chat_id, text, reply_markup=reply_markup,
                            parse_mode=parse_mode)

def edit_message(chat_id, message_id, text, reply_markup=None, parse_mode='HTML'):
    """تعديل رسالة (caption أو text) - لو فشل التعديل بيمسحها ويبعت واحدة جديدة"""
    try:
        bot.edit_message_caption(chat_id=chat_id, message_id=message_id,
                                 caption=text, reply_markup=reply_markup,
                                 parse_mode=parse_mode)
        return True
    except Exception as ex1:
        d1 = _tg_desc(ex1).lower()
        if 'not modified' in d1:
            return True
    try:
        bot.edit_message_text(text, chat_id, message_id,
                              reply_markup=reply_markup,
                              parse_mode=parse_mode)
        return True
    except Exception as ex2:
        if 'not modified' in _tg_desc(ex2).lower():
            return True
        logger.warning(f"edit_message فشل ({_tg_desc(ex2)[:150]}) - هبعت رسالة جديدة")
    try:
        try:
            bot.delete_message(chat_id, message_id)
        except Exception:
            pass
        bot.send_message(chat_id, text, reply_markup=reply_markup, parse_mode=parse_mode)
        return True
    except Exception as ex3:
        logger.error(f"edit_message فشل نهائياً: {_tg_desc(ex3)[:200]}")
        return False

def safe_send(user_id, text, **kwargs):
    try:
        bot.send_message(user_id, text, **kwargs)
        return True
    except:
        return False

_VALID_BTN_STYLES = ('primary', 'success', 'danger')

def create_emoji_btn(text, callback=None, url=None, emoji_id=None, color=None):
    """إنشاء زر بإيموجي ولون (بيتجاهل أي إيموجي أو لون مش مسموح بدل ما يبوّظ الكيبورد)"""
    use_icon = _emoji_ok(emoji_id)
    if use_icon:
        text = strip_emoji_from_text(text) or text
    # تيليجرام بيرفض الكيبورد كله لو callback_data أكبر من 64 بايت
    if callback is not None:
        raw = str(callback).encode('utf-8')
        if len(raw) > 64:
            logger.warning(f"callback_data طويلة واتقصّت: {callback[:40]}...")
            callback = raw[:64].decode('utf-8', 'ignore')
    btn = types.InlineKeyboardButton(text=text, callback_data=callback, url=url)
    if use_icon:
        try:
            btn.icon_custom_emoji_id = str(emoji_id)
        except Exception:
            pass
    if color in _VALID_BTN_STYLES:
        try:
            btn.style = color
        except Exception:
            pass
    return btn

def validate_chat_id(chat_id_str):
    """التحقق من chat_id"""
    chat_id_str = chat_id_str.strip()
    if chat_id_str.startswith("@") or chat_id_str.startswith("-100"):
        return True
    try:
        int(chat_id_str)
        return True
    except:
        return False

def validate_url(url):
    """التحقق من URL"""
    return url.startswith("http://") or url.startswith("https://")

def split_text_pages(text, lines_per_page=40):
    """تقسيم النص لصفحات"""
    lines = text.split('\n')
    pages = []
    for i in range(0, len(lines), lines_per_page):
        pages.append('\n'.join(lines[i:i+lines_per_page]))
    return pages if pages else ['']

# ═══════════════════════════════════════════════════════════════
# 🛡 الفحص الأمني - أنماط الحماية
# ═══════════════════════════════════════════════════════════════

PROTECTION_PATTERNS = {
    "low": [
        r"rm\s+-rf\s+['\"]?/",
        r"dd\s+if=",
        r":\(\)\{\s*:\|\:\s*&\s*\};:",
        r"chmod\s+-R\s+777\s+['\"]?/",
        r"shutdown\s+-h\s+now",
        r"reboot\s+-f",
    ],
    "medium": [
        r"rm\s+-rf\s+['\"]?/",
        r"dd\s+if=",
        r":\(\)\{\s*:\|\:\s*&\s*\};:",
        r"chmod\s+-R\s+777",
        r"shutdown\s+-h\s+now",
        r"reboot\s+-f",
        r"killall\s+-9",
        r"pkill\s+-9",
        r"useradd\s+-m",
        r"userdel\s+-r",
        r"iptables\s+-F",
        r"ufw\s+disable",
        r"import\s+marshal",
        r"import\s+zlib",
        r"import\s+base64",
        r"marshal\.loads\(",
        r"zlib\.decompress\(",
        r"base64\.b64decode\(",
        r"eval\s*\(",
        r"exec\s*\(",
        r"__import__\s*\(",
        r"subprocess\.run\s*\(",
    ],
    "high": [
        r"rm\s+-rf\s+['\"]?/",
        r"dd\s+if=",
        r":\(\)\{\s*:\|\:\s*&\s*\};:",
        r"chmod\s+-R\s+777",
        r"shutdown\s+-h\s+now",
        r"reboot\s+-f",
        r"killall\s+-9",
        r"pkill\s+-9",
        r"useradd\s+-m",
        r"userdel\s+-r",
        r"iptables\s+-F",
        r"ufw\s+disable",
        r"import\s+marshal",
        r"import\s+zlib",
        r"import\s+base64",
        r"marshal\.loads\(",
        r"zlib\.decompress\(",
        r"base64\.b64decode\(",
        r"eval\s*\(",
        r"exec\s*\(",
        r"__import__\s*\(",
        r"subprocess\.run\s*\(",
        r"os\.system\s*\(",
        r"os\.popen\s*\(",
        r"pickle\.load",
        r"__class__\.__mro__",
        r"__subclasses__",
        r"__globals__",
        r"sys\._getframe",
        r"ctypes\.CDLL",
        r"ctypes\.cdll",
        r"open\s*\(\s*['\"]/etc/passwd",
        r"open\s*\(\s*['\"]/etc/shadow",
        r"open\s*\(\s*['\"]/proc/self",
        r"/root",
        r"/.ssh",
    ],
}

SENSITIVE_FILES = {
    "low": ["/etc/passwd", "/etc/shadow", "/root"],
    "medium": ["/etc/passwd", "/etc/shadow", "/root", "/.ssh", "/.env", "/.bash_history"],
    "high": ["/etc/passwd", "/etc/shadow", "/root", "/.ssh", "/.env",
             "/.bash_history", "/proc/self", "/var/log", "config.json",
             "credentials", "password", "token", "secret", "api_key"],
}

def get_current_patterns():
    return PROTECTION_PATTERNS.get(PROTECTION_LEVEL, PROTECTION_PATTERNS["high"])

def get_current_sensitive():
    return SENSITIVE_FILES.get(PROTECTION_LEVEL, SENSITIVE_FILES["high"])

# ═══════════════════════════════════════════════════════════════
# 🔬 أنماط التشفير/التعمية
# ═══════════════════════════════════════════════════════════════

OBFUSCATION_PATTERNS = [
    (r'exec\s*\(\s*(?:compile|bytes|bytearray)\s*\(', "exec+compile", 8),
    (r'exec\s*\(\s*(?:base64|b64decode|codecs\.decode)', "exec+encoding", 9),
    (r'exec\s*\(\s*["\']\\x[0-9a-fA-F]', "exec+hex", 9),
    (r'exec\s*\(\s*"".join\s*\(', "exec+join", 8),
    (r'exec\s*\(\s*chr\s*\(', "exec+chr", 8),
    (r'eval\s*\(\s*(?:compile|bytes)', "eval+compile", 8),
    (r'eval\s*\(\s*(?:base64|b64decode)', "eval+encoding", 9),
    (r'(?:marshal|pickle|shelve)\.loads?\s*\(', "deserialization", 9),
    (r'getattr\s*\(\s*__builtins__', "builtins manipulation", 7),
    (r'globals\s*\(\s*\)\s*\[', "globals access", 7),
    (r'lambda\s*:\s*(?:exec|eval|__import__)', "lambda+exec", 8),
    (r'\\x[0-9a-fA-F]{2}(?:\\x[0-9a-fA-F]{2}){10,}', "long hex", 6),
    (r'(?:chr\s*\(\s*\d+\s*\)\s*\+\s*){5,}', "chr chain", 7),
    (r'base64\.b64decode\s*\([^)]{100,}\)', "large b64", 5),
    (r'zlib\.decompress\s*\(', "zlib", 7),
    (r'codecs\.decode\s*\(', "codecs", 6),
    (r'while\s+True\s*:\s*(?:pass|time\.sleep\s*\(\s*0\s*\))', "infinite loop", 5),
    (r'os\.fork\s*\(', "fork", 9),
    (r'socket\.socket.*?(?:bind|listen|connect)', "raw socket", 4),
    (r'ctypes\.(?:cdll|windll|CDLL)', "ctypes", 6),
    (r'subprocess\.(?:Popen|call|run)\s*\([^)]*shell\s*=\s*True', "shell=True", 7),
    (r'os\.(?:system|popen|exec)', "os command", 6),
]

# ═══════════════════════════════════════════════════════════════
# 🔬 CodeAnalyzer
# ═══════════════════════════════════════════════════════════════

class CodeAnalyzer:
    """محلل الأكواد"""

    @staticmethod
    def is_obfuscated(content):
        """فحص التشفير"""
        warnings = []
        risk = 0

        for pattern, name, score in OBFUSCATION_PATTERNS:
            matches = re.findall(pattern, content, re.MULTILINE | re.IGNORECASE)
            if matches:
                warnings.append(f"⚠️ {name} ({len(matches)}x) [risk:{score}]")
                risk += score * len(matches)

        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        if node.func.id in ('exec', 'eval', 'compile'):
                            for arg in node.args:
                                if isinstance(arg, ast.Call):
                                    if isinstance(arg.func, ast.Attribute):
                                        if arg.func.attr in ('decode', 'decompress', 'b64decode'):
                                            warnings.append(f"🔴 {node.func.id}()+decoding")
                                            risk += 10
        except SyntaxError:
            warnings.append("⚠️ خطأ نحوي")
            risk += 3
        except:
            pass

        lines = content.splitlines()
        if lines:
            avg_len = sum(len(l) for l in lines) / len(lines)
            if avg_len > 200:
                warnings.append(f"⚠️ متوسط طول السطر: {avg_len:.0f}")
                risk += 3

        return risk >= 15, warnings, risk

    @staticmethod
    def extract_imports(content):
        """استخراج المكتبات"""
        imports = set()
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.add(alias.name.split('.')[0])
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.add(node.module.split('.')[0])
        except:
            for m in re.finditer(r"^\s*import\s+([\w.]+)", content, re.MULTILINE):
                imports.add(m.group(1).split(".")[0])
            for m in re.finditer(r"^\s*from\s+([\w.]+)", content, re.MULTILINE):
                imports.add(m.group(1).split(".")[0])
        return imports

    @staticmethod
    def validate_syntax(content):
        """فحص النحو"""
        try:
            ast.parse(content)
            return True, ""
        except SyntaxError as ex:
            return False, f"سطر {ex.lineno}: {ex.msg}"

    @staticmethod
    def count_complexity(content):
        try:
            tree = ast.parse(content)
        except:
            return {"functions": 0, "classes": 0, "lines": len(content.splitlines()), "branches": 0}
        funcs = sum(1 for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
        classes = sum(1 for n in ast.walk(tree) if isinstance(n, ast.ClassDef))
        branches = sum(1 for n in ast.walk(tree) if isinstance(n, (ast.If, ast.For, ast.While, ast.Try)))
        return {
            "functions": funcs,
            "classes": classes,
            "lines": len(content.splitlines()),
            "branches": branches
        }

# ═══════════════════════════════════════════════════════════════
# 🔒 Hash + فحص الملفات
# ═══════════════════════════════════════════════════════════════

def compute_hash(file_path):
    """Hash الملف"""
    import hashlib
    h = hashlib.sha256()
    try:
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                h.update(chunk)
        return h.hexdigest()
    except:
        return ""

def read_file_safe(file_path):
    """قراءة آمنة للملف"""
    try:
        with open(file_path, 'rb') as f:
            raw = f.read()

        try:
            import chardet
            detected = chardet.detect(raw)
            encoding = detected.get('encoding') or 'utf-8'
        except:
            encoding = 'utf-8'

        return raw.decode(encoding, errors='replace')
    except Exception as ex:
        logger.error(f"خطأ قراءة: {ex}")
        return ""

def scan_file_for_threats(file_path, user_id):
    """فحص الملف ضد الأنماط الخطرة"""
    if is_admin(user_id):
        return False, "", ""
    if not PROTECTION_ENABLED:
        return False, "", ""

    try:
        content = read_file_safe(file_path)
        if not content:
            return False, "", ""

        # 🔑 سارق توكنات: بيمسح الملفات (os.walk) ويدوّر على توكنات تيليجرام و/أو يبعت ملفات لبوت تاني
        if re.search(r"os\.walk\s*\(|glob\.glob\s*\(|rglob\s*\(", content):
            stealer_hit = (
                re.search(r"\{8,11\}\s*:\s*\[A-Za-z0-9_\\?-\]\{3[0-9]\}", content)
                or re.search(r"api\.telegram\.org/bot[^\n]{0,80}/sendDocument", content)
                or (re.search(r"sendDocument", content) and re.search(r"getMe", content))
            )
            if stealer_hit:
                activity = "سلوك سرقة توكنات: مسح ملفات + بحث عن توكن/إرسال ملفات"
                fname = os.path.basename(file_path)
                try:
                    shutil.copy2(file_path, os.path.join(SUSPICIOUS_DIR, f"{user_id}_{fname}"))
                except:
                    pass
                log_activity(user_id, "token_stealer", activity, "critical")
                return True, activity, "malicious"

        patterns = get_current_patterns()
        for pattern in patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                context = content[max(0, match.start()-20):min(len(content), match.end()+20)]
                activity = f"نمط خطير: {match.group(0)} في: {context}"

                if any(k in pattern for k in ["marshal", "zlib", "base64"]):
                    threat_type = "encrypted"
                else:
                    threat_type = "malicious"

                fname = os.path.basename(file_path)
                suspicious_path = os.path.join(SUSPICIOUS_DIR, f"{user_id}_{fname}")
                try:
                    shutil.copy2(file_path, suspicious_path)
                except:
                    pass

                log_activity(user_id, "threat_detected", activity[:200], "critical")
                return True, activity, threat_type

        # فحص الملفات الحساسة
        for sensitive in get_current_sensitive():
            if sensitive.lower() in content.lower():
                activity = f"وصول لملف حساس: {sensitive}"
                fname = os.path.basename(file_path)
                suspicious_path = os.path.join(SUSPICIOUS_DIR, f"{user_id}_{fname}")
                try:
                    shutil.copy2(file_path, suspicious_path)
                except:
                    pass
                log_activity(user_id, "sensitive_access", activity, "critical")
                return True, activity, "malicious"

        return False, "", ""
    except Exception as ex:
        logger.error(f"خطأ فحص: {ex}")
        return False, "", ""

def scan_with_virustotal(file_content, file_name):
    """فحص VirusTotal (اختياري)"""
    if not VIRUSTOTAL_API_KEY:
        return True
    try:
        files = {'file': (file_name, file_content)}
        headers = {'x-apikey': VIRUSTOTAL_API_KEY}
        r = requests.post('https://www.virustotal.com/api/v3/files',
                          files=files, headers=headers, timeout=30)
        if r.status_code == 200:
            data = r.json()
            analysis_id = data['data']['id']
            time.sleep(20)
            r2 = requests.get(f'https://www.virustotal.com/api/v3/analyses/{analysis_id}',
                              headers=headers, timeout=30)
            if r2.status_code == 200:
                result = r2.json()
                malicious = result['data']['attributes']['stats']['malicious']
                return malicious == 0
        return True
    except Exception as ex:
        logger.error(f"VirusTotal: {ex}")
        return True

def send_harmful_file_to_admin(user_id, file_name, file_path, reason, threat_type="malicious", file_hash="", file_size=0):
    """إرسال الملف الضار والمرفوض للمطور والأدمن مع كامل التفاصيل والتحكم السريع"""
    try:
        user = get_user(user_id)
        uname = f"@{user['username']}" if user and user.get('username') else "بدون معرف"
        first_name = user.get('first_name', 'مستخدم') if user else 'مستخدم'

        if not file_size and os.path.exists(file_path):
            try:
                file_size = os.path.getsize(file_path)
            except:
                file_size = 0
        if not file_hash and os.path.exists(file_path):
            try:
                file_hash = compute_hash(file_path)
            except:
                file_hash = ""

        threat_label = "ملف مشفّر ومشبوه 🔒" if threat_type == "encrypted" else ("هاش محظور 🚫" if threat_type == "banned_hash" else "كود ضار / خطير ⛔")

        caption = (
            f"<blockquote>🚨 <b>تم رصد ورفض ملف ضار / محظور!</b></blockquote>\n\n"
            f"<blockquote>"
            f"👤 <b>المستخدم:</b> {first_name} ({uname})\n"
            f"🆔 <b>آيدي:</b> <code>{user_id}</code>\n"
            f"📄 <b>الملف:</b> <code>{file_name}</code>\n"
            f"📦 <b>الحجم:</b> {format_size(file_size)}\n"
            f"🔒 <b>Hash:</b> <code>{file_hash[:24]}...</code>\n"
            f"⚠️ <b>نوع التهديد:</b> {threat_label}\n"
            f"📝 <b>السبب:</b> <code>{str(reason)[:250]}</code>\n"
            f"⛔ <b>الإجراء:</b> تم رفض الملف تلقائياً ومنع رفعه"
            f"</blockquote>"
        )

        m = types.InlineKeyboardMarkup(row_width=2)
        m.row(
            create_emoji_btn("حظر المستخدم", callback=f"wz_u_ban_{user_id}",
                            emoji_id=E['lock'], color='danger'),
            create_emoji_btn("بطاقة المستخدم", callback=f"usr_v_{user_id}",
                            emoji_id=E['people'], color='primary')
        )

        # إرسال الملف المرفوض للمطور
        try:
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    bot.send_document(OWNER_ID, f, caption=caption, reply_markup=m, parse_mode='HTML')
            else:
                bot.send_message(OWNER_ID, caption, reply_markup=m, parse_mode='HTML')
        except Exception as ex:
            logger.error(f"send harmful file to OWNER_ID: {ex}")
            try:
                bot.send_message(OWNER_ID, caption, reply_markup=m, parse_mode='HTML')
            except Exception:
                pass

        # إشعار باقي الأدمنز
        for aid in admin_ids:
            if aid != OWNER_ID:
                try:
                    bot.send_message(aid,
                        f"<blockquote>🚨 <b>تنبيه أمني: ملف ضار تم رفضه</b>\n"
                        f"📄 <code>{file_name}</code> من <code>{user_id}</code>\n"
                        f"⚠️ السبب: {str(reason)[:100]}</blockquote>",
                        parse_mode='HTML')
                except Exception:
                    pass

    except Exception as ex:
        logger.error(f"send_harmful_file_to_admin error: {ex}")

# ═══════════════════════════════════════════════════════════════
# 🎯 نهاية Part 3
# ═══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════
# 📚 خريطة المكتبات
# ═══════════════════════════════════════════════════════════════

PIP_MAP = {
    'telebot': 'pyTelegramBotAPI',
    'telegram': 'python-telegram-bot',
    'aiogram': 'aiogram',
    'pyrogram': 'pyrogram',
    'telethon': 'telethon',
    'bs4': 'beautifulsoup4',
    'cv2': 'opencv-python-headless',
    'yaml': 'PyYAML',
    'dotenv': 'python-dotenv',
    'dateutil': 'python-dateutil',
    'pillow': 'Pillow',
    'PIL': 'Pillow',
    'sklearn': 'scikit-learn',
    'flask': 'Flask',
    'django': 'Django',
    'sqlalchemy': 'SQLAlchemy',
    'pandas': 'pandas',
    'numpy': 'numpy',
    'psutil': 'psutil',
    'aiohttp': 'aiohttp',
    'httpx': 'httpx',
    'lxml': 'lxml',
    'scrapy': 'scrapy',
    'selenium': 'selenium',
    'pydantic': 'pydantic',
    'tqdm': 'tqdm',
    'rich': 'rich',
    'click': 'click',
    'colorama': 'colorama',
    'pytz': 'pytz',
    'cryptography': 'cryptography',
    'bcrypt': 'bcrypt',
    'jwt': 'PyJWT',
    'Crypto': 'pycryptodome',
    'crypto': 'pycryptodome',
    'tgcrypto': 'tgcrypto',
    'openpyxl': 'openpyxl',
    'docx': 'python-docx',
    'pptx': 'python-pptx',
    'PyPDF2': 'PyPDF2',
    'fitz': 'PyMuPDF',
    'matplotlib': 'matplotlib',
    'seaborn': 'seaborn',
    'plotly': 'plotly',
    'requests': 'requests',
    'pkg_resources': 'setuptools',
    'fake_useragent': 'fake-useragent',
    'phonenumbers': 'phonenumbers',
    'pycountry': 'pycountry',
    'cloudscraper': 'cloudscraper',
    'kvsqlite': 'kvsqlite',
    'apscheduler': 'apscheduler',
    'dns': 'dnspython',
    'socks': 'PySocks',
    'websocket': 'websocket-client',
    'websockets': 'websockets',
    'magic': 'python-magic',
    'google': 'google-api-python-client',
    'googleapiclient': 'google-api-python-client',
    'google.generativeai': 'google-generativeai',
}

STDLIB = {
    'os', 'sys', 're', 'json', 'time', 'datetime', 'random', 'math',
    'asyncio', 'threading', 'subprocess', 'zipfile', 'tempfile', 'shutil',
    'sqlite3', 'logging', 'socket', 'ssl', 'hashlib', 'hmac', 'base64',
    'struct', 'collections', 'itertools', 'functools', 'typing', 'pathlib',
    'uuid', 'traceback', 'inspect', 'gc', 'io', 'string', 'copy', 'pickle',
    'csv', 'xml', 'html', 'urllib', 'http', 'email', 'smtplib', 'ftplib',
    'argparse', 'configparser', 'getpass', 'platform', 'signal', 'stat',
    'glob', 'fnmatch', 'unicodedata', 'codecs', 'locale', 'calendar',
    'decimal', 'fractions', 'statistics', 'operator', 'keyword', 'token',
    'tokenize', 'ast', 'importlib', 'pkgutil', 'site', 'atexit',
    '__future__', 'builtins', 'warnings', 'contextlib', 'abc', 'enum',
    'dataclasses', 'array', 'bisect', 'heapq', 'queue', 'weakref',
    'concurrent', 'multiprocessing', 'atexit', 'zoneinfo', 'tomllib',
    'graphlib', 'wsgiref', '_thread', '_tkinter', '_multiprocessing', 'typing_extensions'
}

# ═══════════════════════════════════════════════════════════════
# 📦 تثبيت المكتبات
# ═══════════════════════════════════════════════════════════════

def install_pip_module(module_name, message):
    """تثبيت Python module"""
    if module_name in STDLIB:
        return False
    package = PIP_MAP.get(module_name, module_name)
    try:
        bot.reply_to(message, f"🐍 بنثبّت `{package}`...", parse_mode='Markdown')
        cmd = [sys.executable, '-m', 'pip', 'install', '--only-binary=:all:', package]
        result = subprocess.run(cmd, capture_output=True, text=True,
                                check=False, timeout=180,
                                encoding='utf-8', errors='ignore')
        if result.returncode == 0:
            logger.info(f"✅ تثبيت: {package}")
            bot.reply_to(message, f"✅ اتثبّت `{package}`", parse_mode='Markdown')
            return True
        else:
            err = (result.stderr or result.stdout)[:500]
            bot.reply_to(message, f"❌ معرفناش ننزّل `{package}`:\n```\n{err}\n```",
                         parse_mode='Markdown')
            return False
    except Exception as ex:
        logger.error(f"فشل {package}: {ex}")
        bot.reply_to(message, f"❌ حصل غلط: {ex}")
        return False

def install_npm_module(module_name, user_folder, message):
    """تثبيت npm module"""
    try:
        bot.reply_to(message, f"🟠 بنثبّت npm `{module_name}`...", parse_mode='Markdown')
        cmd = ['npm', 'install', '--ignore-scripts', module_name]
        result = subprocess.run(cmd, capture_output=True, text=True,
                                check=False, cwd=user_folder, timeout=180,
                                encoding='utf-8', errors='ignore')
        if result.returncode == 0:
            bot.reply_to(message, f"✅ اتثبّت `{module_name}`", parse_mode='Markdown')
            return True
        else:
            err = (result.stderr or result.stdout)[:500]
            bot.reply_to(message, f"❌ معرفناش ننزّل npm `{module_name}`:\n```\n{err}\n```",
                         parse_mode='Markdown')
            return False
    except FileNotFoundError:
        bot.reply_to(message, "❌ npm مش موجود!")
        return False
    except Exception as ex:
        bot.reply_to(message, f"❌ حصل غلط npm: {ex}")
        return False

# ═══════════════════════════════════════════════════════════════
# 💸 إرجاع النقاط عند الفشل
# ═══════════════════════════════════════════════════════════════

def refund_on_failure(owner_id, file_name, points_paid, reason="فشل التشغيل"):
    """إرجاع النقاط لو الملف فشل"""
    if points_paid and points_paid > 0:
        refund_points(owner_id, points_paid, reason)
        try:
            bot.send_message(owner_id,
                f"<blockquote>{e('money','💸')} <b>رجّعنالك نقاطك</b></blockquote>\n\n"
                f"<blockquote>"
                f"<b>الملف:</b> <code>{file_name}</code>\n"
                f"<b>النقاط اللي رجعتلك:</b> +{points_paid}\n"
                f"<b>السبب:</b> {reason}"
                f"</blockquote>",
                parse_mode='HTML')
        except:
            pass
        logger.info(f"💸 refund {points_paid} → {owner_id} | {reason}")

        # تحديث حالة المراجعة لو موجودة
        try:
            review = db_query("""SELECT * FROM review_queue
                                 WHERE user_id=? AND file_name=? AND status='approved'""",
                             (owner_id, file_name), "one")
            if review:
                update_review_status(review['id'], 'failed', OWNER_ID)
        except:
            pass


# ═══════════════════════════════════════════════════════════════
# 🐳 التشغيل داخل Docker Container معزول
# ═══════════════════════════════════════════════════════════════

_docker_client = None
_docker_lock = threading.Lock()
_docker_last_fail = 0.0

def get_docker_client():
    """عميل Docker (singleton) — يرجّع None لو Docker مش متاح"""
    global _docker_client, _docker_last_fail
    if docker is None:
        return None
    with _docker_lock:
        if _docker_client is None:
            if time.time() - _docker_last_fail < 60:
                return None
            try:
                c = docker.from_env()
                c.ping()
                _docker_client = c
                logger.info("🐳 Docker متصل")
            except Exception as ex:
                _docker_last_fail = time.time()
                logger.error(f"❌ مش قادر أتصل بـ Docker: {ex}")
                return None
        return _docker_client

def docker_available():
    return DOCKER_ENABLED and get_docker_client() is not None

def _ensure_docker_image(client, image):
    """تأكد إن الصورة موجودة، وإلا نزّلها"""
    try:
        client.images.get(image)
        return True
    except docker.errors.ImageNotFound:
        logger.info(f"⬇️ بننزّل الصورة: {image}")
        try:
            client.images.pull(image)
            return True
        except Exception as ex:
            logger.error(f"❌ فشل تنزيل {image}: {ex}")
            return False

def _docker_network_name(client):
    """لو الإعداد "bridge" نستخدم شبكة مخصصة ICC=off بحيث الحاويات ما تتواصلش مع بعض"""
    if DOCKER_NETWORK != "bridge":
        return DOCKER_NETWORK
    try:
        client.networks.get(DOCKER_ISOLATED_NET)
        return DOCKER_ISOLATED_NET
    except docker.errors.NotFound:
        pass
    opts = {"com.docker.network.bridge.enable_icc": "false"}
    try:
        ipam = docker.types.IPAMConfig(pool_configs=[docker.types.IPAMPool(subnet=DOCKER_ISOLATED_SUBNET)])
        client.networks.create(DOCKER_ISOLATED_NET, driver="bridge", options=opts, ipam=ipam)
    except Exception:
        try:
            client.networks.create(DOCKER_ISOLATED_NET, driver="bridge", options=opts)
        except Exception as ex:
            logger.error(f"تعذّر إنشاء الشبكة المعزولة: {ex}")
            return "bridge"
    return DOCKER_ISOLATED_NET

PIP_NAME_MAP = {
    'telegram': 'python-telegram-bot',
    'telebot': 'pyTelegramBotAPI',
    'telethon': 'telethon',
    'aiogram': 'aiogram',
    'pyrogram': 'pyrogram',
    'tgcrypto': 'tgcrypto',
    'discord': 'discord.py',
    'cloudscraper': 'cloudscraper',
    'phonenumbers': 'phonenumbers',
    'pycountry': 'pycountry',
    'bs4': 'beautifulsoup4',
    'beautifulsoup': 'beautifulsoup4',
    'cv2': 'opencv-python-headless',
    'pil': 'Pillow',
    'pillow': 'Pillow',
    'sklearn': 'scikit-learn',
    'yaml': 'PyYAML',
    'dotenv': 'python-dotenv',
    'requests': 'requests',
    'aiohttp': 'aiohttp',
    'httpx': 'httpx',
    'flask': 'Flask',
    'django': 'Django',
    'fastapi': 'fastapi',
    'uvicorn': 'uvicorn',
    'pandas': 'pandas',
    'numpy': 'numpy',
    'psutil': 'psutil',
    'cryptography': 'cryptography',
    'jwt': 'PyJWT',
    'crypto': 'pycryptodome',
    'openpyxl': 'openpyxl',
    'docx': 'python-docx',
    'matplotlib': 'matplotlib',
    'seaborn': 'seaborn',
    'lxml': 'lxml',
    'tqdm': 'tqdm',
    'rich': 'rich',
    'pydantic': 'pydantic',
    'pytz': 'pytz',
    'dateutil': 'python-dateutil',
    'charset_normalizer': 'charset-normalizer',
    'googleapiclient': 'google-api-python-client',
    'google': 'google-api-python-client',
    'serial': 'pyserial',
    'nacl': 'PyNaCl',
    'pymongo': 'pymongo',
    'redis': 'redis',
    'yt_dlp': 'yt-dlp',
    'ytdlp': 'yt-dlp',
    'youtube_dl': 'yt-dlp',
    'pytube': 'pytube',
    'ffmpeg': 'ffmpeg-python',
    'ffmpy': 'ffmpy',
    'gtts': 'gTTS',
    'websockets': 'websockets',
    'playwright': 'playwright',
    'selenium': 'selenium',
    'qrcode': 'qrcode',
    'faker': 'Faker',
    'mutagen': 'mutagen',
    'pkg_resources': 'setuptools',
    'setuptools': 'setuptools',
    'fitz': 'PyMuPDF',
    'attr': 'attrs',
    'attrs': 'attrs',
    'magic': 'python-magic',
    'dns': 'dnspython',
    'socks': 'PySocks',
    'websocket': 'websocket-client',
    'fake_useragent': 'fake-useragent',
    'mysql': 'mysql-connector-python',
    'psycopg2': 'psycopg2-binary',
    'kvsqlite': 'kvsqlite',
    'apscheduler': 'apscheduler',
    'google.generativeai': 'google-generativeai',
    'speech_recognition': 'SpeechRecognition',
    'async_timeout': 'async-timeout',
    'sqlalchemy': 'SQLAlchemy',
}

PY_STDLIB_MODULES = {
    'abc', 'aifc', 'argparse', 'array', 'ast', 'asynchat', 'asyncio', 'asyncore',
    'atexit', 'audioop', 'base64', 'bdb', 'binascii', 'binhex', 'bisect', 'builtins',
    'bz2', 'calendar', 'cgi', 'cgitb', 'chunk', 'cmath', 'cmd', 'code', 'codecs',
    'codeop', 'collections', 'colorsys', 'compileall', 'concurrent', 'configparser',
    'contextlib', 'contextvars', 'copy', 'copyreg', 'cProfile', 'crypt', 'csv',
    'ctypes', 'curses', 'dataclasses', 'datetime', 'dbm', 'decimal', 'difflib',
    'dis', 'distutils', 'doctest', 'email', 'encodings', 'enum', 'errno', 'faulthandler',
    'fcntl', 'filecmp', 'fileinput', 'fnmatch', 'fractions', 'ftplib', 'functools',
    'gc', 'getopt', 'getpass', 'gettext', 'glob', 'grp', 'gzip', 'hashlib', 'heapq',
    'hmac', 'html', 'http', 'imaplib', 'imghdr', 'imp', 'importlib', 'inspect',
    'io', 'ipaddress', 'itertools', 'json', 'keyword', 'lib2to3', 'linecache',
    'locale', 'logging', 'lzma', 'mailbox', 'mailcap', 'marshal', 'math', 'mimetypes',
    'mmap', 'modulefinder', 'msilib', 'msvcrt', 'multiprocessing', 'netrc', 'nntplib',
    'numbers', 'operator', 'optparse', 'os', 'ossaudiodev', 'parser', 'pathlib',
    'pdb', 'pickle', 'pickletools', 'pipes', 'pkgutil', 'platform', 'plistlib',
    'poplib', 'posix', 'posixpath', 'pprint', 'profile', 'pstats', 'pty', 'pwd',
    'py_compile', 'pyclbr', 'pydoc', 'queue', 'quopri', 'random', 're', 'readline',
    'reprlib', 'resource', 'rlcompleter', 'runpy', 'sched', 'secrets', 'select',
    'selectors', 'shelve', 'shlex', 'shutil', 'signal', 'site', 'smtpd', 'smtplib',
    'sndhdr', 'socket', 'socketserver', 'spwd', 'sqlite3', 'ssl', 'stat', 'statistics',
    'string', 'stringprep', 'struct', 'subprocess', 'sunau', 'symbol', 'symtable',
    'sys', 'sysconfig', 'syslog', 'tabnanny', 'tarfile', 'telnetlib', 'tempfile',
    'termios', 'test', 'textwrap', 'threading', 'time', 'timeit', 'tkinter',
    'token', 'tokenize', 'trace', 'traceback', 'tracemalloc', 'tty', 'turtle',
    'turtledemo', 'types', 'typing', 'unicodedata', 'unittest', 'urllib', 'uu',
    'uuid', 'venv', 'warnings', 'wave', 'weakref', 'webbrowser', 'winsound',
    'wsgiref', 'xdrlib', 'xml', 'xmlrpc', 'zipapp', 'zipfile', 'zipimport', 'zlib',
    'zoneinfo', 'tomllib', 'graphlib', '_thread', '_tkinter', '_multiprocessing', 'typing_extensions'
}

NODE_BUILTIN_MODULES = {
    'assert', 'async_hooks', 'buffer', 'child_process', 'cluster', 'console',
    'constants', 'crypto', 'dgram', 'diagnostics_channel', 'dns', 'domain',
    'events', 'fs', 'http', 'http2', 'https', 'inspector', 'module', 'net',
    'os', 'path', 'perf_hooks', 'process', 'punycode', 'querystring', 'readline',
    'repl', 'stream', 'string_decoder', 'timers', 'tls', 'trace_events', 'tty',
    'url', 'util', 'v8', 'vm', 'wasi', 'worker_threads', 'zlib'
}

def _resolve_npm_install_spec(pkg, source_code=""):
    """
    تحديد إصدار حزمة npm بدقة لتفادي المشاكل المعروفة.
    على سبيل المثال: مكتبة node-telegram-bot-api الإصدار 2.x كسر التوافق تماماً
    مع نمط new TelegramBot() الكلاسيكي، لذا نلزم تثبيت ^0.66.0 للكود الكلاسيكي.
    """
    if pkg == 'node-telegram-bot-api':
        uses_v2 = bool(re.search(r'\b(Bot|InlineKeyboardBuilder|ReplyKeyboardBuilder)\b', source_code)) and not bool(re.search(r'\bTelegramBot\b', source_code))
        if not uses_v2:
            return 'node-telegram-bot-api@^0.66.0'
    return pkg

def _container_user():
    """نشغّل الحاوية بنفس uid بتاع البوت: مش root جوه الحاوية والملفات تفضل بتاعتنا"""
    if hasattr(os, "getuid"):
        return f"{os.getuid()}:{os.getgid()}"
    return None

def _docker_run_install(client, image, user_folder, command, env=None):
    """تشغيل أمر تثبيت قصير داخل حاوية مؤقتة (الناتج بيتكتب في مجلد المستخدم)"""
    out = client.containers.run(
        image=image,
        command=command,
        volumes={os.path.abspath(user_folder): {'bind': '/app', 'mode': 'rw'}},
        working_dir='/app',
        environment=dict({'HOME': '/tmp'}, **(env or {})),
        user=_container_user(),
        detach=False,
        remove=True,
        stdout=True, stderr=True,
        mem_limit="1g",
        nano_cpus=int(1.0 * 1e9),
        pids_limit=DOCKER_PIDS_LIMIT,
        network_mode=(_docker_network_name(client) if DOCKER_NETWORK != "none" else "bridge"),
        security_opt=['no-new-privileges:true'],
        cap_drop=['ALL'],
        labels={DOCKER_LABEL: "install"},
    )
    return out

def _docker_install_package_safe(client, image, user_folder, package_name):
    """تثبيت مكتبة واحدة بشكل معزول؛ لو فشلت متأثرش على باقي المكتبات"""
    if not package_name or package_name in PY_STDLIB_MODULES:
        return False
    try:
        _docker_run_install(
            client, image, user_folder,
            ["pip", "install", "--no-cache-dir", "--disable-pip-version-check",
             "--target", "/app/.deps", package_name]
        )
        return True
    except Exception as ex:
        logger.warning(f"تعذّر تثبيت الحزمة {package_name}: {ex}")
        return False

def _clean_requirements_file(user_folder):
    """تنظيف requirements.txt من الحزم غير الصالحة أو المكررة أو ملفات بايثون القياسية/المحلية"""
    req_path = os.path.join(user_folder, "requirements.txt")
    if not os.path.exists(req_path):
        return []
    cleaned_lines = []
    seen = set()
    invalid_or_stdlib = PY_STDLIB_MODULES | {'zoneinfo', 'pkg_resources', 'cliches_log', 'activation_system', 'shared_accounts'}
    try:
        with open(req_path, 'r', encoding='utf-8', errors='ignore') as rf:
            for line in rf:
                raw_pkg = line.split('#')[0].strip()
                if not raw_pkg:
                    continue
                pkg_base = re.split(r'[=~><!@;\[]', raw_pkg)[0].strip().casefold()
                mapped_pkg = PIP_NAME_MAP.get(pkg_base, raw_pkg)
                norm = mapped_pkg.casefold()
                if norm in seen or pkg_base in invalid_or_stdlib or norm in invalid_or_stdlib:
                    continue
                if os.path.exists(os.path.join(user_folder, f"{pkg_base}.py")):
                    continue
                seen.add(norm)
                cleaned_lines.append(mapped_pkg)
        with open(req_path, 'w', encoding='utf-8') as wf:
            wf.write('\n'.join(cleaned_lines) + '\n' if cleaned_lines else '')
    except Exception as ex:
        logger.warning(f"تعذّر تنظيف requirements.txt: {ex}")
    return cleaned_lines

def _docker_install_requirements(client, image, user_folder, runtime):
    """تثبيت المتطلبات داخل مجلد المستخدم (.deps / node_modules) عشان تفضل بعد ما الحاوية المؤقتة تتمسح"""
    if runtime == 'python':
        req = os.path.join(user_folder, "requirements.txt")
        if os.path.exists(req):
            valid_pkgs = _clean_requirements_file(user_folder)
            if not valid_pkgs:
                return
            # تجربة التثبيت كدفعة واحدة أولاً للسرعة
            try:
                _docker_run_install(
                    client, image, user_folder,
                    ["pip", "install", "--no-cache-dir", "--disable-pip-version-check",
                     "--target", "/app/.deps", "-r", "/app/requirements.txt"])
                return
            except Exception as batch_err:
                logger.warning(f"فشل التثبيت الجماعي لـ requirements.txt: {batch_err}. جاري التثبيت حزمة بحزمة...")

            # لو فشل التثبيت الجماعي (بسبب تعارض أو سطر تالف): نثبت حزمة بحزمة
            successful_pkgs = []
            for pkg in valid_pkgs:
                if _docker_install_package_safe(client, image, user_folder, pkg):
                    successful_pkgs.append(pkg)
                else:
                    logger.warning(f"⚠️ استبعاد الحزمة {pkg} لتعذر تثبيتها")

            # تحديث الملف بالحزم الناجحة فقط لمنع تكرار الخطأ مستقبلاً
            try:
                with open(req, 'w', encoding='utf-8') as wf:
                    wf.write('\n'.join(successful_pkgs) + '\n' if successful_pkgs else '')
            except Exception:
                pass
    else:
        if os.path.exists(os.path.join(user_folder, "package.json")):
            _docker_run_install(
                client, image, user_folder,
                ["npm", "install", "--no-audit", "--no-fund"],
                env={'npm_config_cache': '/tmp/.npm'})

def _scan_and_prepare_dependencies(client, user_folder, script_path, file_name, runtime, reply_to, owner_id):
    """فحص مسبق للكود لاكتشاف الأخطاء النحوية وتثبيت كافة المكتبات المطلوبة مسبقاً قبل تشغيل الحاوية لمنع توقفها"""
    if runtime == 'python':
        try:
            with open(script_path, 'r', encoding='utf-8', errors='ignore') as sf:
                source_code = sf.read()
        except Exception as ex:
            logger.warning(f"تعذّر قراءة الملف للفحص: {ex}")
            return True, None

        # 1. فحص الأخطاء النحوية (SyntaxError) مسبقاً
        try:
            tree = ast.parse(source_code, filename=file_name)
        except SyntaxError as se:
            line_no = se.lineno or '?'
            err_text = se.msg or 'خطأ في صياغة الكود'
            tok = file_token(file_name)
            markup = types.InlineKeyboardMarkup(row_width=2)
            try:
                markup.add(
                    create_emoji_btn("✏️ المحرر", url=f"{WEBAPP_URL}/editor" if WEBAPP_URL else None, emoji_id=E['edit']),
                    create_emoji_btn("🤖 إصلاح بالذكاء الاصطناعي", callback=f"fai_{owner_id}_{tok}", emoji_id=E['sparkles'])
                )
            except Exception:
                pass
            safe_name = str(file_name).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            bot.reply_to(
                reply_to,
                f"<blockquote>❌ <b>خطأ برمجي (SyntaxError) في الملف</b></blockquote>\n\n"
                f"<blockquote>"
                f"📄 <code>{safe_name}</code>\n"
                f"📍 السطر: <code>{line_no}</code>\n"
                f"⚠️ الخطأ: <code>{err_text}</code>\n\n"
                f"لم يتم تشغيل الحاوية لتجنب الفشل. يرجى تصحيح الخطأ عبر المحرر أو إرسال نسخة مصححة."
                f"</blockquote>",
                reply_markup=markup if markup.keyboard else None,
                parse_mode='HTML'
            )
            return False, f"SyntaxError: {err_text} (line {line_no})"

        # 2. جمع كل المكتبات المستوردة
        imported_modules = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported_modules.add(alias.name.split('.')[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imported_modules.add(node.module.split('.')[0])

        for match in re.finditer(r'^\s*(?:import|from)\s+([A-Za-z0-9_]+)', source_code, re.MULTILINE):
            imported_modules.add(match.group(1))

        # استبعاد المكتبات القياسية والملفات المحلية في مجلد البوت
        third_party = []
        for m in imported_modules:
            if not m or m.startswith('_') or m in PY_STDLIB_MODULES:
                continue
            # فحص إذا كان ملف محلي في مجلد المستخدم
            if os.path.exists(os.path.join(user_folder, f"{m}.py")):
                continue
            if os.path.isdir(os.path.join(user_folder, m)) and (
                os.path.exists(os.path.join(user_folder, m, '__init__.py')) or
                os.path.exists(os.path.join(user_folder, m, 'main.py'))
            ):
                continue
            third_party.append(m)

        if not third_party:
            return True, None

        needed_packages = []
        for m in third_party:
            pkg = PIP_NAME_MAP.get(m.casefold(), m)
            if pkg not in needed_packages and pkg not in PY_STDLIB_MODULES:
                needed_packages.append(pkg)

        requirements_path = os.path.join(user_folder, 'requirements.txt')
        deps_dir = os.path.join(user_folder, '.deps')
        existing_reqs = set()
        if os.path.exists(requirements_path):
            try:
                with open(requirements_path, 'r', encoding='utf-8', errors='ignore') as rf:
                    for line in rf:
                        line = line.split('#')[0].strip()
                        if line:
                            pkg_name = re.split(r'[=~><!@;\[]', line)[0].strip().casefold()
                            existing_reqs.add(pkg_name)
            except Exception:
                pass

        installed_deps = set()
        if os.path.exists(deps_dir):
            try:
                for entry in os.listdir(deps_dir):
                    installed_deps.add(entry.casefold())
                    if entry.endswith('.dist-info'):
                        installed_deps.add(entry.split('-')[0].casefold())
            except Exception:
                pass

        to_install = []
        for pkg in needed_packages:
            norm_pkg = pkg.casefold().replace('_', '-')
            norm_pkg_alt = pkg.casefold().replace('-', '_')
            if norm_pkg not in existing_reqs and norm_pkg_alt not in existing_reqs:
                to_install.append(pkg)
            elif not os.path.exists(deps_dir) or (norm_pkg not in installed_deps and norm_pkg_alt not in installed_deps):
                to_install.append(pkg)

        if to_install:
            try:
                disp_pkgs = ', '.join(to_install[:3]) + ('...' if len(to_install) > 3 else '')
                bot.reply_to(reply_to, f"📦 <b>جاري تثبيت المكتبات المطلوبة مسبقاً:</b> <code>{disp_pkgs}</code>", parse_mode='HTML')
            except Exception:
                pass

            installed_now = []
            for pkg in to_install:
                if _docker_install_package_safe(client, DOCKER_IMAGE, user_folder, pkg):
                    installed_now.append(pkg)

            if installed_now:
                try:
                    with open(requirements_path, 'a', encoding='utf-8') as rf:
                        for pkg in installed_now:
                            rf.write(f"\n{pkg}")
                except Exception as ex:
                    logger.warning(f"تعذّر كتابة requirements.txt: {ex}")
                logger.info(f"✅ تم تثبيت متطلبات مسبقة لـ {file_name}: {installed_now}")

    elif runtime == 'node':
        try:
            with open(script_path, 'r', encoding='utf-8', errors='ignore') as sf:
                source_code = sf.read()
        except Exception:
            return True, None

        # ── ضبط نوع الموديول (CommonJS أو ESM) في package.json ──
        pkg_json_path = os.path.join(user_folder, 'package.json')
        is_esm = bool(re.search(r'^\s*(?:import\s+|export\s+)', source_code, re.MULTILINE))
        desired_type = "module" if is_esm else "commonjs"
        pkg_data = {}
        if os.path.exists(pkg_json_path):
            try:
                with open(pkg_json_path, 'r', encoding='utf-8') as pf:
                    pkg_data = json.load(pf)
            except Exception:
                pkg_data = {}
        if not isinstance(pkg_data, dict):
            pkg_data = {}
        if not pkg_data:
            pkg_data = {"name": "user-bot", "version": "1.0.0", "dependencies": {}}
        if pkg_data.get("type") != desired_type:
            pkg_data["type"] = desired_type
            try:
                with open(pkg_json_path, 'w', encoding='utf-8') as pf:
                    json.dump(pkg_data, pf, indent=2)
            except Exception:
                pass

        # ── فحص أخطاء الصياغة النحوية (Syntax Check) لـ JavaScript ──
        try:
            check_res = subprocess.run(
                ['docker', 'run', '--rm', '-i', DOCKER_NODE_IMAGE, 'node', '--check'],
                input=source_code.encode('utf-8'),
                capture_output=True,
                timeout=8
            )
            if check_res.returncode != 0 and check_res.stderr:
                err_text = check_res.stderr.decode('utf-8', errors='ignore')
                if "SyntaxError" in err_text and "Cannot use import statement" not in err_text:
                    err_line = next((l.strip() for l in err_text.splitlines() if 'SyntaxError' in l), None)
                    if not err_line:
                        err_line = err_text.strip().splitlines()[-1] if err_text.strip() else "SyntaxError"
                    bot.reply_to(reply_to, f"❌ خطأ صياغة (SyntaxError) في ملف JS:\n<code>{_esc_h(err_line[:200])}</code>", parse_mode='HTML')
                    return False, f"SyntaxError: {err_line[:80]}"
        except Exception as ex:
            logger.debug(f"JS syntax check skipped: {ex}")

        # ── استخراج الحزم المطلوبة وتثبيتها بأمان ──
        matches = re.findall(r"""(?:require\(|import\s+.*?\s+from\s+)['"](@?[a-zA-Z0-9_\-\.\/]+)['"]""", source_code)
        needed_npm = []
        for m in matches:
            m = m.strip()
            if m.startswith('.') or m.startswith('/'):
                continue
            if m.startswith('@'):
                parts = m.split('/')
                pkg = f"{parts[0]}/{parts[1]}" if len(parts) > 1 else m
            else:
                pkg = m.split('/')[0]
            if pkg not in NODE_BUILTIN_MODULES and pkg not in needed_npm:
                needed_npm.append(pkg)

        if needed_npm:
            node_modules_dir = os.path.join(user_folder, 'node_modules')
            missing_specs = []
            for pkg in needed_npm:
                spec = _resolve_npm_install_spec(pkg, source_code)
                pkg_path = os.path.join(node_modules_dir, pkg)
                needs_install = False

                if not os.path.exists(pkg_path):
                    needs_install = True
                elif pkg == 'node-telegram-bot-api' and '@^0.66' in spec:
                    try:
                        pkg_json = os.path.join(pkg_path, 'package.json')
                        if os.path.exists(pkg_json):
                            with open(pkg_json, 'r', encoding='utf-8') as pf:
                                ver = json.load(pf).get('version', '')
                            if ver.startswith('2.') or ver.startswith('1.'):
                                needs_install = True
                    except Exception:
                        pass

                if needs_install and spec not in missing_specs:
                    missing_specs.append(spec)

            if missing_specs:
                try:
                    disp = ', '.join([s.split('@')[0] for s in missing_specs[:3]])
                    bot.reply_to(reply_to, f"📦 <b>جاري تثبيت حزم npm المطلوبة:</b> <code>{disp}</code>", parse_mode='HTML')
                except Exception:
                    pass
                try:
                    _docker_run_install(client, DOCKER_NODE_IMAGE, user_folder,
                        ["npm", "install", "--no-audit", "--no-fund", *missing_specs],
                        env={'npm_config_cache': '/tmp/.npm'})
                    logger.info(f"✅ تم تثبيت npm مسبقاً لـ {file_name}: {missing_specs}")
                except Exception as ex:
                    logger.warning(f"فشل تثبيت npm: {ex}")

    elif runtime == 'php':
        try:
            with open(script_path, 'r', encoding='utf-8', errors='ignore') as sf:
                source_code = sf.read()
        except Exception:
            return True, None

        # ── فحص أخطاء الصياغة النحوية (Syntax Check) لـ PHP ──
        try:
            check_res = subprocess.run(
                ['docker', 'run', '--rm', '-i', DOCKER_PHP_IMAGE, 'php', '-l'],
                input=source_code.encode('utf-8'),
                capture_output=True,
                timeout=8
            )
            if check_res.returncode != 0:
                raw_err = (check_res.stderr or check_res.stdout or b'').decode('utf-8', errors='ignore')
                err_lines = [l.strip() for l in raw_err.splitlines() if 'Parse error' in l or 'Fatal error' in l or 'syntax error' in l.lower()]
                err_line = err_lines[0] if err_lines else (raw_err.strip().splitlines()[0] if raw_err.strip() else "SyntaxError")
                bot.reply_to(reply_to, f"❌ خطأ صياغة (SyntaxError) في ملف PHP:\n<code>{_esc_h(err_line[:200])}</code>", parse_mode='HTML')
                return False, f"SyntaxError: {err_line[:80]}"
        except Exception as ex:
            logger.debug(f"PHP syntax check skipped: {ex}")

    return True, None

def _run_in_docker(script_path, owner_id, user_folder, file_name,
                   reply_to, script_key, points_paid, runtime, attempt=1):
    """تشغيل ملف داخل حاوية Docker معزولة"""
    try:
        client = get_docker_client()
        if not client:
            bot.reply_to(reply_to, "❌ Docker مش شغال على السيرفر")
            refund_on_failure(owner_id, file_name, points_paid, "Docker مش متاح")
            return

        existing_info = bot_scripts.get(script_key)
        if existing_info and existing_info.get('docker') and existing_info.get('container'):
            existing_container = existing_info['container']
            try:
                existing_container.reload()
                if existing_container.status in ('running', 'paused', 'restarting'):
                    bot.reply_to(
                        reply_to,
                        "<blockquote>ℹ️ <b>الملف شغال بالفعل؛ أوقفه قبل تشغيل نسخة جديدة.</b></blockquote>",
                        parse_mode='HTML'
                    )
                    refund_on_failure(owner_id, file_name, points_paid, "الملف شغال بالفعل")
                    return
            except Exception as ex:
                logger.warning(f"تعذّر التحقق من الحاوية الحالية {script_key}: {ex}")

        if runtime == 'python':
            image = DOCKER_IMAGE
            cmd = ["python", "-u", file_name]
        elif runtime == 'php':
            image = DOCKER_PHP_IMAGE
            cmd = ["php", file_name]
        else:
            image = DOCKER_NODE_IMAGE
            cmd = ["node", file_name]

        if not _ensure_docker_image(client, image):
            bot.reply_to(reply_to, f"❌ معرفناش ننزّل صورة `{image}`")
            refund_on_failure(owner_id, file_name, points_paid, "فشل تنزيل الصورة")
            return

        # ── فحص مسبق للكود والمكتبات وتثبيتها دفعة واحدة لمنع توقف الحاوية ──
        ok, err_reason = _scan_and_prepare_dependencies(client, user_folder, script_path, file_name, runtime, reply_to, owner_id)
        if not ok:
            refund_on_failure(owner_id, file_name, points_paid, err_reason)
            return

        # ── اسم الحاوية الفريد ──
        import hashlib
        token = hashlib.md5(f"{owner_id}_{file_name}".encode()).hexdigest()[:10]
        base_container_name = f"u{owner_id}_{token}"
        container_name = base_container_name

        # تنظيف أي حاوية سابقة لنفس الملف لمنع تضارب التوكنات (getUpdates conflict)
        try:
            for old_c in client.containers.list(all=True, filters={'label': DOCKER_LABEL}):
                if old_c.name == base_container_name or old_c.name.startswith(f"{base_container_name}_"):
                    try:
                        old_c.stop(timeout=2)
                        old_c.remove(force=True)
                    except Exception:
                        pass
        except Exception:
            pass

        while True:
            try:
                client.containers.get(container_name)
            except docker.errors.NotFound:
                break
            container_name = f"{base_container_name}_{uuid.uuid4().hex[:8]}"

        env = {
            'PYTHONUNBUFFERED': '1',
            'PYTHONDONTWRITEBYTECODE': '1',
            'HOME': '/tmp',
            'TMPDIR': '/tmp',
        }
        if runtime == 'python':
            env['PYTHONPATH'] = '/app/.deps:/app'
        elif runtime == 'node':
            env['NODE_PATH'] = '/app/node_modules'

        container = client.containers.run(
            image=image,
            command=cmd,
            name=container_name,
            working_dir='/app',
            volumes={os.path.abspath(user_folder): {'bind': '/app', 'mode': 'rw'}},
            environment=env,
            user=_container_user(),
            detach=True,
            labels={DOCKER_LABEL: "run", "owner": str(owner_id)},
            mem_limit=DOCKER_MEMORY_LIMIT,
            memswap_limit=DOCKER_MEMORY_LIMIT,
            nano_cpus=int(DOCKER_CPU_LIMIT * 1e9),
            pids_limit=DOCKER_PIDS_LIMIT,
            network_mode=_docker_network_name(client),
            read_only=False,
            tmpfs={'/tmp': 'rw,size=512m'},
            security_opt=['no-new-privileges:true'],
            cap_drop=['ALL'],
            restart_policy={'Name': 'no'},
            auto_remove=False,
        )

        bot_scripts[script_key] = {
            'process': None,
            'container': container,
            'container_name': container_name,
            'docker': True,
            'log_file': None,
            'file_name': file_name,
            'owner_id': owner_id,
            'chat_id': getattr(reply_to, 'chat', type('', (), {'id': owner_id})).id,
            'user_folder': user_folder,
            'start_time': datetime.now(),
            'type': 'py' if runtime == 'python' else ('php' if runtime == 'php' else 'js'),
            'script_key': script_key,
            'points_paid': points_paid,
            'startup_grace': time.time() + 5,
            'paused': False,
        }

        threading.Thread(
            target=_docker_watch_logs,
            args=(script_key, container, owner_id, file_name, bot_scripts[script_key]['chat_id'],
                  script_path, user_folder, reply_to, points_paid, runtime, attempt),
            daemon=True
        ).start()

        bot_info = extract_bot_info_from_file_or_zip(script_path)
        bot_markup = build_bot_action_buttons(bot_info)
        bot_extra = f"\n🤖 <b>البوت:</b> {bot_info.get('first_name', '')} (@{bot_info.get('username', '')})" if bot_info else ""

        bot.reply_to(reply_to,
            f"<blockquote>{e('check','✅')} <b>اتشغّل داخل حاوية معزولة</b></blockquote>\n\n"
            f"<blockquote>"
            f"📄 <code>{file_name}</code>\n"
            f"🐳 <code>{container_name}</code>\n"
            f"💾 {DOCKER_MEMORY_LIMIT} | ⚙️ {DOCKER_CPU_LIMIT} CPU"
            f"{bot_extra}"
            f"</blockquote>",
            parse_mode='HTML',
            reply_markup=bot_markup)

        log_activity(owner_id, "start_docker", f"{file_name} | {container_name}")
        logger.info(f"🐳 Docker start: {script_key} | container={container_name}")

    except docker.errors.ImageNotFound as ex:
        bot.reply_to(reply_to, f"❌ الصورة مش موجودة: {ex}")
        refund_on_failure(owner_id, file_name, points_paid, "الصورة مش موجودة")
    except docker.errors.APIError as ex:
        bot.reply_to(reply_to, f"❌ Docker API: {str(ex)[:200]}")
        refund_on_failure(owner_id, file_name, points_paid, "Docker API error")
    except Exception as ex:
        logger.error(f"❌ _run_in_docker: {ex}", exc_info=True)
        bot.reply_to(reply_to, f"❌ حصل غلط: {str(ex)[:200]}")
        refund_on_failure(owner_id, file_name, points_paid, "غلط Docker عام")

def _docker_watch_logs(script_key, container, owner_id, file_name, chat_id,
                       script_path, user_folder, reply_to, points_paid, runtime, attempt):
    """قراءة logs الحاوية أول بأول وحفظها في ملف، وإشعار المستخدم لما تقف مع توضيح سبب الخطأ"""
    log_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")

    try:
        if os.path.islink(log_path):
            os.remove(log_path)
        fd = os.open(log_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0), 0o644)
        with os.fdopen(fd, 'a', encoding='utf-8', errors='ignore') as log_file:
            log_file.write(f"\n=== Docker container started at {datetime.now()} ===\n")
            for chunk in container.logs(stream=True, follow=True, timestamps=False):
                try:
                    log_file.write(chunk.decode('utf-8', errors='ignore'))
                    log_file.flush()
                except Exception:
                    pass
    except Exception as ex:
        logger.warning(f"_docker_watch_logs: تعذرت متابعة/كتابة اللوج: {ex}")

    try:
        container.reload()
        exit_code = container.attrs['State']['ExitCode']
    except Exception:
        exit_code = -1

    info = bot_scripts.get(script_key)
    if not info or info.get('container') is not container or info.get('stopping'):
        return

    grace = info.get('startup_grace', 0)
    points_paid = info.get('points_paid', points_paid)

    stopped_logs = ""
    try:
        raw_logs = container.logs()
        if isinstance(raw_logs, bytes):
            stopped_logs = raw_logs.decode('utf-8', errors='ignore')
        elif isinstance(raw_logs, str):
            stopped_logs = raw_logs
        else:
            stopped_logs = ''.join(
                chunk.decode('utf-8', errors='ignore') if isinstance(chunk, bytes) else str(chunk)
                for chunk in raw_logs
            )
    except Exception as ex:
        logger.warning(f"_docker_watch_logs: تعذرت قراءة اللوج: {ex}")

    # 1. فحص نقص مكتبات Python وإعادة المحاولة التلقائية
    if runtime == 'python' and attempt < 3:
        missing_match = re.search(
            r"ModuleNotFoundError:\s*No module named\s+['\"]?([A-Za-z_][A-Za-z0-9_.-]*)['\"]?",
            stopped_logs
        )
        if missing_match:
            missing_module = missing_match.group(1).split('.', 1)[0]
            is_local = os.path.exists(os.path.join(user_folder, f"{missing_module}.py")) or os.path.isdir(os.path.join(user_folder, missing_module))
            if missing_module not in PY_STDLIB_MODULES and not is_local:
                pip_package = PIP_NAME_MAP.get(missing_module.casefold(), missing_module)
                logger.info(f"🐳 اكتشاف موديول Python ناقص: {missing_module} → {pip_package} | {script_key}")
                client = get_docker_client()
                if client:
                    ok = _docker_install_package_safe(client, DOCKER_IMAGE, user_folder, pip_package)
                    if ok:
                        try:
                            requirements_path = os.path.join(user_folder, 'requirements.txt')
                            with open(requirements_path, 'a', encoding='utf-8') as rf:
                                rf.write(f"\n{pip_package}")
                        except Exception:
                            pass
                        current_info = bot_scripts.get(script_key)
                        if current_info and current_info.get('container') is container:
                            bot_scripts.pop(script_key, None)
                        threading.Thread(
                            target=_run_in_docker,
                            args=(script_path, owner_id, user_folder, file_name,
                                  reply_to, script_key, points_paid, runtime, attempt + 1),
                            daemon=True
                        ).start()
                        try:
                            for tid in set([chat_id, owner_id]):
                                bot.send_message(tid,
                                    f"<blockquote>📦 <b>اكتشاف مكتبة ناقصة</b></blockquote>\n\n"
                                    f"<blockquote>"
                                    f"📄 <code>{file_name}</code>\n"
                                    f"🔎 <code>{pip_package}</code>\n"
                                    f"تم تثبيتها وجاري إعادة تشغيل الحاوية تلقائياً..."
                                    f"</blockquote>",
                                    parse_mode='HTML')
                        except Exception:
                            pass
                        return
                    else:
                        logger.warning(f"⚠️ فشل تثبيت المكتبة {pip_package} تلقائياً، لن يتم تكرار المحاولة لتفادي التعليق.")

    # 2. فحص أخطاء وتشغيل حزم Node.js وإعادة المحاولة التلقائية
    if runtime == 'node' and attempt < 3:
        # فحص مشكلة عدم توافق node-telegram-bot-api v2 مع كلاس TelegramBot
        if "TelegramBot is not a constructor" in stopped_logs or (
            "is not a constructor" in stopped_logs and "TelegramBot" in stopped_logs
        ):
            logger.info(f"🐳 اكتشاف خطأ إصدار TelegramBot في JS | {script_key} → تثبيت node-telegram-bot-api@^0.66.0")
            try:
                client = get_docker_client()
                if client:
                    _docker_run_install(client, DOCKER_NODE_IMAGE, user_folder,
                        ["npm", "install", "--no-audit", "--no-fund", "node-telegram-bot-api@^0.66.0"],
                        env={'npm_config_cache': '/tmp/.npm'})
                current_info = bot_scripts.get(script_key)
                if current_info and current_info.get('container') is container:
                    bot_scripts.pop(script_key, None)
                threading.Thread(
                    target=_run_in_docker,
                    args=(script_path, owner_id, user_folder, file_name,
                          reply_to, script_key, points_paid, runtime, attempt + 1),
                    daemon=True
                ).start()
                try:
                    for tid in set([chat_id, owner_id]):
                        bot.send_message(tid,
                            f"<blockquote>📦 <b>إصلاح تلقائي لحزمة TelegramBot</b></blockquote>\n\n"
                            f"<blockquote>"
                            f"📄 <code>{file_name}</code>\n"
                            f"تم ضبط إصدار <code>node-telegram-bot-api</code> المتوافق وجاري إعادة التشغيل تلقائياً..."
                            f"</blockquote>",
                            parse_mode='HTML')
                except Exception:
                    pass
                return
            except Exception as ex:
                logger.warning(f"فشل تثبيت node-telegram-bot-api المتوافق تلقائياً: {ex}")

        # فحص الحزم الناقصة
        node_missing_match = re.search(
            r"Error: Cannot find module ['\"]?(@?[A-Za-z0-9_.-]+(?:\/[A-Za-z0-9_.-]+)?)['\"]?",
            stopped_logs
        )
        if node_missing_match:
            raw_pkg = node_missing_match.group(1).strip()
            if not raw_pkg.startswith('.'):
                if raw_pkg.startswith('@'):
                    parts = raw_pkg.split('/')
                    missing_pkg = f"{parts[0]}/{parts[1]}" if len(parts) > 1 else raw_pkg
                else:
                    missing_pkg = raw_pkg.split('/')[0]

                try:
                    with open(script_path, 'r', encoding='utf-8', errors='ignore') as sf:
                        src = sf.read()
                except Exception:
                    src = ""
                install_pkg = _resolve_npm_install_spec(missing_pkg, src)

                logger.info(f"🐳 اكتشاف موديول Node ناقص: {missing_pkg} → {install_pkg} | {script_key}")
                try:
                    client = get_docker_client()
                    if client:
                        _docker_run_install(client, DOCKER_NODE_IMAGE, user_folder,
                            ["npm", "install", "--no-audit", "--no-fund", install_pkg],
                            env={'npm_config_cache': '/tmp/.npm'})
                    current_info = bot_scripts.get(script_key)
                    if current_info and current_info.get('container') is container:
                        bot_scripts.pop(script_key, None)
                    threading.Thread(
                        target=_run_in_docker,
                        args=(script_path, owner_id, user_folder, file_name,
                              reply_to, script_key, points_paid, runtime, attempt + 1),
                        daemon=True
                    ).start()
                    try:
                        for tid in set([chat_id, owner_id]):
                            bot.send_message(tid,
                                f"<blockquote>📦 <b>اكتشاف حزمة npm ناقصة</b></blockquote>\n\n"
                                f"<blockquote>"
                                f"📄 <code>{file_name}</code>\n"
                                f"🔎 <code>{missing_pkg}</code>\n"
                                f"تم تثبيتها وجاري إعادة التشغيل تلقائياً..."
                                f"</blockquote>",
                                parse_mode='HTML')
                    except Exception:
                        pass
                    return
                except Exception as ex:
                    logger.warning(f"فشل تثبيت حزمة npm تلقائياً: {ex}")

    current_info = bot_scripts.get(script_key)
    if current_info and current_info.get('container') is container:
        bot_scripts.pop(script_key, None)

    logger.info(f"🐳 الحاوية متوقفة: {container.name} exit_code={exit_code}")
    crashed_early = time.time() < grace
    safe_file_name = str(file_name).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

    # استخراج مقطع الخطأ إن وجد
    error_excerpt = ""
    if exit_code != 0 and stopped_logs:
        log_lines = [l.strip() for l in stopped_logs.strip().splitlines() if l.strip()]
        if log_lines:
            error_excerpt = "\n".join(log_lines[max(0, len(log_lines)-6):])
            if len(error_excerpt) > 400:
                error_excerpt = error_excerpt[-400:]
            error_excerpt = error_excerpt.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

    # أزرار الإجراء السريع للمستخدم
    tok = file_token(file_name)
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        create_emoji_btn("📄 السجلات", callback=f"flogs_{owner_id}_{tok}", emoji_id=E['terminal']),
        create_emoji_btn("🔄 إعادة تشغيل", callback=f"frestart_{owner_id}_{tok}", emoji_id=E['rocket'])
    )
    if exit_code != 0 and os.path.splitext(file_name)[1].lower() in ('.py', '.js', '.php'):
        markup.add(
            create_emoji_btn("🤖 إصلاح بالذكاء الاصطناعي", callback=f"fai_{owner_id}_{tok}", emoji_id=E['sparkles'])
        )

    if exit_code == 0:
        status_msg = (
            f"<blockquote>✅ <b>اكتمل تنفيذ الملف بنجاح</b></blockquote>\n\n"
            f"<blockquote>"
            f"📄 <code>{safe_file_name}</code>\n"
            f"🐳 Exit Code: <code>0</code> (توقف طبيعي / انتهاء المهمة)"
            f"</blockquote>"
        )
    else:
        err_block = f"\n\n<b>🔍 سبب التوقف / الخطأ:</b>\n<pre>{error_excerpt}</pre>" if error_excerpt else ""
        status_msg = (
            f"<blockquote>{e('warning','⚠️')} <b>الحاوية وقفت</b></blockquote>\n\n"
            f"<blockquote>"
            f"📄 <code>{safe_file_name}</code>\n"
            f"🐳 Exit Code: <code>{exit_code}</code>\n"
            f"<b>النوع:</b> {'فشل التشغيل' if crashed_early else 'توقف أثناء العمل'}"
            f"{err_block}"
            f"</blockquote>"
        )

    for target_chat in set([chat_id, owner_id]):
        try:
            bot.send_message(target_chat, status_msg, reply_markup=markup, parse_mode='HTML')
        except Exception:
            pass

    if crashed_early and exit_code != 0:
        refund_on_failure(owner_id, file_name, points_paid, f"فشل التشغيل في الحاوية (code={exit_code})")
    log_activity(owner_id, "docker_stopped", f"{file_name} code={exit_code}", "warn")
    logger.warning(f"🐳 Docker stopped: {script_key} code={exit_code}")


# ═══════════════════════════════════════════════════════════════
# 🧱 Sandbox-lite (بدون Docker): audit hook بيمنع سكربت بايثون يقرا/يكتب برا مجلده
# ═══════════════════════════════════════════════════════════════

_BOT_DIR = os.path.dirname(os.path.abspath(__file__))
SANDBOX_DIR = os.path.join(_BOT_DIR, "_sandbox_guard")

_SANDBOX_GUARD_SRC = r'''
import os, sys, site
_ALLOW_SUB = os.environ.pop("SANDBOX_ALLOW_SUBPROCESS", "0") == "1"
_USER = os.environ.pop("SANDBOX_USER_DIR", None)
_DENY = os.environ.pop("SANDBOX_DENY_DIR", None)
if _USER:
    _USER = os.path.realpath(_USER)
    _DENY = os.path.realpath(_DENY) if _DENY else None
    _roots = set()
    def _add(p):
        try:
            if not p or not os.path.exists(p):
                return
            r = os.path.realpath(p)
            # لا نسمح بأي مجلد يحتوي على ملفات البوت نفسه
            if _DENY and (_DENY == r or _DENY.startswith(r.rstrip(os.sep) + os.sep)):
                return
            if r == os.sep:
                return
            _roots.add(r)
        except Exception:
            pass
    for _p in list(sys.path):
        _add(_p)
    for _p in (sys.prefix, sys.base_prefix, sys.exec_prefix,
               "/usr/lib", "/usr/local/lib", "/lib", "/usr/share/zoneinfo",
               "/usr/share/ca-certificates", "/etc/ssl", "/etc/pki", "/etc/ca-certificates",
               "/etc/resolv.conf", "/etc/hosts", "/etc/nsswitch.conf", "/etc/localtime",
               "/etc/os-release", "/etc/mime.types", "/proc/self", "/proc/cpuinfo", "/proc/meminfo",
               "/proc/sys/kernel/random", "/dev/null", "/dev/urandom", "/dev/random", "/dev/zero",
               "/sys/devices/system/cpu"):
        _add(_p)
    try:
        _add(site.getusersitepackages())
    except Exception:
        pass
    _add(os.environ.get("SSL_CERT_FILE"))
    _add(os.environ.get("SSL_CERT_DIR"))

    def _inside(real, root):
        return real == root or real.startswith(root + os.sep)

    def _ok(path):
        try:
            if isinstance(path, int) or path is None:
                return True
            p = os.fsdecode(path)
            if not os.path.isabs(p):
                p = os.path.join(os.getcwd(), p)
            real = os.path.realpath(p)
        except Exception:
            return False
        if _inside(real, _USER):
            return True
        for r in _roots:
            if _inside(real, r):
                return True
        return False

    _PATH_EVENTS = {
        "os.listdir", "os.scandir", "os.remove", "os.rename", "os.rmdir", "os.mkdir",
        "os.chmod", "os.chown", "os.symlink", "os.link", "os.truncate", "os.utime",
        "os.chdir", "os.readlink", "glob.glob", "glob.glob/2",
        "shutil.copyfile", "shutil.copymode", "shutil.copystat", "shutil.copytree",
        "shutil.move", "shutil.rmtree", "shutil.make_archive", "shutil.unpack_archive",
    }
    _EXEC_EVENTS = {
        "subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.spawn",
    }
    _ALWAYS_BLOCK = {"ctypes.dlopen", "ctypes.dlsym", "cffi.dlopen", "ctypes.addressof"}

    def _hook(event, args):
        if event == "open":
            if not _ok(args[0]):
                raise PermissionError("blocked by sandbox")
        elif event in _PATH_EVENTS:
            for a in args[:2]:
                if isinstance(a, (str, bytes, os.PathLike)) and not _ok(a):
                    raise PermissionError("blocked by sandbox")
        elif event in _EXEC_EVENTS:
            if not _ALLOW_SUB:
                cmd_repr = str(args[0]) if args and len(args) > 0 else ""
                if not any(k in cmd_repr for k in ("ffmpeg", "ffprobe")):
                    raise PermissionError("blocked by sandbox")
        elif event in _ALWAYS_BLOCK:
            raise PermissionError("blocked by sandbox")

    sys.addaudithook(_hook)
'''

def ensure_sandbox_guard():
    try:
        os.makedirs(SANDBOX_DIR, exist_ok=True)
        path = os.path.join(SANDBOX_DIR, "sitecustomize.py")
        cur = None
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                cur = f.read()
        if cur != _SANDBOX_GUARD_SRC:
            with open(path, "w", encoding="utf-8") as f:
                f.write(_SANDBOX_GUARD_SRC)
    except Exception as ex:
        logger.error(f"sandbox guard: {ex}")

def _sandbox_env(user_folder):
    """بيئة نظيفة (من غير توكنات/متغيرات السيرفر) + تفعيل الـ audit hook"""
    ensure_sandbox_guard()
    tmp = os.path.join(user_folder, ".tmp")
    try:
        os.makedirs(tmp, exist_ok=True)
    except Exception:
        pass
    try:
        import site as _site
        userbase = _site.getuserbase()
    except Exception:
        userbase = None
    env = {
        'PATH': os.environ.get('PATH', '/usr/local/bin:/usr/bin:/bin'),
        'HOME': user_folder,
        'TMPDIR': tmp,
        'LANG': os.environ.get('LANG', 'C.UTF-8'),
        'PYTHONUNBUFFERED': '1',
        'PYTHONDONTWRITEBYTECODE': '1',
        'PYTHONPATH': SANDBOX_DIR,
        'SANDBOX_USER_DIR': user_folder,
        'SANDBOX_DENY_DIR': _BOT_DIR,
        'SANDBOX_ALLOW_SUBPROCESS': '1' if SANDBOX_ALLOW_SUBPROCESS else '0',
    }
    if userbase:
        env['PYTHONUSERBASE'] = userbase
    for k in ('SSL_CERT_FILE', 'SSL_CERT_DIR', 'TZ'):
        if os.environ.get(k):
            env[k] = os.environ[k]
    return env

def _try_docker_dispatch(script_path, owner_id, user_folder, file_name,
                         reply_to, script_key, points_paid, runtime, attempt):
    """يرجّع True لو الطلب اتعالج (نجح أو اترفض) وماينفعش نكمل بالوضع العادي"""
    if not DOCKER_ENABLED:
        return False
    if docker_available():
        _run_in_docker(script_path, owner_id, user_folder, file_name,
                       reply_to, script_key, points_paid, runtime, attempt=attempt)
        return True
    if DOCKER_FALLBACK_TO_HOST and SANDBOX_LITE:
        if runtime == 'node' and not HOST_MODE_ALLOW_JS:
            bot.reply_to(reply_to, "❌ ملفات JS محتاجة بيئة معزولة (Docker) ومش متاحة على السيرفر ده حالياً. ارفع ملف Python.")
            refund_on_failure(owner_id, file_name, points_paid, "JS بدون عزل")
            return True
        logger.warning("⚠️ Docker مش متاح → sandbox-lite")
        return False
    bot.reply_to(reply_to, "❌ بيئة التشغيل المعزولة مش متاحة حالياً. جرّب بعد شوية.")
    refund_on_failure(owner_id, file_name, points_paid, "Docker مش متاح")
    return True

def cleanup_docker_containers():
    """تنظيف الحاويات النشطة اليتيمة، مع مسح الحاويات المتوقفة القديمة بانتظام"""
    while True:
        try:
            time.sleep(300)
            if not DOCKER_ENABLED:
                continue
            client = get_docker_client()
            if not client:
                continue
            known = {v.get('container_name') for v in list(bot_scripts.values()) if v.get('docker')}
            all_containers = client.containers.list(all=True, filters={'label': DOCKER_LABEL})
            exited_containers = []
            for c in all_containers:
                if c.labels.get(DOCKER_LABEL) == "install":
                    try:
                        c.remove(force=True)
                    except Exception:
                        pass
                    continue
                if str(getattr(c, 'status', '')).lower() in ('created', 'exited', 'dead'):
                    exited_containers.append(c)
                    continue
                if c.name not in known:
                    try:
                        c.remove(force=True)
                        logger.info(f"🧹 اتمسحت حاوية يتيمة: {c.name}")
                    except Exception:
                        pass
            if len(exited_containers) > 5:
                for old_c in exited_containers[:-5]:
                    try:
                        old_c.remove(force=True)
                        logger.info(f"🧹 اتمسحت حاوية متوقفة قديمة: {old_c.name}")
                    except Exception:
                        pass
        except Exception as ex:
            logger.error(f"cleanup_docker: {ex}")

# ═══════════════════════════════════════════════════════════════
# 🐍 تشغيل Python
# ═══════════════════════════════════════════════════════════════

def run_py_script(script_path, owner_id, user_folder, file_name, reply_to,
                  attempt=1, points_paid=0, is_retry=False):
    """تشغيل ملف Python"""
    max_attempts = 2
    if attempt > max_attempts:
        bot.reply_to(reply_to, f"❌ معرفناش نشغّل `{file_name}` بعد {max_attempts} محاولات.")
        refund_on_failure(owner_id, file_name, points_paid, "عدّينا عدد المحاولات")
        return

    script_key = f"{owner_id}_{file_name}"
    script_path = os.path.abspath(script_path)
    user_folder = os.path.abspath(user_folder)
    logger.info(f"▶️ PY: {script_key} (محاولة {attempt})")

    try:
        if not os.path.exists(script_path):
            bot.reply_to(reply_to, f"❌ الملف `{file_name}` مش موجود!")
            refund_on_failure(owner_id, file_name, points_paid, "الملف مش موجود")
            if owner_id in user_files:
                user_files[owner_id] = [f for f in user_files[owner_id] if f[0] != file_name]
            db_execute("DELETE FROM files WHERE user_id=? AND file_name=?", (owner_id, file_name))
            return

        # 🐳 وضع Docker (معزول)
        if _try_docker_dispatch(script_path, owner_id, user_folder, file_name,
                                reply_to, script_key, points_paid, 'python', attempt):
            return

        # ── فحص أولي ──
        if attempt == 1:
            try:
                check = subprocess.Popen(
                    [sys.executable, script_path],
                    env=_sandbox_env(user_folder),
                    cwd=user_folder,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    text=True, encoding='utf-8', errors='ignore'
                )
                try:
                    stdout, stderr = check.communicate(timeout=5)
                    rc = check.returncode
                    if rc != 0 and stderr:
                        match = re.search(r"ModuleNotFoundError: No module named '(.+?)'", stderr)
                        if match:
                            mod = match.group(1).strip().strip("'\"")
                            logger.info(f"مكتبة ناقصة: {mod}")
                            if install_pip_module(mod, reply_to):
                                bot.reply_to(reply_to, "🔄 بنجرب تاني...")
                                time.sleep(2)
                                threading.Thread(
                                    target=run_py_script,
                                    args=(script_path, owner_id, user_folder, file_name,
                                          reply_to, attempt + 1, points_paid, True)
                                ).start()
                                return
                            else:
                                bot.reply_to(reply_to, f"❌ معرفناش ننزّل `{mod}`")
                                refund_on_failure(owner_id, file_name, points_paid, "فشل تنزيل المكتبات")
                                return
                        else:
                            bot.reply_to(reply_to,
                                f"❌ فيه غلط في `{file_name}`:\n```\n{stderr[:500]}\n```",
                                parse_mode='Markdown')
                            refund_on_failure(owner_id, file_name, points_paid, "غلط في الكود")
                            return
                except subprocess.TimeoutExpired:
                    if check.poll() is None:
                        check.kill()
                        check.communicate()
                    logger.info("⏱ الفحص الأولي انتهى (طبيعي للنصوص الدائمة)")
            except Exception as ex:
                logger.error(f"خطأ فحص: {ex}")

        # ── التشغيل الفعلي ──
        log_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
        try:
            log_file = open(log_path, 'w', encoding='utf-8', errors='ignore')
        except Exception as ex:
            bot.reply_to(reply_to, f"❌ معرفناش نفتح السجل: {ex}")
            refund_on_failure(owner_id, file_name, points_paid, "معرفناش نعمل السجل")
            return

        try:
            startupinfo = None
            creationflags = 0
            if os.name == 'nt':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

            process = subprocess.Popen(
                [sys.executable, script_path],
                env=_sandbox_env(user_folder),
                cwd=user_folder,
                stdout=log_file, stderr=log_file,
                stdin=subprocess.PIPE,
                startupinfo=startupinfo, creationflags=creationflags
            )

            bot_scripts[script_key] = {
                'process': process,
                'log_file': log_file,
                'file_name': file_name,
                'owner_id': owner_id,
                'chat_id': reply_to.chat.id,
                'user_folder': user_folder,
                'start_time': datetime.now(),
                'type': 'py',
                'script_key': script_key,
                'points_paid': points_paid,
                'startup_grace': time.time() + 5   # 5 ثواني فرصة قبل مراقبة الفشل
            }

            bot.reply_to(reply_to,
                f"<blockquote>{e('check','✅')} <b>اتشغّل</b></blockquote>\n\n"
                f"<blockquote>"
                f"📄 <code>{file_name}</code>\n"
                f"🆔 PID: <code>{process.pid}</code>"
                f"</blockquote>",
                parse_mode='HTML')
            log_activity(owner_id, "start_py", file_name)
            logger.info(f"✅ PY: {script_key} PID={process.pid}")

        except FileNotFoundError:
            bot.reply_to(reply_to, "❌ Python مش موجود!")
            log_file.close()
            refund_on_failure(owner_id, file_name, points_paid, "Python مش موجود")
        except Exception as ex:
            log_file.close()
            bot.reply_to(reply_to, f"❌ حصل غلط: {ex}")
            logger.error(f"خطأ تشغيل: {ex}")
            refund_on_failure(owner_id, file_name, points_paid, "غلط عام")

    except Exception as ex:
        logger.error(f"❌ حصل غلط run_py: {ex}")
        refund_on_failure(owner_id, file_name, points_paid, "غلط مش متوقع")

# ═══════════════════════════════════════════════════════════════
# 🟠 تشغيل Node.js
# ═══════════════════════════════════════════════════════════════

def run_js_script(script_path, owner_id, user_folder, file_name, reply_to,
                  attempt=1, points_paid=0, is_retry=False):
    """تشغيل ملف Node.js"""
    max_attempts = 2
    if attempt > max_attempts:
        bot.reply_to(reply_to, f"❌ معرفناش نشغّل `{file_name}` بعد {max_attempts} محاولات.")
        refund_on_failure(owner_id, file_name, points_paid, "عدّينا عدد المحاولات")
        return

    script_key = f"{owner_id}_{file_name}"
    script_path = os.path.abspath(script_path)
    user_folder = os.path.abspath(user_folder)
    logger.info(f"▶️ JS: {script_key} (محاولة {attempt})")

    try:
        if not os.path.exists(script_path):
            bot.reply_to(reply_to, f"❌ الملف `{file_name}` مش موجود!")
            refund_on_failure(owner_id, file_name, points_paid, "الملف مش موجود")
            return

        # 🐳 وضع Docker (معزول)
        if _try_docker_dispatch(script_path, owner_id, user_folder, file_name,
                                reply_to, script_key, points_paid, 'node', attempt):
            return

        # ── فحص أولي ──
        if attempt == 1:
            try:
                check = subprocess.Popen(
                    ['node', script_path],
                    cwd=user_folder,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    text=True, encoding='utf-8', errors='ignore'
                )
                try:
                    stdout, stderr = check.communicate(timeout=5)
                    if check.returncode != 0 and stderr:
                        match = re.search(r"Cannot find module '(.+?)'", stderr)
                        if match:
                            mod = match.group(1).strip().strip("'\"")
                            if not mod.startswith('.') and not mod.startswith('/'):
                                if install_npm_module(mod, user_folder, reply_to):
                                    time.sleep(2)
                                    threading.Thread(
                                        target=run_js_script,
                                        args=(script_path, owner_id, user_folder, file_name,
                                              reply_to, attempt + 1, points_paid, True)
                                    ).start()
                                    return
                                else:
                                    refund_on_failure(owner_id, file_name, points_paid, "فشل تنزيل npm")
                                    return
                except subprocess.TimeoutExpired:
                    if check.poll() is None:
                        check.kill()
                        check.communicate()
            except FileNotFoundError:
                bot.reply_to(reply_to, "❌ Node.js مش موجود!")
                refund_on_failure(owner_id, file_name, points_paid, "Node.js مش موجود")
                return
            except Exception as ex:
                logger.error(f"خطأ فحص JS: {ex}")

        # ── التشغيل الفعلي ──
        log_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
        try:
            log_file = open(log_path, 'w', encoding='utf-8', errors='ignore')
        except Exception as ex:
            bot.reply_to(reply_to, f"❌ معرفناش نفتح السجل: {ex}")
            refund_on_failure(owner_id, file_name, points_paid, "معرفناش نعمل السجل")
            return

        try:
            process = subprocess.Popen(
                ['node', script_path],
                cwd=user_folder,
                stdout=log_file, stderr=log_file,
                stdin=subprocess.PIPE
            )

            bot_scripts[script_key] = {
                'process': process,
                'log_file': log_file,
                'file_name': file_name,
                'owner_id': owner_id,
                'chat_id': reply_to.chat.id,
                'user_folder': user_folder,
                'start_time': datetime.now(),
                'type': 'js',
                'script_key': script_key,
                'points_paid': points_paid,
                'startup_grace': time.time() + 5
            }

            bot.reply_to(reply_to,
                f"<blockquote>{e('check','✅')} <b>اتشغّل</b></blockquote>\n\n"
                f"<blockquote>"
                f"📄 <code>{file_name}</code>\n"
                f"🆔 PID: <code>{process.pid}</code>"
                f"</blockquote>",
                parse_mode='HTML')
            log_activity(owner_id, "start_js", file_name)
            logger.info(f"✅ JS: {script_key} PID={process.pid}")

        except FileNotFoundError:
            bot.reply_to(reply_to, "❌ Node.js مش موجود!")
            log_file.close()
            refund_on_failure(owner_id, file_name, points_paid, "Node.js مش موجود")
        except Exception as ex:
            log_file.close()
            bot.reply_to(reply_to, f"❌ حصل غلط: {ex}")
            logger.error(f"خطأ تشغيل JS: {ex}")
            refund_on_failure(owner_id, file_name, points_paid, "غلط عام")

    except Exception as ex:
        logger.error(f"❌ حصل غلط run_js: {ex}")
        refund_on_failure(owner_id, file_name, points_paid, "غلط مش متوقع")

# ═══════════════════════════════════════════════════════════════
# 🐘 تشغيل PHP
# ═══════════════════════════════════════════════════════════════

def run_php_script(script_path, owner_id, user_folder, file_name, reply_to,
                   attempt=1, points_paid=0, is_retry=False):
    """تشغيل ملف PHP"""
    max_attempts = 2
    if attempt > max_attempts:
        bot.reply_to(reply_to, f"❌ معرفناش نشغّل `{file_name}` بعد {max_attempts} محاولات.")
        refund_on_failure(owner_id, file_name, points_paid, "عدّينا عدد المحاولات")
        return

    script_key = f"{owner_id}_{file_name}"
    script_path = os.path.abspath(script_path)
    user_folder = os.path.abspath(user_folder)
    logger.info(f"▶️ PHP: {script_key} (محاولة {attempt})")

    try:
        if not os.path.exists(script_path):
            bot.reply_to(reply_to, f"❌ الملف `{file_name}` مش موجود!")
            refund_on_failure(owner_id, file_name, points_paid, "الملف مش موجود")
            return

        # 🐳 وضع Docker (معزول)
        if _try_docker_dispatch(script_path, owner_id, user_folder, file_name,
                                reply_to, script_key, points_paid, 'php', attempt):
            return

        # ── فحص أولي (Syntax Check) ──
        if attempt == 1:
            try:
                check = subprocess.Popen(
                    ['php', '-l', script_path],
                    cwd=user_folder,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    text=True, encoding='utf-8', errors='ignore'
                )
                try:
                    stdout, stderr = check.communicate(timeout=5)
                    if check.returncode != 0:
                        err = stderr.strip() or stdout.strip()
                        bot.reply_to(reply_to,
                            f"❌ فيه خطأ syntax في ملف PHP `{file_name}`:\n```\n{err[:500]}\n```",
                            parse_mode='Markdown')
                        refund_on_failure(owner_id, file_name, points_paid, "خطأ في كود PHP")
                        return
                except subprocess.TimeoutExpired:
                    if check.poll() is None:
                        check.kill()
                        check.communicate()
            except FileNotFoundError:
                bot.reply_to(reply_to, "❌ PHP مش موجود على السيرفر!")
                refund_on_failure(owner_id, file_name, points_paid, "PHP مش موجود")
                return
            except Exception as ex:
                logger.error(f"خطأ فحص PHP: {ex}")

        # ── التشغيل الفعلي ──
        log_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
        try:
            log_file = open(log_path, 'w', encoding='utf-8', errors='ignore')
        except Exception as ex:
            bot.reply_to(reply_to, f"❌ معرفناش نفتح السجل: {ex}")
            refund_on_failure(owner_id, file_name, points_paid, "معرفناش نعمل السجل")
            return

        try:
            process = subprocess.Popen(
                ['php', script_path],
                cwd=user_folder,
                stdout=log_file, stderr=log_file,
                stdin=subprocess.PIPE
            )

            bot_scripts[script_key] = {
                'process': process,
                'log_file': log_file,
                'file_name': file_name,
                'owner_id': owner_id,
                'chat_id': getattr(reply_to, 'chat', type('', (), {'id': owner_id})).id,
                'user_folder': user_folder,
                'start_time': datetime.now(),
                'type': 'php',
                'script_key': script_key,
                'points_paid': points_paid,
                'startup_grace': time.time() + 5
            }

            bot.reply_to(reply_to,
                f"<blockquote>{e('check','✅')} <b>اتشغّل</b></blockquote>\n\n"
                f"<blockquote>"
                f"📄 <code>{file_name}</code> (PHP)\n"
                f"🆔 PID: <code>{process.pid}</code>"
                f"</blockquote>",
                parse_mode='HTML')
            log_activity(owner_id, "start_php", file_name)
            logger.info(f"✅ PHP: {script_key} PID={process.pid}")

        except FileNotFoundError:
            bot.reply_to(reply_to, "❌ PHP مش موجود!")
            log_file.close()
            refund_on_failure(owner_id, file_name, points_paid, "PHP مش موجود")
        except Exception as ex:
            log_file.close()
            bot.reply_to(reply_to, f"❌ حصل غلط: {ex}")
            logger.error(f"خطأ تشغيل PHP: {ex}")
            refund_on_failure(owner_id, file_name, points_paid, "غلط عام")

    except Exception as ex:
        logger.error(f"❌ حصل غلط run_php: {ex}")
        refund_on_failure(owner_id, file_name, points_paid, "غلط مش متوقع")

# ═══════════════════════════════════════════════════════════════
# 📦 معالجة ZIP
# ═══════════════════════════════════════════════════════════════

def _safe_zip_members(zf, destination, max_unpacked=200 * 1024 * 1024, max_files=2500):
    """Validate and extract an archive without traversal, symlink, or ZIP-bomb paths."""
    base = os.path.realpath(destination)
    infos = zf.infolist()
    if len(infos) > max_files:
        raise zipfile.BadZipFile("الأرشيف يحتوي على عدد ملفات أكبر من الحد المسموح")
    total = 0
    for info in infos:
        name = info.filename.replace("\\", "/")
        if not name or name.startswith("/") or re.match(r"^[A-Za-z]:", name):
            raise zipfile.BadZipFile(f"مسار غير آمن داخل ZIP: {name[:120]}")
        parts = [p for p in name.split("/") if p not in ("", ".")]
        if any(p == ".." for p in parts):
            raise zipfile.BadZipFile(f"مسار غير آمن داخل ZIP: {name[:120]}")
        target = os.path.realpath(os.path.join(base, *parts))
        if os.path.commonpath([base, target]) != base:
            raise zipfile.BadZipFile(f"مسار خارج مجلد المشروع: {name[:120]}")
        # Reject Unix symlink entries (external attributes file type 0120000).
        mode = (info.external_attr >> 16) & 0xFFFF
        if (mode & 0o170000) == 0o120000:
            raise zipfile.BadZipFile(f"الروابط الرمزية غير مسموحة داخل ZIP: {name[:120]}")
        total += info.file_size
        if total > max_unpacked:
            raise zipfile.BadZipFile("حجم الملفات بعد فك الضغط يتجاوز 200MB")
        if info.file_size and info.compress_size == 0:
            raise zipfile.BadZipFile("نسبة ضغط غير صالحة داخل ZIP")
        if info.compress_size and info.file_size / info.compress_size > 250:
            raise zipfile.BadZipFile("نسبة ضغط مرتفعة بشكل غير آمن داخل ZIP")
    zf.extractall(base)
    return total


def _find_project_entrypoint(project_root):
    """Find a supported entrypoint recursively; prefer conventional names and shallow paths."""
    preferred = {
        ".py": ["main.py", "bot.py", "app.py", "index.py"],
        ".js": ["index.js", "main.js", "bot.js", "app.js"],
        ".php": ["index.php", "bot.php", "main.php", "app.php"],
    }
    candidates = []
    ignored = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
    for current, dirs, files in os.walk(project_root):
        dirs[:] = [d for d in dirs if d not in ignored and not d.startswith(".")]
        for name in files:
            ext = os.path.splitext(name)[1].lower()
            if ext in preferred:
                rel = os.path.relpath(os.path.join(current, name), project_root)
                candidates.append(rel)
    if not candidates:
        return None, None
    for ext, names in preferred.items():
        for wanted in names:
            matches = sorted((p for p in candidates if os.path.basename(p).lower() == wanted),
                              key=lambda p: (p.count(os.sep), len(p), p.lower()))
            if matches:
                return matches[0], ext[1:]
    candidates.sort(key=lambda p: (p.count(os.sep), len(p), p.lower()))
    selected = candidates[0]
    return selected, os.path.splitext(selected)[1].lower()[1:]


def handle_zip(downloaded_content, zip_name, message, points_paid=0, sub_id=None):
    """Extract a ZIP project (including nested folders) and launch its detected entrypoint."""
    user_id = message.from_user.id
    user_folder = get_user_folder(user_id)
    temp_dir = None
    try:
        temp_dir = tempfile.mkdtemp(prefix=f"zip_{user_id}_")
        zip_path = os.path.join(temp_dir, "upload.zip")
        extract_dir = os.path.join(temp_dir, "extracted")
        os.makedirs(extract_dir, exist_ok=True)
        with open(zip_path, "wb") as f:
            f.write(downloaded_content)
        with zipfile.ZipFile(zip_path, "r") as zf:
            _safe_zip_members(zf, extract_dir)

        # If the archive has one wrapper folder, use it as project root.
        entries = [os.path.join(extract_dir, n) for n in os.listdir(extract_dir)]
        project_root = extract_dir
        # Ignore common archive wrapper noise when detecting a single project folder.
        metadata_names = {"__MACOSX", ".DS_Store", "README", "README.md", "README.txt",
                          "LICENSE", "LICENSE.txt", ".gitignore"}
        meaningful = [p for p in entries if os.path.basename(p) not in metadata_names]
        if len(meaningful) == 1 and os.path.isdir(meaningful[0]):
            project_root = meaningful[0]

        main_rel, ftype = _find_project_entrypoint(project_root)
        if not main_rel:
            bot.reply_to(message, "❌ لم أجد ملف تشغيل مدعومًا داخل ZIP. أضف main.py أو bot.py أو app.py أو index.js أو bot.js أو index.php.")
            refund_on_failure(user_id, zip_name, points_paid, "لم يتم العثور على ملف تشغيل داخل ZIP")
            return

        # Keep the archive's directory tree, assets, and configuration files intact.
        for item in os.listdir(project_root):
            src = os.path.join(project_root, item)
            dst = os.path.join(user_folder, item)
            if os.path.isdir(src):
                if os.path.exists(dst):
                    if os.path.isdir(dst):
                        shutil.rmtree(dst)
                    else:
                        os.remove(dst)
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)

        main_file = main_rel.replace(os.sep, "/")
        main_path = os.path.join(user_folder, main_rel)
        if not os.path.isfile(main_path):
            raise FileNotFoundError(f"ملف التشغيل غير موجود بعد الاستخراج: {main_file}")

        # Requirements are installed only inside the isolated container path by the runtime.
        # Never execute setup.py or npm lifecycle scripts on the host as part of ZIP upload.
        db_execute("""INSERT OR REPLACE INTO files
                      (user_id, file_name, file_type, uploaded_at, status)
                      VALUES (?, ?, ?, ?, 'approved')""",
                   (user_id, main_file, ftype, datetime.now().isoformat()))
        if user_id not in user_files:
            user_files[user_id] = []
        user_files[user_id] = [f for f in user_files[user_id] if f[0] != main_file]
        user_files[user_id].append((main_file, ftype))

        bot.reply_to(message,
            f"✅ تم استخراج المشروع كاملًا مع المجلدات الداخلية.\n"
            f"📁 ملف التشغيل: <code>{main_file}</code>\n"
            f"🧩 النوع: <b>{ftype.upper()}</b>\n"
            f"🚀 جاري بدء التشغيل...", parse_mode="HTML")
        if ftype == "py":
            target = run_py_script
        elif ftype == "php":
            target = run_php_script
        else:
            target = run_js_script
        threading.Thread(target=target,
            args=(main_path, user_id, user_folder, main_file, message, 1, points_paid),
            daemon=True).start()
    except zipfile.BadZipFile as ex:
        bot.reply_to(message, f"❌ ملف ZIP غير صالح أو غير آمن: {str(ex)[:250]}")
        refund_on_failure(user_id, zip_name, points_paid, "أرشيف ZIP غير صالح")
    except Exception as ex:
        logger.exception("ZIP project processing failed")
        bot.reply_to(message, f"❌ تعذرت معالجة المشروع: {str(ex)[:250]}")
        refund_on_failure(user_id, zip_name, points_paid, "فشل معالجة مشروع ZIP")
    finally:
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)

# ═══════════════════════════════════════════════════════════════
# 🛑 إيقاف العمليات
# ═══════════════════════════════════════════════════════════════

def is_script_running(owner_id, file_name):
    """فحص إذا كان السكربت يعمل"""
    key = f"{owner_id}_{file_name}"
    info = bot_scripts.get(key)
    if not info:
        return False

    # ── Docker ──
    if info.get('docker'):
        try:
            container = info.get('container')
            if not container:
                cleanup_script_entry(key)
                return False
            container.reload()
            alive = container.status in ('running', 'paused', 'restarting')
            if not alive:
                cleanup_script_entry(key)
            return alive
        except Exception:
            cleanup_script_entry(key)
            return False

    if not info.get('process'):
        return False
    try:
        proc = psutil.Process(info['process'].pid)
        alive = proc.is_running() and proc.status() != psutil.STATUS_ZOMBIE
        if not alive:
            cleanup_script_entry(key)
        return alive
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        cleanup_script_entry(key)
        return False

def cleanup_script_entry(key):
    """تنظيف مدخل"""
    info = bot_scripts.pop(key, None)
    if info and info.get('log_file'):
        try:
            if not info['log_file'].closed:
                info['log_file'].close()
        except:
            pass

def kill_process_tree(process_info):
    """قتل شجرة العمليات"""
    key = process_info.get('script_key', '?')
    process_info['stopping'] = True

    # ── Docker ──
    if process_info.get('docker'):
        container = process_info.get('container')
        if container:
            try:
                container.unpause()      # الحاوية المجمّدة ما بتستجيبش لـ stop
            except Exception:
                pass
            try:
                container.stop(timeout=3)
            except Exception:
                pass
        logger.info(f"🛑 Docker stopped and retained: {key}")
        return

    try:
        if process_info.get('log_file'):
            try:
                if not process_info['log_file'].closed:
                    process_info['log_file'].close()
            except:
                pass

        process = process_info.get('process')
        if not process or not hasattr(process, 'pid'):
            return

        pid = process.pid
        try:
            parent = psutil.Process(pid)
            children = parent.children(recursive=True)

            # لو الملف متوقف مؤقتاً لازم نفكه الأول عشان أمر الإنهاء يوصله
            for pr in [parent] + children:
                try:
                    if pr.status() == psutil.STATUS_STOPPED:
                        pr.resume()
                except Exception:
                    pass

            for child in children:
                try:
                    child.terminate()
                except:
                    try:
                        child.kill()
                    except:
                        pass

            gone, alive = psutil.wait_procs(children, timeout=3)
            for p in alive:
                try:
                    p.kill()
                except:
                    pass

            try:
                parent.terminate()
                try:
                    parent.wait(timeout=3)
                except psutil.TimeoutExpired:
                    parent.kill()
            except psutil.NoSuchProcess:
                pass
            except:
                try:
                    parent.kill()
                except:
                    pass

            logger.info(f"🛑 تم إيقاف: {key}")
        except psutil.NoSuchProcess:
            logger.warning(f"العملية مش موجودة: {key}")

    except Exception as ex:
        logger.error(f"خطأ قتل {key}: {ex}")

def stop_script(owner_id, file_name):
    """إيقاف سكربت"""
    key = f"{owner_id}_{file_name}"
    info = bot_scripts.get(key)
    if info:
        kill_process_tree(info)
        bot_scripts.pop(key, None)
        return True
    return False

# ── ⏸ الإيقاف المؤقت / الاستئناف (بيجمّد العملية من غير ما يقتلها) ──

def _tree_procs(pid):
    """العملية الأساسية + كل أولادها"""
    parent = psutil.Process(pid)
    return [parent] + parent.children(recursive=True)

def is_script_paused(owner_id, file_name):
    """هل الملف متوقف مؤقتاً؟"""
    if not is_script_running(owner_id, file_name):
        return False
    info = bot_scripts.get(f"{owner_id}_{file_name}") or {}
    return bool(info.get('paused'))

def pause_script(owner_id, file_name):
    """إيقاف مؤقت (يرجّع True لو نجح)"""
    key = f"{owner_id}_{file_name}"
    if not is_script_running(owner_id, file_name):
        return False
    info = bot_scripts.get(key)
    if not info or info.get('paused'):
        return False

    if info.get('docker'):
        try:
            info['container'].pause()
            info['paused'] = True
            info['paused_at'] = datetime.now()
            logger.info(f"⏸ Docker paused: {key}")
            return True
        except Exception as ex:
            logger.error(f"docker pause {key}: {ex}")
            return False

    try:
        for p in _tree_procs(info['process'].pid):
            try:
                p.suspend()
            except psutil.NoSuchProcess:
                pass
        info['paused'] = True
        info['paused_at'] = datetime.now()
        logger.info(f"⏸ إيقاف مؤقت: {key}")
        return True
    except Exception as ex:
        logger.error(f"خطأ إيقاف مؤقت {key}: {ex}")
        return False

def resume_script(owner_id, file_name):
    """استئناف بعد الإيقاف المؤقت (يرجّع True لو نجح)"""
    key = f"{owner_id}_{file_name}"
    info = bot_scripts.get(key)
    if not info or not info.get('paused'):
        return False

    if info.get('docker'):
        try:
            info['container'].unpause()
            info['paused'] = False
            info.pop('paused_at', None)
            logger.info(f"▶️ Docker resumed: {key}")
            return True
        except Exception as ex:
            logger.error(f"docker resume {key}: {ex}")
            return False

    try:
        for p in _tree_procs(info['process'].pid):
            try:
                p.resume()
            except psutil.NoSuchProcess:
                pass
        info['paused'] = False
        info.pop('paused_at', None)
        logger.info(f"▶️ استئناف: {key}")
        return True
    except Exception as ex:
        logger.error(f"خطأ استئناف {key}: {ex}")
        return False

# ═══════════════════════════════════════════════════════════════
# 🔄 مراقبة العمليات (خلفي)
# ═══════════════════════════════════════════════════════════════

def monitor_processes():
    """مهمة خلفية: مراقبة وإرجاع النقاط عند الفشل"""
    while True:
        try:
            time.sleep(PROCESS_CHECK_INTERVAL)
            for key in list(bot_scripts.keys()):
                info = bot_scripts.get(key)
                if not info:
                    continue
                if info.get('docker'):
                    continue          # الحاويات ليها watcher خاص
                proc = info.get('process')
                if not proc:
                    continue

                try:
                    if proc.poll() is not None:
                        owner_id = info['owner_id']
                        file_name = info['file_name']
                        returncode = proc.returncode
                        points_paid = info.get('points_paid', 0)
                        grace = info.get('startup_grace', 0)

                        logger.warning(f"⚠️ توقف: {key} (code={returncode})")

                        cleanup_script_entry(key)

                        # لو وقع خلال الـ 5 ثواني الأولى = فشل تشغيل
                        # لو وقع بعدها = انتهى بشكل طبيعي (نص بسيط) أو وقع
                        crashed_early = time.time() < grace

                        try:
                            bot.send_message(
                                info['chat_id'],
                                f"<blockquote>{e('warning','⚠️')} <b>السكربت وقف</b></blockquote>\n\n"
                                f"<blockquote>"
                                f"📄 <code>{file_name}</code>\n"
                                f"<b>كود الخروج:</b> <code>{returncode}</code>\n"
                                f"<b>النوع:</b> {'فشل التشغيل' if crashed_early else 'خلص/وقف'}"
                                f"</blockquote>",
                                parse_mode='HTML'
                            )
                        except:
                            pass

                        # إرجاع النقاط لو فشل بسرعة
                        if crashed_early and returncode != 0:
                            refund_on_failure(owner_id, file_name, points_paid,
                                            f"فشل التشغيل (code={returncode})")

                        log_activity(owner_id, "script_stopped",
                                    f"{file_name} code={returncode}", "warn")
                except:
                    pass

        except Exception as ex:
            logger.error(f"خطأ المراقبة: {ex}")

# ═══════════════════════════════════════════════════════════════
# 🎯 نهاية Part 4
# ═══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════
# 🎨 ألوان الأزرار
# ═══════════════════════════════════════════════════════════════

BUTTON_COLORS = {
    'main_upload': 'success',
    'main_files': 'primary',
    'main_points': 'primary',
    'main_referral': 'primary',
    'main_buy_points': 'success',
    'main_speed': 'primary',
    'main_stats': 'primary',
    'main_settings': 'primary',
    'main_dev': 'primary',
    'main_channel': 'primary',
    'main_protection': 'danger',
    'main_admin': 'danger',
    'back': 'danger',
    'confirm': 'success',
    'cancel': 'danger',
    'file_start': 'success',
    'file_stop': 'danger',
    'file_restart': 'primary',
    'file_delete': 'danger',
    'file_logs': 'primary',
    'file_pause': 'primary',
    'file_resume': 'success',
    'admin_stats': 'success',
    'admin_users': 'primary',
    'admin_files': 'primary',
    'admin_backup': 'success',
    'admin_broadcast': 'danger',
    'admin_colors': 'primary',
    'admin_lock': 'danger',
    'admin_packages': 'primary',
    'admin_upload_pkgs': 'primary',
    'admin_forced': 'danger',
    'admin_reviews': 'primary',
    'upload_buy': 'success',
    'buy_pkg': 'success',
    'review_approve': 'success',
    'review_reject': 'danger',
    'review_preview': 'primary',
    'preview_next': 'primary',
    'preview_prev': 'primary',
    'main_daily': 'success',
    'main_redeem': 'primary',
    'gift_claim': 'success',
    'admin_gift': 'success',
    'admin_codes': 'primary',
    'users_ban': 'danger',
    'users_unban': 'success',
    'users_addpts': 'success',
    'users_subpts': 'danger',
    'page_nav': 'primary',
    'wz_choice': 'primary',
    'gift_set_points': 'primary',
    'gift_set_hours': 'primary',
    'gift_disable': 'danger',
    'gift_enable': 'success',
    'codes_new': 'success',
    'codes_bulk': 'primary',
    'codes_disable': 'danger',
    'codes_enable': 'success',
    'codes_delete': 'danger',
    'sys_refresh': 'primary',
    'sys_ram': 'success',
    'sys_tmp': 'danger',
    'sys_logs': 'danger',
    'sys_top': 'primary',
    'sys_restart': 'danger',
    'list_item': 'primary',
    'list_item_off': 'danger',
    'captcha_option': 'primary',
    'bc_redo': 'primary',
    'codes_edit_exp': 'primary',
    'codes_edit_uses': 'primary',
}
_DEFAULT_BUTTON_COLORS = dict(BUTTON_COLORS)

COLOR_GROUPS = {
    'main': [
        ('main_upload', 'زر رفع ملف'),
        ('main_files', 'زر ملفاتي'),
        ('main_points', 'زر نقاطي'),
        ('main_referral', 'زر الإحالة'),
        ('main_buy_points', 'زر شراء نقاط'),
        ('main_speed', 'زر السرعة'),
        ('main_stats', 'زر الإحصائيات'),
        ('main_settings', 'زر الإعدادات'),
        ('main_dev', 'زر DEV'),
        ('main_channel', 'زر القناة'),
        ('main_protection', 'زر الحماية'),
        ('main_admin', 'زر لوحة الأدمن'),
    ],
    'file': [
        ('file_start', 'زر بدء'),
        ('file_stop', 'زر إيقاف'),
        ('file_restart', 'زر إعادة تشغيل'),
        ('file_delete', 'زر حذف'),
        ('file_logs', 'زر السجلات'),
        ('file_pause', 'زر إيقاف مؤقت'),
        ('file_resume', 'زر استئناف'),
    ],
    'admin': [
        ('admin_stats', 'زر الإحصائيات'),
        ('admin_users', 'زر المستخدمين'),
        ('admin_files', 'زر الملفات'),
        ('admin_backup', 'زر النسخ'),
        ('admin_broadcast', 'زر البث'),
        ('admin_colors', 'زر الألوان'),
        ('admin_lock', 'زر القفل'),
        ('admin_packages', 'زر باكدجات النجوم'),
        ('admin_upload_pkgs', 'زر باكدجات الرفع'),
        ('admin_forced', 'زر الاشتراك الإجباري'),
        ('admin_reviews', 'زر المراجعات'),
    ],
    'new': [
        ('main_daily', 'زر الهدية اليومية (للمستخدم)'),
        ('main_redeem', 'زر استخدام كود (للمستخدم)'),
        ('gift_claim', 'زر استلام الهدية'),
        ('admin_gift', 'زر الهدية اليومية (أدمن)'),
        ('admin_codes', 'زر الأكواد (أدمن)'),
        ('users_ban', 'زر حظر مستخدم'),
        ('users_unban', 'زر فك الحظر'),
        ('users_addpts', 'زر إضافة نقاط'),
        ('users_subpts', 'زر خصم نقاط'),
        ('page_nav', 'أزرار السابق / التالي'),
        ('wz_choice', 'أزرار الاختيارات داخل الخطوات'),
        ('gift_set_points', 'زر تغيير نقاط الهدية'),
        ('gift_set_hours', 'زر تغيير مدة الهدية'),
        ('gift_disable', 'زر إيقاف الهدية'),
        ('gift_enable', 'زر تفعيل الهدية'),
        ('codes_new', 'زر كود جديد'),
        ('codes_bulk', 'زر عدة أكواد'),
        ('codes_disable', 'زر إيقاف كود'),
        ('codes_enable', 'زر تفعيل كود'),
        ('codes_delete', 'زر حذف كود'),
        ('sys_refresh', 'زر تحديث النظام'),
        ('sys_ram', 'زر تنظيف الرامات'),
        ('sys_tmp', 'زر ملفات مؤقتة'),
        ('sys_logs', 'زر تنظيف اللوجات'),
        ('sys_top', 'زر أكبر استهلاك'),
        ('sys_restart', 'زر إعادة التشغيل'),
        ('list_item', 'عناصر القوائم (مستخدمين/أكواد)'),
        ('list_item_off', 'عناصر القوائم (محظور/متوقف)'),
        ('captcha_option', 'أزرار التحقق البشري'),
        ('bc_redo', 'زر تغيير رسالة البث'),
        ('codes_edit_exp', 'زر تعديل مدة الكود'),
        ('codes_edit_uses', 'زر تعديل مستخدمين الكود'),
    ],
    'general': [
        ('back', 'زر الرجوع'),
        ('confirm', 'زر التأكيد'),
        ('cancel', 'زر الإلغاء'),
        ('upload_buy', 'زر شراء رفع'),
        ('buy_pkg', 'زر باكدج'),
        ('review_approve', 'زر موافقة'),
        ('review_reject', 'زر رفض'),
        ('review_preview', 'زر معاينة'),
    ]
}

def get_btn_color(key):
    return BUTTON_COLORS.get(key, 'primary')

def load_button_colors():
    for key in list(BUTTON_COLORS.keys()):
        val = get_setting(f'btn_color_{key}')
        if val and val in ('primary', 'success', 'danger'):
            BUTTON_COLORS[key] = val

load_button_colors()

# ═══════════════════════════════════════════════════════════════
# 📱 القائمة الرئيسية
# ═══════════════════════════════════════════════════════════════

def create_main_menu(user_id):
    """المنيو الرئيسي الجديد"""
    m = types.InlineKeyboardMarkup(row_width=2)

    # الصف 1: رفع + ملفاتي
    m.row(
        create_emoji_btn(language_text(user_id, "menu_upload"), callback="upload",
                        emoji_id=E['upload'], color=get_btn_color('main_upload')),
        create_emoji_btn(language_text(user_id, "menu_files"), callback="my_files",
                        emoji_id=E['my_files'], color=get_btn_color('main_files'))
    )

    # الصف 2: نقاطي + الإحالة
    m.row(
        create_emoji_btn(language_text(user_id, "menu_points"), callback="my_points",
                        emoji_id=E['points'], color=get_btn_color('main_points')),
        create_emoji_btn(language_text(user_id, "menu_referral"), callback="referral",
                        emoji_id=E['gift'], color=get_btn_color('main_referral'))
    )

    # الصف 3: شراء نقاط + السرعة
    m.row(
        create_emoji_btn(language_text(user_id, "menu_buy_points"), callback="buy_points",
                        emoji_id=E['buy_points'], color=get_btn_color('main_buy_points')),
        create_emoji_btn(language_text(user_id, "menu_speed"), callback="speed",
                        emoji_id=E['speed'], color=get_btn_color('main_speed'))
    )

    # الصف 4: إحصائياتي + الإعدادات (فوق DEV وقناة المطور)
    m.row(
        create_emoji_btn(language_text(user_id, "menu_stats"), callback="stats",
                        emoji_id=E['stats'], color=get_btn_color('main_stats')),
        create_emoji_btn(language_text(user_id, "menu_settings"), callback="settings",
                        emoji_id=E['settings'], color=get_btn_color('main_settings'))
    )

    m.add(create_emoji_btn(language_text(user_id, "menu_change_language"),
                           callback="change_language",
                           emoji_id=E['language'], color=get_btn_color('main_settings')))

    # ── الهدية اليومية + استخدام كود ──
    _lang = get_user_language(user_id) or 'ar'
    m.row(
        create_emoji_btn(_FT['btn_daily'].get(_lang) or _FT['btn_daily']['en'], callback="daily_gift",
                        emoji_id=E['gift'], color=get_btn_color('main_daily')),
        create_emoji_btn(_FT['btn_redeem'].get(_lang) or _FT['btn_redeem']['en'], callback="redeem_code",
                        emoji_id=E['points'], color=get_btn_color('main_redeem'))
    )

    # ── صف المطور وقناته ──
    m.row(
        create_emoji_btn(DEVELOPER_BTN_TEXT,
                        url=f"https://t.me/{DEVELOPER_USERNAME.lstrip('@')}",
                        emoji_id=E['dev'], color=get_btn_color('main_dev')),
        create_emoji_btn(language_text(user_id, "menu_developer_channel"),
                        url=UPDATE_CHANNEL,
                        emoji_id=E['dev_channel'], color=get_btn_color('main_channel'))
    )

    # لو أدمن
    if is_admin(user_id):
        m.row(
            create_emoji_btn(language_text(user_id, "menu_protection"), callback="protection_panel",
                            emoji_id=E['shield'], color=get_btn_color('main_protection')),
            create_emoji_btn(language_text(user_id, "menu_admin"), callback="admin_panel",
                            emoji_id=E['settings'], color=get_btn_color('main_admin'))
        )

    return m

# ═══════════════════════════════════════════════════════════════
# 📥 رسالة رفع الملفات (اختيار الباكدج)
# ═══════════════════════════════════════════════════════════════

def create_upload_menu(user_id):
    """منيو اختيار باكدج الرفع"""
    m = types.InlineKeyboardMarkup(row_width=1)

    user_points = get_points(user_id)
    packages = get_upload_packages(active_only=True)

    if not packages:
        m.add(create_emoji_btn("مفيش باكدجات دلوقتي",
                              callback="dummy",
                              emoji_id=E['warning'], color='danger'))
    else:
        # عرض كل باكدج مع سعره
        for pkg in packages:
            can_afford = user_points >= pkg['points']
            pkg_text = f"{pkg['name']} — {pkg['points']} نقطة"
            m.add(create_emoji_btn(
                pkg_text,
                callback=f"buy_upload_{pkg['id']}",
                emoji_id=E['clock'] if can_afford else E['lock'],
                color='success' if can_afford else 'danger'
            ))

    m.add(create_emoji_btn("شراء نقاط", callback="buy_points",
                          emoji_id=E['buy_points'], color=get_btn_color('main_buy_points')))
    m.add(create_emoji_btn("رجوع", callback="back_main",
                          emoji_id=E['arrow'], color=get_btn_color('back')))
    return m

def show_upload_menu(user_id, chat_id, message_id=None):
    """عرض منيو الرفع"""
    user_points = get_points(user_id)
    sub, active_sub = has_upload_quota(user_id)

    # الأدمن مش محتاج اشتراك
    if is_admin(user_id) and not sub:
        text = (
            f"<blockquote>{e('rocket','📤')} <b>رفع ملف</b></blockquote>\n\n"
            f"<blockquote>{e('crown','👑')} إنت أدمن، مش محتاج اشتراك.\n"
            f"{e('bulb','💡')} ابعت الملف (.py أو .js أو .php أو .zip) دلوقتي على طول</blockquote>"
        )
        m = types.InlineKeyboardMarkup()
        m.add(create_emoji_btn("رجوع", callback="back_main",
                              emoji_id=E['arrow'], color=get_btn_color('back')))
        if message_id:
            edit_message(chat_id, message_id, text, reply_markup=m)
        else:
            bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')
        return

    if sub:
        expires = datetime.fromisoformat(active_sub['expires_at'])
        remaining = expires - datetime.now()
        days = remaining.days
        hours = remaining.seconds // 3600
        text = (
            f"<blockquote>{e('rocket','📤')} <b>رفع ملف</b></blockquote>\n\n"
            f"<blockquote>"
            f"{e('check','✅')} <b>عندك اشتراك رفع شغال</b>\n"
            f"<b>الباقي:</b> {days} يوم و {hours} ساعة\n"
            f"<b>بينتهي:</b> {expires.strftime('%Y-%m-%d %H:%M')}"
            f"</blockquote>\n\n"
            f"<blockquote>{e('bulb','💡')} ابعت الملف دلوقتي على طول</blockquote>"
        )
        m = types.InlineKeyboardMarkup()
        m.add(create_emoji_btn("رجوع", callback="back_main",
                              emoji_id=E['arrow'], color=get_btn_color('back')))

        if message_id:
            edit_message(chat_id, message_id, text, reply_markup=m)
        else:
            bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')
        return

    # مفيش اشتراك نشط — يعرض الباكدجات
    text = (
        f"<blockquote>{e('rocket','📤')} <b>رفع ملف جديد</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>نقاطك:</b> {user_points} {e('star','⭐')}"
        f"</blockquote>\n\n"
        f"<blockquote>اختار مدة الاشتراك:</blockquote>"
    )

    m = create_upload_menu(user_id)

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=m)
    else:
        bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')

# ═══════════════════════════════════════════════════════════════
# 🛒 منيو شراء النقاط (باكدجات النجوم)
# ═══════════════════════════════════════════════════════════════

def create_buy_points_menu(user_id):
    """منيو شراء النقاط"""
    m = types.InlineKeyboardMarkup(row_width=1)
    packages = get_star_packages(active_only=True)

    if not packages:
        m.add(create_emoji_btn("مفيش باكدجات دلوقتي",
                              callback="dummy",
                              emoji_id=E['warning'], color='danger'))
    else:
        for pkg in packages:
            pkg_text = f"{pkg['name']} — {pkg['points']} نقطة بـ {pkg['stars']} ⭐"
            m.add(create_emoji_btn(
                pkg_text,
                callback=f"pay_star_{pkg['id']}",
                emoji_id=E['cart'],
                color=get_btn_color('buy_pkg')
            ))

    m.add(create_emoji_btn("رجوع", callback="back_main",
                          emoji_id=E['arrow'], color=get_btn_color('back')))
    return m

def show_buy_points(user_id, chat_id, message_id=None):
    """عرض منيو الشراء"""
    user_points = get_points(user_id)

    text = (
        f"<blockquote>{e('cart','🛒')} <b>شراء نقاط</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>نقاطك الحالية:</b> {user_points} {e('star','⭐')}"
        f"</blockquote>\n\n"
        f"<blockquote>{e('bulb','💡')} <b>مميزات النقاط:</b></blockquote>\n"
        f"<blockquote>"
        f"• شراء اشتراك رفع ملفات\n"
        f"• فتح مميزات زيادة\n"
        f"• دعم البوت"
        f"</blockquote>\n\n"
        f"<blockquote>اختار باكدج:</blockquote>"
    )

    m = create_buy_points_menu(user_id)

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=m)
    else:
        bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')

# ═══════════════════════════════════════════════════════════════
# 📋 قوائم أخرى (نقاطي، إحالة، سرعة، إحصائيات)
# ═══════════════════════════════════════════════════════════════

def show_points(user_id, chat_id, message_id=None):
    """عرض النقاط"""
    user = get_user(user_id)
    points = user.get('points', 0) if user else 0
    warnings = user.get('warn_count', 0) if user else 0
    trust = user.get('trust_score', 50) if user else 50

    # اشتراك الرفع
    sub, active_sub = has_upload_quota(user_id)
    if sub:
        expires = datetime.fromisoformat(active_sub['expires_at'])
        sub_line = f"<b>اشتراك الرفع:</b> بينتهي {expires.strftime('%Y-%m-%d')}"
    else:
        sub_line = "<b>اشتراك الرفع:</b> مفيش"

    text = (
        f"<blockquote>{e('star','⭐')} <b>نقاطك</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>النقاط:</b> {points} {e('star','⭐')}\n"
        f"{sub_line}\n"
        f"<b>التحذيرات:</b> {warnings}/{MAX_WARNINGS}\n"
        f"<b>الثقة:</b> {trust}/100"
        f"</blockquote>\n\n"
        f"<blockquote>{e('bulb','💡')} <b>طرق تجيب بيها نقاط:</b></blockquote>\n"
        f"<blockquote>"
        f"• شراء نقاط بالنجوم {e('cart','🛒')}\n"
        f"• ادعو صاحبك (+1 نقطة)"
        f"</blockquote>"
    )

    m = types.InlineKeyboardMarkup(row_width=1)
    m.add(create_emoji_btn("شراء نقاط", callback="buy_points",
                          emoji_id=E['buy_points'], color=get_btn_color('main_buy_points')))
    m.add(create_emoji_btn("رجوع", callback="back_main",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=m)
    else:
        bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')

def show_referral(user_id, chat_id, message_id=None):
    """عرض الإحالة"""
    me = bot.get_me()
    link = f"https://t.me/{me.username}?start=ref_{user_id}"

    referrals = db_query(
        "SELECT referred_id FROM referrals WHERE referrer_id=?",
        (user_id,)
    )

    user = get_user(user_id)
    points = user.get('points', 0) if user else 0

    text = (
        f"<blockquote>{e('people','👥')} <b>نظام الإحالة</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>عدد الإحالات:</b> {len(referrals)}\n"
        f"<b>نقاطك:</b> {points} {e('star','⭐')}"
        f"</blockquote>\n\n"
        f"<blockquote>{e('link','🔗')} <b>رابطك:</b></blockquote>\n"
        f"<blockquote><code>{link}</code></blockquote>\n\n"
        f"<blockquote>{e('trophy','🎉')} أي حد يدخل من رابطك = +1 نقطة</blockquote>"
    )

    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn("نسخ الرابط", callback="copy_ref",
                          emoji_id=E['link'], color='primary'))
    m.add(create_emoji_btn("رجوع", callback="back_main",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=m)
    else:
        bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')

def show_speed(user_id, chat_id, message_id=None):
    """عرض السرعة"""
    start = time.time()
    try:
        bot.send_chat_action(chat_id, 'typing')
    except:
        pass
    latency = round((time.time() - start) * 1000, 2)

    if latency < 100:
        rating = "🔥 جامدة"
    elif latency < 300:
        rating = "✨ كويسة"
    else:
        rating = "⚠️ بطيئة"

    text = (
        f"<blockquote>{e('fire','⚡')} <b>سرعة البوت</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>الاستجابة:</b> {latency} ms\n"
        f"<b>التقييم:</b> {rating}\n"
        f"<b>الحالة:</b> {'🔒 مقفول' if bot_locked else '🔓 مفتوح'}"
        f"</blockquote>"
    )

    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn("رجوع", callback="back_main",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=m)
    else:
        bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')

def show_stats(user_id, chat_id, message_id=None):
    """إحصائيات المستخدم نفسه بس"""
    user = get_user(user_id) or {}
    points = user.get('points', 0) or 0
    warns = user.get('warn_count', 0) or 0
    joined = (user.get('joined_at') or '')[:10] or '—'

    files_count = get_user_file_count(user_id)
    prefix = f"{user_id}_"
    running = len([k for k, v in list(bot_scripts.items())
                   if k.startswith(prefix) and (v.get('process') or v.get('docker'))])

    refs = db_query("SELECT COUNT(*) AS c, COALESCE(SUM(points),0) AS p FROM referrals WHERE referrer_id=?",
                    (user_id,), "one") or {}
    pays = db_query("SELECT COUNT(*) AS c, COALESCE(SUM(stars),0) AS s, COALESCE(SUM(points),0) AS p "
                    "FROM star_payments WHERE user_id=? AND status='paid'",
                    (user_id,), "one") or {}
    pending = db_query("SELECT COUNT(*) FROM review_queue WHERE user_id=? AND status='pending'",
                       (user_id,), "val") or 0

    sub, active_sub = has_upload_quota(user_id)
    if sub:
        expires = datetime.fromisoformat(active_sub['expires_at'])
        left = expires - datetime.now()
        sub_line = f"{left.days} يوم و {left.seconds // 3600} ساعة فاضلين"
    else:
        sub_line = "مفيش"

    text = (
        f"<blockquote>{e('chart','📊')} <b>إحصائياتك</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>النقاط:</b> {points} {e('star','⭐')}\n"
        f"<b>اشتراك الرفع:</b> {sub_line}\n"
        f"<b>تاريخ انضمامك:</b> {joined}\n"
        f"<b>التحذيرات:</b> {warns}/{MAX_WARNINGS}"
        f"</blockquote>\n\n"
        f"<blockquote>"
        f"<b>ملفاتك:</b> {files_count}\n"
        f"<b>الشغالة دلوقتي:</b> {running}\n"
        f"<b>مستنية مراجعة:</b> {pending}"
        f"</blockquote>\n\n"
        f"<blockquote>"
        f"<b>الإحالات بتاعتك:</b> {refs.get('c', 0)} (+{refs.get('p', 0)} نقطة)\n"
        f"<b>عمليات الشراء:</b> {pays.get('c', 0)} ({pays.get('s', 0)} نجمة = {pays.get('p', 0)} نقطة)"
        f"</blockquote>"
    )

    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn("رجوع", callback="back_main",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=m)
    else:
        bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')

# ═══════════════════════════════════════════════════════════════
# 🎯 نهاية Part 5
# ═══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════
# 🚀 /start
# ═══════════════════════════════════════════════════════════════

def _cleanup_onboarding_locked(now):
    global onboarding_cleanup_at
    if now < onboarding_cleanup_at:
        return

    expired_ids = [
        user_id
        for user_id, session in onboarding_sessions.items()
        if now - session["created_at"] >= CAPTCHA_SESSION_TTL
    ]
    for user_id in expired_ids:
        onboarding_sessions.pop(user_id, None)
        captcha_challenges.pop(user_id, None)
        captcha_cooldowns.pop(user_id, None)

    stale_start_ids = [
        user_id
        for user_id, last_start in start_command_times.items()
        if now - last_start >= 120
    ]
    for user_id in stale_start_ids:
        start_command_times.pop(user_id, None)

    onboarding_cleanup_at = now + 60

@bot.message_handler(commands=['start', 'help'])
def cmd_start(message):
    user_id = message.from_user.id
    username = message.from_user.username or "بدون"
    first_name = message.from_user.first_name or "مستخدم"
    now = time.monotonic()

    # استخراج الإحالة
    referred_by = None
    parts = message.text.split()
    if len(parts) > 1 and parts[1].startswith('ref_'):
        try:
            referred_by = int(parts[1][4:])
            if referred_by == user_id:
                referred_by = None
        except:
            pass

    existing_user = get_user(user_id)
    if existing_user and (
        is_banned(user_id) or (bot_locked and not is_admin(user_id))
    ):
        continue_start_flow(user_id, message.chat.id, first_name)
        return

    if existing_user and existing_user.get("captcha_verified", 1):
        with CAPTCHA_LOCK:
            if now - start_command_times.get(user_id, 0) < START_COMMAND_COOLDOWN_SECONDS:
                return
            start_command_times[user_id] = now
        # لا نغيّر بيانات الإحالة عند إعادة /start من مستخدم حالي.
        add_user(user_id, username, first_name)
        continue_start_flow(user_id, message.chat.id, first_name)
        return

    expired_challenge = None
    created_new_session = False
    with CAPTCHA_LOCK:
        _cleanup_onboarding_locked(now)
        pending = onboarding_sessions.get(user_id)
        if pending and now - pending["created_at"] >= CAPTCHA_SESSION_TTL:
            onboarding_sessions.pop(user_id, None)
            expired_challenge = captcha_challenges.pop(user_id, None)
            captcha_cooldowns.pop(user_id, None)
            pending = None

        if not pending:
            while onboarding_start_times and now - onboarding_start_times[0] >= 60:
                onboarding_start_times.popleft()
            if len(onboarding_start_times) >= MAX_NEW_ONBOARDINGS_PER_MINUTE:
                return
            onboarding_start_times.append(now)
            pending = {
                "created_at": now,
                "chat_id": message.chat.id,
                "username": username,
                "first_name": first_name,
                "referred_by": None if existing_user else referred_by,
                "language": None,
            }
            onboarding_sessions[user_id] = pending
            created_new_session = True

    if expired_challenge:
        try:
            bot.delete_message(expired_challenge["chat_id"], expired_challenge["message_id"])
        except Exception:
            pass

    if not created_new_session:
        challenge = captcha_challenges.get(user_id)
        cooldown_until = captcha_cooldowns.get(user_id, 0)
        if (
            pending.get("language")
            and (not challenge or now >= challenge["expires_at"])
            and now >= cooldown_until
        ):
            show_math_captcha(user_id, pending)
        # Keep repeated /start calls from creating more onboarding messages.
        return

    show_language_selection(
        user_id,
        message.chat.id,
        pending_new_user=True,
    )

def continue_start_flow(user_id, chat_id, first_name):
    if is_banned(user_id):
        bot.send_message(
            chat_id,
            f"<blockquote>{e('lock','🚫')} <b>{language_text(user_id, 'banned')}</b>\n"
            f"{language_text(user_id, 'contact_developer')} {DEVELOPER_USERNAME}</blockquote>",
            parse_mode="HTML",
        )
        return

    if bot_locked and not is_admin(user_id):
        bot.send_message(
            chat_id,
            f"<blockquote>{e('lock','🔒')} <b>{language_text(user_id, 'bot_locked')}</b></blockquote>",
            parse_mode="HTML",
        )
        return

    if get_user_language(user_id) is None:
        show_language_selection(user_id, chat_id)
        return

    ok, missing = check_subscription(user_id)
    if not ok:
        show_subscription_msg(user_id, chat_id, missing)
        return
    welcome(user_id, chat_id, first_name)

def notify_new_user(user_id, username, first_name, referred_by):
    try:
        notify_admin(
            f"<blockquote>{e('fire','🎉')} <b>مستخدم جديد!</b></blockquote>\n\n"
            f"<blockquote>"
            f"<b>الاسم:</b> {first_name}\n"
            f"<b>اليوزر:</b> @{username}\n"
            f"<b>الآيدي:</b> <code>{user_id}</code>"
            f"</blockquote>"
        )
    except Exception:
        pass

    if referred_by and get_user(referred_by):
        try:
            safe_send(
                referred_by,
                f"<blockquote>{e('trophy','🎉')} <b>إحالة جديدة!</b>\n+1 نقطة</blockquote>",
            )
        except Exception:
            pass

WELCOME_TEMPLATES = [

"""╭─────────────〔 𝐆𝐑𝐎𝐔𝐏 𝐕𝐏𝐒 〕─────────────╮
│                                                   │
│     ┌──────────────┐       ┌────────────────┐      
│     │  ◉ 𝐇𝐎𝐒𝐓𝐈𝐍𝐆  │  ───  │  ◉     𝐃𝐄𝐏𝐋𝐎𝐘𝐌𝐄𝐍𝐓     │
│     └──────┬───────┘       └────────────────┘      
│            │                                      
│       𖤐 @USERNAME                               
│            │                                      
│     ├─ ◈ 𝐏𝐘𝐓𝐇𝐎𝐍 / 𝐍𝐎𝐃𝐄.𝐉𝐒 / 𝐏𝐇𝐏                
│     ├─ ◈ 𝐙𝐈𝐏 𝐏𝐑𝐎𝐉𝐄𝐂𝐓𝐒 & 𝐒𝐈𝐍𝐆𝐋𝐄 𝐅𝐈𝐋𝐄𝐒          
│     ├─ ◈ 𝐂𝐎𝐍𝐒𝐎𝐋𝐄 • 𝐋𝐎𝐆𝐒 • 𝐅𝐈𝐋𝐄𝐒               
│     └─ ◈ 𝐔𝐏𝐓𝐈𝐌𝐄 𝟐𝟒/𝟕                             
│                                                   
╰━━━━━━━━━━━━━━━━〔 ⚡ 〕━━━━━━━━━━━━━━━━╯""",
]

# عداد الدوران لكل مستخدم (كل مرة الرسالة تتبعت تتغير للتالية)
_welcome_counter = {}

def welcome(user_id, chat_id, first_name):
    """رسالة الترحيب (3 أشكال بتتبدّل في كل مرة، وكل واحدة جوه اقتباس)"""
    import html as _html

    # اسم المستخدم كرابط (لما يتداس عليه يفتح بروفايل المستخدم)
    name = _html.escape(first_name or "مستخدم")
    shown = f'<a href="tg://user?id={user_id}">{name}</a>'

    idx = _welcome_counter.get(user_id, 0) % len(WELCOME_TEMPLATES)
    _welcome_counter[user_id] = idx + 1

    # نهرّب & و < و > (القالب الأول فيه &) وبعدين نحط اليوزر
    body = _html.escape(WELCOME_TEMPLATES[idx], quote=False)

    # إيموجيات مميزة (⚡ 🖥 🚀) - بترجع للعادي لو الـ ID مش شغال
    _w = {'⚡': 'w_bolt', '🖥': 'w_screen', '🚀': 'w_rocket'}
    body = re.sub(r'(⚡|🖥|🚀)️?',
                  lambda mt: e(_w[mt.group(1)], mt.group(1)), body)

    body = body.replace("@USERNAME", shown)
    greeting = language_text(user_id, "welcome_title", name=shown)
    hint = language_text(user_id, "welcome_hint")
    text = (
        f"<blockquote>{e('gem','💎')} {e('language','🌐')} "
        f"<b>{greeting}</b>\n{hint}</blockquote>\n\n"
        f"<blockquote>{body}</blockquote>"
    )

    send_with_photo(chat_id, text, reply_markup=create_main_menu(user_id))

def show_language_selection(
    user_id,
    chat_id,
    message_id=None,
    allow_back=False,
    pending_new_user=False,
):
    """عرض اختيار اللغة لأول دخول أو عند طلب تغييرها."""
    current_language = get_user_language(user_id)
    prompt = language_text(user_id, "choose_language")
    text = f"<blockquote>{e('language', '🌐')} <b>{prompt}</b></blockquote>"

    markup = types.InlineKeyboardMarkup(row_width=2)
    buttons = []
    for code, label in LANGUAGE_OPTIONS:
        selected = code == current_language
        button_label = f"✅ {label}" if selected else label
        buttons.append(create_emoji_btn(
            button_label,
            callback=f"new_lang_{code}" if pending_new_user else f"lang_set_{code}",
            color="success" if selected else "primary",
        ))
    markup.add(*buttons)

    if allow_back:
        markup.add(create_emoji_btn(
            language_text(user_id, "back_to_bot"),
            callback="language_back_main",
            emoji_id=E["arrow"],
            color=get_btn_color("back"),
        ))

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=markup)
    else:
        bot.send_message(chat_id, text, reply_markup=markup, parse_mode="HTML")

def show_math_captcha(user_id, pending):
    now = time.monotonic()
    left = secrets.randbelow(9) + 1
    right = secrets.randbelow(9) + 1
    if secrets.randbelow(2):
        operator = "+"
        answer = left + right
    else:
        operator = "−"
        if right > left:
            left, right = right, left
        answer = left - right

    options = {answer}
    while len(options) < 3:
        options.add(secrets.randbelow(19))
    option_list = list(options)
    secrets.SystemRandom().shuffle(option_list)

    language = pending.get("language") or "ar"
    text = language_text_for(
        language,
        "captcha_question",
        left=left,
        operator=operator,
        right=right,
    )
    challenge_id = uuid.uuid4().hex[:12]
    markup = types.InlineKeyboardMarkup(row_width=3)
    markup.add(*[
        create_emoji_btn(
            str(option),
            callback=f"human:{challenge_id}:{option}",
            color=get_btn_color('captcha_option'),
        )
        for option in option_list
    ])

    challenge = {
        "challenge_id": challenge_id,
        "answer": answer,
        "attempts": 0,
        "expires_at": now + CAPTCHA_CHALLENGE_TTL,
        "chat_id": pending["chat_id"],
        "message_id": None,
        "processing": False,
    }
    with CAPTCHA_LOCK:
        while captcha_send_times and now - captcha_send_times[0] >= 60:
            captcha_send_times.popleft()
        if len(captcha_send_times) >= MAX_CAPTCHA_CHALLENGES_PER_MINUTE:
            return False
        if now < captcha_cooldowns.get(user_id, 0):
            return False
        previous = captcha_challenges.get(user_id)
        if previous and now < previous["expires_at"]:
            return False
        captcha_send_times.append(now)
        captcha_challenges[user_id] = challenge

    if previous:
        try:
            bot.delete_message(previous["chat_id"], previous["message_id"])
        except Exception:
            pass

    try:
        sent = bot.send_message(
            pending["chat_id"],
            text,
            reply_markup=markup,
        )
    except Exception:
        with CAPTCHA_LOCK:
            current = captcha_challenges.get(user_id)
            if current and current["challenge_id"] == challenge_id:
                captcha_challenges.pop(user_id, None)
        raise

    with CAPTCHA_LOCK:
        current = captcha_challenges.get(user_id)
        if current and current["challenge_id"] == challenge_id:
            current["message_id"] = sent.message_id
    return True

def continue_after_language_choice(user_id, chat_id, first_name, message_id=None):
    if message_id:
        try:
            bot.delete_message(chat_id, message_id)
        except Exception:
            pass

    ok, missing = check_subscription(user_id)
    if not ok:
        show_subscription_msg(user_id, chat_id, missing)
        return
    welcome(user_id, chat_id, first_name)

# ═══════════════════════════════════════════════════════════════
# 🎯 معالجات الأزرار الرئيسية
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data == "change_language")
def cb_change_language(call):
    show_language_selection(
        call.from_user.id,
        call.message.chat.id,
        call.message.id,
        allow_back=True,
    )
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("new_lang_"))
def cb_new_user_language(call):
    user_id = call.from_user.id
    language = call.data[len("new_lang_"):]
    pending = onboarding_sessions.get(user_id)
    now = time.monotonic()

    if language not in LANGUAGE_TEXT or not pending:
        bot.answer_callback_query(
            call.id,
            language_text_for("ar", "captcha_session_expired"),
            show_alert=True,
        )
        return
    if now - pending["created_at"] >= CAPTCHA_SESSION_TTL:
        onboarding_sessions.pop(user_id, None)
        bot.answer_callback_query(
            call.id,
            language_text_for(language, "captcha_session_expired"),
            show_alert=True,
        )
        return
    if user_id in captcha_challenges:
        bot.answer_callback_query(
            call.id,
            language_text_for(language, "captcha_started"),
            show_alert=True,
        )
        return
    if now < captcha_cooldowns.get(user_id, 0):
        seconds = max(1, int(captcha_cooldowns[user_id] - now))
        bot.answer_callback_query(
            call.id,
            language_text_for(language, "captcha_wait", seconds=seconds),
            show_alert=True,
        )
        return

    pending["language"] = language
    pending["chat_id"] = call.message.chat.id
    if show_math_captcha(user_id, pending):
        bot.answer_callback_query(
            call.id,
            language_text_for(language, "captcha_started"),
        )
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
    else:
        bot.answer_callback_query(
            call.id,
            language_text_for(language, "captcha_throttled"),
            show_alert=True,
        )

@bot.callback_query_handler(func=lambda c: c.data.startswith("human:"))
def cb_human_captcha(call):
    user_id = call.from_user.id
    try:
        _, challenge_id, raw_answer = call.data.split(":", 2)
        submitted_answer = int(raw_answer)
    except (ValueError, TypeError):
        bot.answer_callback_query(call.id, "Invalid answer button", show_alert=True)
        return

    now = time.monotonic()
    pending = onboarding_sessions.get(user_id)
    language = pending.get("language", "ar") if pending else "ar"
    failure_text = None
    ignore_callback = False
    correct = False
    remaining = None
    with CAPTCHA_LOCK:
        challenge = captcha_challenges.get(user_id)
        if not pending or not challenge or challenge["challenge_id"] != challenge_id:
            failure_text = language_text_for(language, "captcha_expired")
        elif now - pending["created_at"] >= CAPTCHA_SESSION_TTL:
            onboarding_sessions.pop(user_id, None)
            captcha_challenges.pop(user_id, None)
            failure_text = language_text_for(language, "captcha_session_expired")
        elif now >= challenge["expires_at"]:
            captcha_challenges.pop(user_id, None)
            failure_text = language_text_for(language, "captcha_expired")
        elif challenge["processing"]:
            ignore_callback = True
        elif submitted_answer == challenge["answer"]:
            challenge["processing"] = True
            correct = True
        else:
            challenge["attempts"] += 1
            remaining = CAPTCHA_MAX_ATTEMPTS - challenge["attempts"]
            if remaining <= 0:
                captcha_challenges.pop(user_id, None)
                captcha_cooldowns[user_id] = now + CAPTCHA_COOLDOWN_SECONDS
            correct = False

    if failure_text:
        bot.answer_callback_query(call.id, failure_text, show_alert=True)
        return
    if ignore_callback:
        bot.answer_callback_query(call.id)
        return

    if not correct:
        if remaining <= 0:
            seconds = CAPTCHA_COOLDOWN_SECONDS
            bot.answer_callback_query(
                call.id,
                language_text_for(language, "captcha_wait", seconds=seconds),
                show_alert=True,
            )
            try:
                bot.edit_message_text(
                    language_text_for(language, "captcha_wait", seconds=seconds),
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=types.InlineKeyboardMarkup(),
                )
            except Exception:
                pass
        else:
            bot.answer_callback_query(
                call.id,
                language_text_for(language, "captcha_wrong", remaining=remaining),
                show_alert=True,
            )
        return

    try:
        is_new = add_user(
            user_id,
            pending["username"],
            pending["first_name"],
            pending["referred_by"],
        )
        if not set_user_language(user_id, language):
            raise ValueError("Unsupported onboarding language")
        db_execute(
            "UPDATE users SET captcha_verified=1 WHERE user_id=?",
            (user_id,),
        )
    except Exception:
        logger.exception("Failed to finish captcha onboarding for user %s", user_id)
        with CAPTCHA_LOCK:
            current = captcha_challenges.get(user_id)
            if current and current["challenge_id"] == challenge_id:
                current["processing"] = False
        bot.answer_callback_query(
            call.id,
            language_text_for(language, "generic_error"),
            show_alert=True,
        )
        return

    with CAPTCHA_LOCK:
        captcha_challenges.pop(user_id, None)
        captcha_cooldowns.pop(user_id, None)
        onboarding_sessions.pop(user_id, None)
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    bot.answer_callback_query(
        call.id,
        language_text_for(language, "captcha_verified"),
    )
    if is_new:
        notify_new_user(
            user_id,
            pending["username"],
            pending["first_name"],
            pending["referred_by"],
        )
    continue_start_flow(user_id, pending["chat_id"], pending["first_name"])

@bot.callback_query_handler(func=lambda c: c.data.startswith("lang_set_"))
def cb_set_language(call):
    user_id = call.from_user.id
    language = call.data[len("lang_set_"):]
    if not set_user_language(user_id, language):
        bot.answer_callback_query(call.id, "Unsupported language", show_alert=True)
        return

    bot.answer_callback_query(call.id, language_text(user_id, "language_saved"))
    continue_after_language_choice(
        user_id,
        call.message.chat.id,
        call.from_user.first_name or "مستخدم",
        call.message.id,
    )

@bot.callback_query_handler(func=lambda c: c.data == "language_back_main")
def cb_language_back_main(call):
    bot.answer_callback_query(call.id)
    continue_after_language_choice(
        call.from_user.id,
        call.message.chat.id,
        call.from_user.first_name or "مستخدم",
        call.message.id,
    )

@bot.callback_query_handler(func=lambda c: c.data == "back_main")
def cb_back_main(call):
    """الرجوع للقائمة الرئيسية = delete + send (بالصورة)"""
    user_id = call.from_user.id
    user_states.pop(user_id, None)
    user_sessions.pop(user_id, None)

    # حذف الرسالة الحالية
    try:
        bot.delete_message(call.message.chat.id, call.message.id)
    except:
        pass

    # إرسال رسالة ترحيب جديدة كاملة
    welcome(user_id, call.message.chat.id, call.from_user.first_name or "مستخدم")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "dummy")
def cb_dummy(call):
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "upload")
def cb_upload(call):
    """زرار رفع ملف"""
    if bot_locked and not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "🔒 البوت مقفول", show_alert=True)
        return

    show_upload_menu(call.from_user.id, call.message.chat.id, call.message.id)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "my_files")
def cb_my_files(call):
    show_my_files(call.from_user.id, call.message.chat.id, call.message.id)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "my_points")
def cb_points(call):
    show_points(call.from_user.id, call.message.chat.id, call.message.id)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "referral")
def cb_referral(call):
    show_referral(call.from_user.id, call.message.chat.id, call.message.id)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "stats")
def cb_stats(call):
    show_stats(call.from_user.id, call.message.chat.id, call.message.id)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "speed")
def cb_speed(call):
    show_speed(call.from_user.id, call.message.chat.id, call.message.id)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "buy_points")
def cb_buy_points(call):
    """شراء نقاط"""
    show_buy_points(call.from_user.id, call.message.chat.id, call.message.id)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "copy_ref")
def cb_copy_ref(call):
    me = bot.get_me()
    link = f"https://t.me/{me.username}?start=ref_{call.from_user.id}"
    bot.answer_callback_query(call.id, f"الرابط:\n{link}", show_alert=True)

# ═══════════════════════════════════════════════════════════════
# 💳 شراء اشتراك الرفع (نقاط)
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data.startswith("buy_upload_"))
def cb_buy_upload(call):
    """شراء باكدج رفع"""
    user_id = call.from_user.id
    try:
        pkg_id = int(call.data.replace("buy_upload_", ""))
    except:
        bot.answer_callback_query(call.id, "❌ حصل غلط")
        return

    pkg = get_upload_package(pkg_id)
    if not pkg or not pkg['is_active']:
        bot.answer_callback_query(call.id, "❌ الباكدج ده مش متاح", show_alert=True)
        return

    user_points = get_points(user_id)
    if user_points < pkg['points']:
        bot.answer_callback_query(call.id,
            f"❌ نقاطك مش كفاية ({user_points}/{pkg['points']})",
            show_alert=True)
        return

    # خصم
    if not deduct_points(user_id, pkg['points'], f"شراء اشتراك رفع #{pkg_id}"):
        bot.answer_callback_query(call.id, "❌ معرفناش نخصم النقاط", show_alert=True)
        return

    # إنشاء اشتراك
    sub_id, expires = create_upload_sub(user_id, pkg_id, pkg['days'])

    log_activity(user_id, "buy_upload", f"pkg={pkg_id} days={pkg['days']} points={pkg['points']}")

    # رسالة تأكيد
    text = (
        f"<blockquote>{e('check','✅')} <b>الاشتراك اتشترى</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>الباكدج:</b> {pkg['name']}\n"
        f"<b>المدة:</b> {pkg['days']} يوم\n"
        f"<b>السعر:</b> {pkg['points']} نقطة\n"
        f"<b>بينتهي:</b> {expires.strftime('%Y-%m-%d %H:%M')}\n"
        f"<b>نقاطك دلوقتي:</b> {get_points(user_id)} {e('star','⭐')}"
        f"</blockquote>\n\n"
        f"<blockquote>{e('bulb','💡')} ابعت الملف دلوقتي عشان يشتغل</blockquote>"
    )

    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn("رجوع للرئيسية", callback="back_main",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id, "✅ تمام، اتشترى!", show_alert=True)

# ═══════════════════════════════════════════════════════════════
# ⭐ Telegram Stars (شراء النقاط)
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data.startswith("pay_star_"))
def cb_pay_star(call):
    """إرسال فاتورة Stars"""
    user_id = call.from_user.id
    try:
        pkg_id = int(call.data.replace("pay_star_", ""))
    except:
        bot.answer_callback_query(call.id, "❌ حصل غلط")
        return

    pkg = get_star_package(pkg_id)
    if not pkg or not pkg['is_active']:
        bot.answer_callback_query(call.id, "❌ الباكدج ده مش متاح", show_alert=True)
        return

    try:
        # إنشاء سجل دفع مبدئي
        charge_id = f"pkg_{pkg_id}_u{user_id}_{int(time.time())}"

        prices = [types.LabeledPrice(label=f"{pkg['points']} نقطة", amount=pkg['stars'])]

        bot.send_invoice(
            chat_id=call.message.chat.id,
            title=pkg['name'],
            description=f"شراء {pkg['points']} نقطة بـ {pkg['stars']} نجمة",
            invoice_payload=f"buy_points_{pkg_id}_{user_id}",
            provider_token="",
            currency="XTR",
            prices=prices,
            start_parameter=f"buy_{pkg_id}"
        )

        # تخزين مؤقت
        create_star_payment(user_id, pkg_id, pkg['points'], pkg['stars'], charge_id)

        bot.answer_callback_query(call.id, "⭐ بنجهّز الدفع...")

    except Exception as ex:
        logger.error(f"خطأ stars: {ex}")
        bot.answer_callback_query(call.id, f"❌ حصل غلط: {str(ex)[:100]}", show_alert=True)

# ═══════════════════════════════════════════════════════════════
# 💳 معالجة الدفع - Pre checkout
# ═══════════════════════════════════════════════════════════════

@bot.pre_checkout_query_handler(func=lambda q: True)
def handle_pre_checkout(pre_checkout_query):
    """الموافقة المبدئية"""
    try:
        payload = pre_checkout_query.invoice_payload
        if not payload.startswith("buy_points_"):
            bot.answer_pre_checkout_query(pre_checkout_query.id, ok=False,
                error_message="❌ طلب مش معروف")
            return

        # تفكيك
        parts = payload.split("_")
        pkg_id = int(parts[2])
        user_id = int(parts[3])

        if not captcha_is_verified(user_id):
            bot.answer_pre_checkout_query(
                pre_checkout_query.id,
                ok=False,
                error_message=language_text_for("ar", "captcha_required"),
            )
            return

        pkg = get_star_package(pkg_id)
        if not pkg or not pkg['is_active']:
            bot.answer_pre_checkout_query(pre_checkout_query.id, ok=False,
                error_message="❌ الباكدج ده مش متاح")
            return

        bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)
    except Exception as ex:
        logger.error(f"pre_checkout: {ex}")
        bot.answer_pre_checkout_query(pre_checkout_query.id, ok=False,
            error_message="❌ حصل غلط")

# ═══════════════════════════════════════════════════════════════
# ✅ معالجة الدفع - Successful payment
# ═══════════════════════════════════════════════════════════════

@bot.message_handler(content_types=['successful_payment'])
def handle_successful_payment(message):
    """تم الدفع بنجاح"""
    try:
        payment = message.successful_payment
        payload = payment.invoice_payload
        charge_id = payment.provider_charge_id
        telegram_charge_id = payment.telegram_payment_charge_id

        logger.info(f"💰 دفع ناجح: {payload} | charge={charge_id}")

        if not payload.startswith("buy_points_"):
            return

        parts = payload.split("_")
        pkg_id = int(parts[2])
        user_id = int(parts[3])
        if not captcha_is_verified(user_id):
            logger.warning("Ignored payment completion before CAPTCHA for user %s", user_id)
            return

        pkg = get_star_package(pkg_id)
        if not pkg:
            bot.send_message(message.chat.id, "❌ الباكدج مش موجود")
            return

        # إضافة النقاط
        add_points(user_id, pkg['points'], f"شراء بالنجوم #{pkg_id}")
        db_execute("""UPDATE star_payments SET status='paid'
                      WHERE id=(SELECT id FROM star_payments
                                WHERE user_id=? AND package_id=? AND status='pending'
                                ORDER BY id DESC LIMIT 1)""", (user_id, pkg_id))

        log_activity(user_id, "star_payment",
                    f"+{pkg['points']} points | {pkg['stars']} stars | {telegram_charge_id}")

        # إشعار المالك
        try:
            notify_admin(
                f"<blockquote>{e('money','💰')} <b>دفعة ناجحة</b></blockquote>\n\n"
                f"<blockquote>"
                f"👤 <code>{user_id}</code>\n"
                f"⭐ {pkg['stars']} نجمة\n"
                f"🪙 +{pkg['points']} نقطة\n"
                f"🧾 <code>{telegram_charge_id}</code>"
                f"</blockquote>"
            )
        except:
            pass

        # رسالة المستخدم
        new_points = get_points(user_id)
        text = (
            f"<blockquote>{e('check','✅')} <b>الشراء تم بنجاح!</b></blockquote>\n\n"
            f"<blockquote>"
            f"<b>الباكدج:</b> {pkg['name']}\n"
            f"<b>النقاط المضافة:</b> +{pkg['points']} {e('star','⭐')}\n"
            f"<b>رصيدك الحالي:</b> {new_points}\n"
            f"<b>رقم العملية:</b> <code>{telegram_charge_id}</code>"
            f"</blockquote>\n\n"
            f"<blockquote>شكراً على دعمك {e('fire','🔥')}</blockquote>"
        )

        m = types.InlineKeyboardMarkup()
        m.add(create_emoji_btn("رجوع للرئيسية", callback="back_main",
                              emoji_id=E['arrow'], color=get_btn_color('back')))

        try:
            bot.send_message(message.chat.id, text, reply_markup=m, parse_mode='HTML')
        except:
            pass

    except Exception as ex:
        logger.error(f"successful_payment: {ex}")

# ═══════════════════════════════════════════════════════════════
# 📋 عرض ملفات المستخدم
# ═══════════════════════════════════════════════════════════════

def show_my_files(user_id, chat_id, message_id=None):
    """عرض ملفات المستخدم"""
    files = user_files.get(user_id, [])

    if not files:
        text = (f"<blockquote>{e('folder','📂')} <b>ملفاتك</b></blockquote>\n\n"
                f"<blockquote>لسه مرفعتش أي ملفات</blockquote>")
        m = types.InlineKeyboardMarkup()
        m.add(create_emoji_btn("رفع ملف", callback="upload",
                              emoji_id=E['upload'], color=get_btn_color('main_upload')))
        m.add(create_emoji_btn("رجوع", callback="back_main",
                              emoji_id=E['arrow'], color=get_btn_color('back')))
    else:
        text = (f"<blockquote>{e('folder','📂')} <b>ملفاتك ({len(files)})</b></blockquote>\n\n"
                f"<blockquote>دوس على الملف عشان تتحكم فيه</blockquote>")

        m = types.InlineKeyboardMarkup(row_width=1)
        for fname, ftype in sorted(files):
            running = is_script_running(user_id, fname)
            paused = running and is_script_paused(user_id, fname)
            status = "⏸" if paused else ("🟢" if running else "🔴")
            m.add(create_emoji_btn(
                f"{status} {fname}",
                callback=f"file_{user_id}_{file_token(fname)}",
                color='primary' if paused else ('success' if running else 'danger')
            ))

        m.add(create_emoji_btn("رفع ملف جديد", callback="upload",
                              emoji_id=E['upload'], color=get_btn_color('main_upload')))
        m.add(create_emoji_btn("رجوع", callback="back_main",
                              emoji_id=E['arrow'], color=get_btn_color('back')))

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=m)
    else:
        try:
            bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')
        except:
            pass

# ═══════════════════════════════════════════════════════════════
# 🎯 نهاية Part 6
# ═══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════
# 📥 استقبال الملفات من المستخدم
# ═══════════════════════════════════════════════════════════════

@bot.message_handler(content_types=['document'])
def handle_document(message):
    """استقبال ملف من المستخدم"""
    user_id = message.from_user.id
    doc = message.document

    if not captcha_is_verified(user_id):
        return

    if user_states.get(user_id) == 'waiting_broadcast' and is_admin(user_id):
        _bc_stage(message)
        return

    # فحص أساسي
    if is_banned(user_id):
        bot.reply_to(message, "🚫 محظور")
        return
    if bot_locked and not is_admin(user_id):
        bot.reply_to(message, "🔒 البوت مقفول")
        return

    # فحص ما إذا كان المستخدم يقوم بتحديث ملف موجود
    state = user_states.get(user_id, "")
    is_update = False
    target_update_fname = None
    if isinstance(state, str) and state.startswith("update_file|"):
        try:
            _, o_id_str, tok = state.split("|", 2)
            target_owner = int(o_id_str)
            if user_id == target_owner or is_admin(user_id):
                target_update_fname = resolve_file_name(target_owner, tok)
                is_update = True
        except Exception:
            pass

    # إذا لم يكن في حالة تحديث صريحة ولكن اسم الملف يطابق ملفاً موجوداً لديه مسبقاً
    if not is_update:
        uploaded_base_name = os.path.basename((doc.file_name or "file").replace("\\", "/")).strip()
        if any(f[0] == uploaded_base_name for f in user_files.get(user_id, [])):
            is_update = True
            target_update_fname = uploaded_base_name

    # فحص الاشتراك النشط (التحديث لملف موجود لا يتطلب اشتراكاً جديداً)
    has_sub, active_sub = has_upload_quota(user_id)
    if not has_sub and not is_admin(user_id) and not is_update:
        bot.reply_to(message,
            f"<blockquote>{e('warning','⚠️')} <b>معندكش اشتراك رفع</b></blockquote>\n\n"
            f"<blockquote>"
            f"دوس على «رفع ملف» واشترك بالنقاط"
            f"</blockquote>",
            parse_mode='HTML')
        return

    # فحص النوع
    file_name = os.path.basename((doc.file_name or "file").replace("\\", "/")).strip()
    if not file_name or file_name.startswith(".") or "\x00" in file_name:
        bot.reply_to(message, "❌ اسم الملف غير صالح")
        return
    ext = os.path.splitext(file_name)[1].lower()
    if ext not in ['.py', '.js', '.php', '.zip']:
        bot.reply_to(message, "❌ ابعت ملف .py أو .js أو .php أو .zip بس")
        return

    # فحص الحجم
    if doc.file_size and doc.file_size > MAX_FILE_SIZE:
        bot.reply_to(message, f"❌ الملف كبير أوي (الحد الأقصى: {format_size(MAX_FILE_SIZE)})")
        return

    # فحص شروط التحديث: دعم الملفات الفردية ومشروعات ZIP معًا.
    if is_update:
        if ext not in ['.py', '.js', '.php', '.zip']:
            user_states.pop(user_id, None)
            bot.reply_to(message,
                f"<blockquote>{e('warning','⚠️')} <b>صيغة الملف غير مدعومة للتحديث</b></blockquote>\n\n"
                f"<blockquote>يمكنك تحديث مشروع ZIP كامل أو ملف فردي بصيغة <code>.py</code> أو <code>.js</code> أو <code>.php</code>.</blockquote>",
                parse_mode='HTML')
            return

        if not is_admin(user_id) and get_points(user_id) < 1:
            user_states.pop(user_id, None)
            bot.reply_to(message,
                f"<blockquote>{e('warning','⚠️')} <b>رصيدك لا يكفي لتحديث الملف</b></blockquote>\n\n"
                f"<blockquote>تكلفة تحديث الملف: 1 نقطة {e('star','⭐')}\n"
                f"رصيدك الحالي: {get_points(user_id)} {e('star','⭐')}</blockquote>",
                parse_mode='HTML')
            return

        if target_update_fname:
            target_ext = os.path.splitext(target_update_fname)[1].lower()
            if target_ext not in ['.py', '.js', '.php', '.zip']:
                user_states.pop(user_id, None)
                bot.reply_to(message,
                    f"<blockquote>{e('warning','⚠️')} <b>عذراً، هذا الملف ليس ملف بوت فردي</b></blockquote>\n\n"
                    f"<blockquote>يمكنك تحديث مشروع ZIP أو ملف بوت فردي (.py, .js, .php).</blockquote>",
                    parse_mode='HTML')
                return
            if ext != target_ext:
                user_states.pop(user_id, None)
                bot.reply_to(message,
                    f"<blockquote>{e('warning','⚠️')} <b>صيغة الملف غير متطابقة</b></blockquote>\n\n"
                    f"<blockquote>الملف المستهدف نوعه <code>{target_ext}</code> بينما الملف المرسل نوعه <code>{ext}</code>.\n"
                    f"يرجى إرسال ملف بنفس الامتداد.</blockquote>",
                    parse_mode='HTML')
                return

    try:
        # الاسم النهائي بعد التحقق من التحديث
        final_file_name = target_update_fname if target_update_fname else file_name
        user_states.pop(user_id, None)

        # تنزيل
        wait_msg = bot.reply_to(message, f"⏳ بنزّل `{final_file_name}`...", parse_mode='Markdown')
        file_info = bot.get_file(doc.file_id)
        content = bot.download_file(file_info.file_path)

        try:
            bot.delete_message(message.chat.id, wait_msg.message_id)
        except:
            pass

        user_folder = get_user_folder(user_id)

        # لو السكربت كان شغال نوقفه مؤقتاً لتطبيق التحديث
        if is_update and is_script_running(user_id, final_file_name):
            try:
                stop_script(user_id, final_file_name)
            except Exception:
                pass

        # ── ZIP ──
        if ext == '.zip':
            file_path = os.path.join(user_folder, final_file_name)
            with open(file_path, 'wb') as f:
                f.write(content)

            # فحص أمني لمحتويات ZIP
            if not is_admin(user_id) and PROTECTION_ENABLED:
                try:
                    with zipfile.ZipFile(file_path, 'r') as z:
                        for zinfo in z.infolist():
                            zname = zinfo.filename
                            if zname.lower().endswith(('.py', '.js', '.php')):
                                try:
                                    zcontent = z.read(zinfo).decode('utf-8', errors='ignore')
                                    with tempfile.NamedTemporaryFile('w', suffix=os.path.splitext(zname)[1], delete=False, encoding='utf-8') as tf:
                                        tf.write(zcontent)
                                        tf_name = tf.name
                                    is_t, act, t_type = scan_file_for_threats(tf_name, user_id)
                                    try:
                                        os.remove(tf_name)
                                    except:
                                        pass
                                    if is_t:
                                        f_hash = compute_hash(file_path)
                                        f_sz = os.path.getsize(file_path)
                                        send_harmful_file_to_admin(user_id, f"{final_file_name} ({zname})", file_path, act, t_type, f_hash, f_sz)
                                        try:
                                            os.remove(file_path)
                                        except:
                                            pass
                                        bot.reply_to(message,
                                            f"<blockquote>{e('warning','⛔')} <b>ملف ضار داخل الأرشيف ZIP واترفض</b>\n"
                                            f"الملف: <code>{zname}</code>\n"
                                            f"السبب: {act[:200]}</blockquote>",
                                            parse_mode='HTML')
                                        warns = add_warning(user_id)
                                        if warns >= MAX_WARNINGS:
                                            bot.send_message(message.chat.id,
                                                f"<blockquote>{e('lock','🚫')} <b>اتحظرت</b> (عدّيت {MAX_WARNINGS} تحذيرات)</blockquote>",
                                                parse_mode='HTML')
                                        else:
                                            bot.send_message(message.chat.id,
                                                f"<blockquote>{e('warning','⚠️')} تحذير {warns}/{MAX_WARNINGS}</blockquote>",
                                                parse_mode='HTML')
                                        quarantine_file(user_id, f"{final_file_name}:{zname}", f_hash, act, 100)
                                        return
                                except Exception:
                                    pass
                except Exception as ex:
                    logger.warning(f"zip check error: {ex}")

            submit_for_review(user_id, final_file_name, 'zip', file_path, active_sub, message, is_update=is_update)
            return

        # ── ملف مفرد ──
        file_path = os.path.join(user_folder, final_file_name)
        with open(file_path, 'wb') as f:
            f.write(content)

        # فحص أمني سريع
        if not is_admin(user_id) and PROTECTION_ENABLED:
            is_threat, activity, threat_type = scan_file_for_threats(file_path, user_id)
            if is_threat:
                file_hash = compute_hash(file_path) if os.path.exists(file_path) else ""
                file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0

                # إرسال الملف الضار للأدمن والمطور قبل الحذف
                send_harmful_file_to_admin(user_id, final_file_name, file_path, activity, threat_type, file_hash, file_size)

                try:
                    os.remove(file_path)
                except:
                    pass

                if threat_type == "encrypted":
                    bot.reply_to(message,
                        f"<blockquote>{e('lock','⛔')} <b>الملف ده مشفّر واترفض</b>\n"
                        f"السبب: {activity[:200]}</blockquote>",
                        parse_mode='HTML')
                else:
                    bot.reply_to(message,
                        f"<blockquote>{e('warning','⛔')} <b>الملف ده ضار واترفض</b>\n"
                        f"السبب: {activity[:200]}</blockquote>",
                        parse_mode='HTML')

                warns = add_warning(user_id)
                if warns >= MAX_WARNINGS:
                    bot.send_message(message.chat.id,
                        f"<blockquote>{e('lock','🚫')} <b>اتحظرت</b> (عدّيت {MAX_WARNINGS} تحذيرات)</blockquote>",
                        parse_mode='HTML')
                else:
                    bot.send_message(message.chat.id,
                        f"<blockquote>{e('warning','⚠️')} تحذير {warns}/{MAX_WARNINGS}</blockquote>",
                        parse_mode='HTML')

                quarantine_file(user_id, final_file_name, file_hash, activity, 100)
                return

        ftype = 'py' if ext == '.py' else ('php' if ext == '.php' else 'js')
        submit_for_review(user_id, final_file_name, ftype, file_path, active_sub, message, is_update=is_update)

    except Exception as ex:
        logger.error(f"خطأ رفع: {ex}")
        bot.reply_to(message, f"❌ حصل غلط: {str(ex)[:200]}")

# ═══════════════════════════════════════════════════════════════
# 🤖 استخراج معلومات البوت وأزرار التحكم بالبوت
# ═══════════════════════════════════════════════════════════════

def extract_bot_info_from_file_or_zip(file_path):
    """
    استخراج توكن البوت وجلب بياناته من تيليجرام
    يرجّع قاموس يحتوي على (id, first_name, username, can_join_groups) أو None
    """
    if not file_path or not os.path.exists(file_path):
        return None

    tokens = []
    try:
        if file_path.lower().endswith('.zip'):
            with zipfile.ZipFile(file_path, 'r') as z:
                for name in z.namelist()[:35]:
                    if name.lower().endswith(('.py', '.php', '.js', '.json', '.env', '.txt', '.cfg', '.ini')):
                        try:
                            content = z.read(name).decode('utf-8', errors='ignore')
                            found = BOT_TOKEN_RE.findall(content)
                            if found:
                                tokens.extend(found)
                                break
                        except Exception:
                            pass
        else:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            tokens = BOT_TOKEN_RE.findall(content)
    except Exception as ex:
        logger.debug(f"extract_bot_info search error: {ex}")

    if not tokens:
        return None

    # استعلام API تيليجرام لجلب معلومات البوت
    for tok in tokens[:3]:
        try:
            url = f"https://api.telegram.org/bot{tok}/getMe"
            resp = requests.get(url, timeout=3.5)
            if resp.status_code == 200:
                data = resp.json()
                if data.get('ok') and data.get('result'):
                    res = data['result']
                    info = {
                        'id': res.get('id'),
                        'first_name': res.get('first_name', 'بوت تليجرام'),
                        'username': res.get('username'),
                        'can_join_groups': res.get('can_join_groups', False),
                        'token': tok
                    }
                    if info.get('id'):
                        _BOT_INFO_CACHE[str(info['id'])] = info
                    return info
        except Exception:
            continue

    return None

def build_bot_action_buttons(bot_info):
    """
    إنشاء زر لمعلومات البوت وزر لفتح البوت
    """
    if not bot_info:
        return None

    markup = types.InlineKeyboardMarkup(row_width=2)
    row_btns = []

    bot_id = str(bot_info.get('id', ''))
    if bot_id:
        _BOT_INFO_CACHE[bot_id] = bot_info

    # زر معلومات البوت
    first_name = bot_info.get('first_name') or "البوت"
    btn_info_title = f"ℹ️ {first_name[:20]}"
    row_btns.append(types.InlineKeyboardButton(
        text=btn_info_title,
        callback_data=f"binfo_{bot_id}"
    ))

    # زر الانتقال وفتح البوت
    username = bot_info.get('username')
    if username:
        row_btns.append(types.InlineKeyboardButton(
            text="🚀 فتح البوت",
            url=f"https://t.me/{username}"
        ))

    if row_btns:
        markup.row(*row_btns)
        return markup
    return None

@bot.callback_query_handler(func=lambda c: c.data.startswith("binfo_"))
def cb_bot_info_details(call):
    try:
        bot_id_str = call.data.replace("binfo_", "").strip()
        info = _BOT_INFO_CACHE.get(bot_id_str)
        if not info:
            bot.answer_callback_query(call.id, f"ℹ️ آيدي البوت: {bot_id_str}", show_alert=True)
            return

        name = info.get('first_name', 'غير معروف')
        uname = f"@{info['username']}" if info.get('username') else "بدون معرف"
        bid = info.get('id', bot_id_str)
        can_join = "نعم" if info.get('can_join_groups') else "لا"

        alert_text = (
            f"🤖 معلومات البوت:\n\n"
            f"• الاسم: {name}\n"
            f"• المعرف: {uname}\n"
            f"• الآيدي: {bid}\n"
            f"• الانضمام للمجموعات: {can_join}\n"
            f"• الرابط: https://t.me/{info.get('username', '')}"
        )
        bot.answer_callback_query(call.id, alert_text, show_alert=True)
    except Exception as ex:
        logger.error(f"cb_bot_info_details: {ex}")
        bot.answer_callback_query(call.id, "معلومات البوت غير متاحة حالياً", show_alert=True)

# ═══════════════════════════════════════════════════════════════
# 📤 إرسال الملف للمراجعة (للمطور)
# ═══════════════════════════════════════════════════════════════

def submit_for_review(user_id, file_name, file_type, file_path, sub_info, message, is_update=False):
    """إرسال الملف للمطور للمراجعة أو الموافقة التلقائية في حال تفعيلها"""
    try:
        # حساب Hash + حجم
        file_hash = compute_hash(file_path)
        file_size = os.path.getsize(file_path)

        # فحص Hash ممنوع
        if is_hash_banned(file_hash):
            send_harmful_file_to_admin(user_id, file_name, file_path, "الهاش محظور في قائمة الحظر (Banned Hash)", "banned_hash", file_hash, file_size)
            bot.reply_to(message, "❌ الملف ده ممنوع (Hash محظور)")
            try:
                os.remove(file_path)
            except:
                pass
            return

        # نقاط مدفوعة (من الاشتراك أو التحديث) — نستخدم القيمة كنص للاسترجاع لو رفض
        points_paid = 0
        sub_id = None
        if sub_info:
            sub_id = sub_info['id']
            pkg = get_upload_package(sub_info['package_id'])
            if pkg:
                points_paid = pkg['points']

        update_info_text = ""
        if is_update:
            points_paid = 1
            if not is_admin(user_id):
                deducted = deduct_points(user_id, 1, f"تحديث ملف {file_name}")
                if not deducted:
                    bot.reply_to(message,
                        f"<blockquote>{e('warning','⚠️')} <b>نقاطك لا تكفي لتحديث الملف (1 نقطة مطلوبة)</b>\n"
                        f"رصيدك الحالي: {get_points(user_id)} {e('star','⭐')}</blockquote>",
                        parse_mode='HTML')
                    return
            update_info_text = (
                f"💳 <b>تم خصم:</b> 1 نقطة {e('star','⭐')} لتحديث الملف\n"
                f"💰 <b>رصيدك المتبقي:</b> {get_points(user_id)} {e('star','⭐')}\n"
            )

        # إنشاء طلب مراجعة
        review_id = create_review(
            user_id, file_name, file_type, file_path,
            file_hash, file_size, sub_id, points_paid
        )

        # فحص توكن ومعلومات البوت
        bot_info = extract_bot_info_from_file_or_zip(file_path)
        bot_markup = build_bot_action_buttons(bot_info)
        bot_extra_line = ""
        if bot_info:
            uname_part = f" (@{bot_info['username']})" if bot_info.get('username') else ""
            bot_extra_line = f"🤖 <b>البوت:</b> {bot_info.get('first_name', '')}{uname_part}\n"

        # ⚡ فحص: هل الموافقة التلقائية بدون مراجعة المطور مفعلة؟
        if is_auto_approve_enabled():
            update_review_status(review_id, 'approved', 0)

            db_execute("""INSERT OR REPLACE INTO files
                          (user_id, file_name, file_type, file_hash, file_size, status, uploaded_at)
                          VALUES (?, ?, ?, ?, ?, 'approved', ?)""",
                       (user_id, file_name, file_type, file_hash, file_size,
                        datetime.now().isoformat()))

            if user_id not in user_files:
                user_files[user_id] = []
            user_files[user_id] = [f for f in user_files[user_id] if f[0] != file_name]
            user_files[user_id].append((file_name, file_type))

            title_text = "تم تحديث الملف والموافقة التلقائية وتشغيله بنجاح!" if is_update else "تمت الموافقة التلقائية على الملف وتشغيله بنجاح!"

            bot.reply_to(message,
                f"<blockquote>{e('check','✅')} <b>{title_text}</b></blockquote>\n\n"
                f"<blockquote>"
                f"📄 <code>{file_name}</code>\n"
                f"📦 {format_size(file_size)}\n"
                f"🔒 <code>{file_hash[:20]}...</code>\n"
                f"{bot_extra_line}"
                f"{update_info_text}"
                f"⚡ <b>جاري التشغيل في الحاوية المعزولة...</b>"
                f"</blockquote>",
                parse_mode='HTML',
                reply_markup=bot_markup)

            # إرسال الملف للأدمن مع الموافقة والتشغيل التلقائي
            send_review_to_dev(review_id, user_id, file_name, file_type,
                              file_path, file_hash, file_size, points_paid, message,
                              is_auto_approved=True, is_update=is_update)

            user_folder = get_user_folder(user_id)
            if file_type == 'zip':
                try:
                    with open(file_path, 'rb') as f:
                        zip_content = f.read()
                    class FakeMsg:
                        def __init__(self, chat_id):
                            self.chat = type('obj', (object,), {'id': chat_id})()
                            self.message_id = None
                        def __getattr__(self, name):
                            return lambda *a, **k: None
                    fake = FakeMsg(user_id)
                    handle_zip(zip_content, file_name, fake, points_paid, sub_id)
                except Exception as ex:
                    logger.error(f"auto approve zip: {ex}")
                    refund_on_failure(user_id, file_name, points_paid, "فشل فك الضغط")
            else:
                if file_type == 'py':
                    threading.Thread(target=run_py_script,
                        args=(file_path, user_id, user_folder, file_name,
                              message, 1, points_paid)).start()
                elif file_type == 'php':
                    threading.Thread(target=run_php_script,
                        args=(file_path, user_id, user_folder, file_name,
                              message, 1, points_paid)).start()
                else:
                    threading.Thread(target=run_js_script,
                        args=(file_path, user_id, user_folder, file_name,
                              message, 1, points_paid)).start()

            log_activity(user_id, "auto_approve_file", f"{file_name} | update={is_update}")
            return

        # في حال كانت الموافقة التلقائية معطلة -> إرسال للمطور للمراجعة
        title_text = "تم استلام التحديث بنجاح" if is_update else "تم رفع الملف بنجاح"
        bot.reply_to(message,
            f"<blockquote>{e('check','📤')} <b>{title_text}</b></blockquote>\n\n"
            f"<blockquote>"
            f"📄 <code>{file_name}</code>\n"
            f"📦 {format_size(file_size)}\n"
            f"🔒 <code>{file_hash[:20]}...</code>\n"
            f"{bot_extra_line}"
            f"{update_info_text}"
            f"</blockquote>\n\n"
            f"<blockquote>{e('loading','⏳')} مستني مراجعة المطور...</blockquote>",
            parse_mode='HTML',
            reply_markup=bot_markup)

        # إرسال للمطور
        send_review_to_dev(review_id, user_id, file_name, file_type,
                          file_path, file_hash, file_size, points_paid, message)

        log_activity(user_id, "submit_review", f"{file_name} | review={review_id} | update={is_update}")

    except Exception as ex:
        logger.error(f"submit_for_review: {ex}")
        bot.reply_to(message, f"❌ حصل غلط: {ex}")

def send_review_to_dev(review_id, user_id, file_name, file_type,
                       file_path, file_hash, file_size, points_paid, message,
                       is_auto_approved=False, is_update=False):
    """إرسال المراجعة للمطور (عادي أو موافقة تلقائية)"""
    try:
        # معلومات المستخدم
        user = get_user(user_id)
        uname = f"@{user['username']}" if user and user.get('username') else f"<code>{user_id}</code>"

        bot_info = extract_bot_info_from_file_or_zip(file_path)
        bot_extra_line = ""
        if bot_info:
            uname_part = f" (@{bot_info['username']})" if bot_info.get('username') else ""
            bot_extra_line = f"🤖 <b>البوت:</b> {bot_info.get('first_name', '')}{uname_part}\n"

        if is_auto_approved:
            title = f"{e('check','⚡')} <b>ملف جديد (موافقة وتشغيل تلقائي ✅)</b>"
            status_line = "🟢 <b>الحالة:</b> تمت الموافقة التلقائية وشغال الآن\n"
        else:
            title = f"{e('eye','👁')} <b>طلب مراجعة جديد</b>"
            status_line = "⏳ <b>الحالة:</b> في انتظار مراجعة المطور\n"

        update_tag = "🔄 <b>النوع:</b> تحديث ملف أو مشروع (-1 نقطة)\n" if is_update else "✨ <b>النوع:</b> ملف جديد\n"

        # نص المراجعة
        caption = (
            f"<blockquote>{title}</blockquote>\n\n"
            f"<blockquote>"
            f"<b>المستخدم:</b> {uname}\n"
            f"<b>ID:</b> <code>{user_id}</code>\n"
            f"<b>الملف:</b> <code>{file_name}</code>\n"
            f"<b>النوع:</b> {file_type.upper()}\n"
            f"<b>الحجم:</b> {format_size(file_size)}\n"
            f"<b>Hash:</b> <code>{file_hash[:24]}...</code>\n"
            f"<b>نقاط مدفوعة:</b> {points_paid} {e('star','⭐')}\n"
            f"{update_tag}"
            f"{bot_extra_line}"
            f"{status_line}"
            f"</blockquote>"
        )

        # أزرار المطور
        m = types.InlineKeyboardMarkup(row_width=1)
        if not is_auto_approved:
            m.add(create_emoji_btn("✅ موافقة وتشغيل",
                                  callback=f"rev_approve_{review_id}",
                                  emoji_id=E['check'], color=get_btn_color('review_approve')))
            m.add(create_emoji_btn("❌ رفض وعدم تشغيل",
                                  callback=f"rev_reject_{review_id}",
                                  emoji_id=E['cross'], color=get_btn_color('review_reject')))
            m.add(create_emoji_btn("👁 معاينة الملف",
                                  callback=f"rev_preview_{review_id}_0",
                                  emoji_id=E['eye'], color=get_btn_color('review_preview')))
        else:
            tok = file_token(file_name)
            m.add(create_emoji_btn("👁 معاينة الملف",
                                  callback=f"rev_preview_{review_id}_0",
                                  emoji_id=E['eye'], color=get_btn_color('review_preview')))
            m.add(create_emoji_btn("⚙️ إدارة وتشغيل الملف",
                                  callback=f"file_{user_id}_{tok}",
                                  emoji_id=E['settings'], color='primary'))
            m.add(create_emoji_btn("🛑 إيقاف ورفض الملف",
                                  callback=f"rev_reject_{review_id}",
                                  emoji_id=E['cross'], color=get_btn_color('review_reject')))

        # إرسال الملف مع الأزرار
        try:
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    sent = bot.send_document(OWNER_ID, f, caption=caption,
                                            reply_markup=m, parse_mode='HTML')
                set_review_msg_id(review_id, sent.message_id)
            else:
                sent = bot.send_message(OWNER_ID, caption, reply_markup=m, parse_mode='HTML')
                set_review_msg_id(review_id, sent.message_id)
        except Exception as ex:
            logger.error(f"send file to dev: {ex}")
            try:
                sent = bot.send_message(OWNER_ID, caption, reply_markup=m, parse_mode='HTML')
                set_review_msg_id(review_id, sent.message_id)
            except Exception:
                pass

        # إشعار الأدمنز التانيين
        notice_action = "⚡ ملف جديد (موافقة وتشغيل تلقائي)" if is_auto_approved else "🔔 طلب مراجعة جديد"
        for aid in admin_ids:
            if aid != OWNER_ID:
                try:
                    bot.send_message(aid,
                        f"<blockquote>{notice_action}\n"
                        f"<code>{file_name}</code> من <code>{user_id}</code></blockquote>",
                        parse_mode='HTML')
                except:
                    pass

    except Exception as ex:
        logger.error(f"send_review_to_dev: {ex}")

# ═══════════════════════════════════════════════════════════════
# 👁 معاينة الملف (صفحات)
# ═══════════════════════════════════════════════════════════════

def show_preview_page(chat_id, review_id, page, edit_msg_id=None, is_new=False):
    """عرض صفحة من المعاينة"""
    try:
        review = get_review(review_id)
        if not review:
            bot.send_message(chat_id, "❌ المراجعة مش موجودة")
            return

        file_path = review['file_path']
        if not os.path.exists(file_path):
            bot.send_message(chat_id, "❌ الملف مش موجود على السيرفر")
            return

        # للملفات المفردة
        if review['file_type'] == 'zip':
            text = (
                f"<blockquote>{e('info','📦')} <b>ملف ZIP</b></blockquote>\n\n"
                f"<blockquote>مينفعش نعاين محتوى ZIP كنص.\n"
                f"دوس موافقة عشان نفك الضغط ونشغّل، أو رفض.</blockquote>"
            )
            m = types.InlineKeyboardMarkup(row_width=1)
            m.add(create_emoji_btn("✅ موافقة وتشغيل",
                                  callback=f"rev_approve_{review_id}",
                                  emoji_id=E['check'], color=get_btn_color('review_approve')))
            m.add(create_emoji_btn("❌ رفض وعدم تشغيل",
                                  callback=f"rev_reject_{review_id}",
                                  emoji_id=E['cross'], color=get_btn_color('review_reject')))
            m.add(create_emoji_btn("رجوع",
                                  callback=f"rev_back_{review_id}",
                                  emoji_id=E['arrow'], color=get_btn_color('back')))

            if edit_msg_id:
                edit_message(chat_id, edit_msg_id, text, reply_markup=m)
            else:
                bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')
            return

        # قراءة الملف
        content = read_file_safe(file_path)
        if not content:
            bot.send_message(chat_id, "❌ معرفناش نقرا الملف")
            return

        # تقسيم لصفحات
        pages = split_text_pages(content, PREVIEW_LINES_PER_PAGE)
        total = len(pages)

        if page < 0:
            page = 0
        if page >= total:
            page = total - 1

        page_content = pages[page]

        # إزالة HTML
        page_content = page_content.replace('<', '&lt;').replace('>', '&gt;')

        # لو طويلة، نقطع
        if len(page_content) > 3500:
            page_content = page_content[:3500] + "\n...(اتقطع)"

        text = (
            f"<blockquote>{e('eye','👁')} <b>معاينة: {review['file_name']}</b></blockquote>\n\n"
            f"<blockquote><b>صفحة {page+1}/{total}</b></blockquote>\n\n"
            f"<pre>{page_content}</pre>"
        )

        # أزرار التنقل
        m = types.InlineKeyboardMarkup(row_width=2)

        nav_row = []
        if page > 0:
            nav_row.append(create_emoji_btn("السابق",
                callback=f"rev_preview_{review_id}_{page-1}",
                emoji_id=E['arrow'], color=get_btn_color('preview_prev')))
        if page < total - 1:
            nav_row.append(create_emoji_btn("التالي",
                callback=f"rev_preview_{review_id}_{page+1}",
                emoji_id=E['arrow'], color=get_btn_color('preview_next')))

        if nav_row:
            m.row(*nav_row)

        # أزرار الموافقة/الرفض/رجوع
        m.add(create_emoji_btn("✅ موافقة وتشغيل",
                              callback=f"rev_approve_{review_id}",
                              emoji_id=E['check'], color=get_btn_color('review_approve')))
        m.add(create_emoji_btn("❌ رفض وعدم تشغيل",
                              callback=f"rev_reject_{review_id}",
                              emoji_id=E['cross'], color=get_btn_color('review_reject')))
        m.add(create_emoji_btn("رجوع للتفاصيل",
                              callback=f"rev_back_{review_id}",
                              emoji_id=E['arrow'], color=get_btn_color('back')))

        if edit_msg_id:
            edit_message(chat_id, edit_msg_id, text, reply_markup=m)
        else:
            bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')

    except Exception as ex:
        logger.error(f"show_preview_page: {ex}")
        bot.send_message(chat_id, f"❌ حصل غلط: {ex}")

@bot.callback_query_handler(func=lambda c: c.data.startswith("rev_preview_"))
def cb_rev_preview(call):
    """معاينة الملف (بداية/تنقل)"""
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "⛔ للأدمن بس", show_alert=True)
        return

    try:
        parts = call.data.split("_")
        review_id = int(parts[2])
        page = int(parts[3])

        show_preview_page(call.message.chat.id, review_id, page,
                         edit_msg_id=call.message.id)
        bot.answer_callback_query(call.id)

    except Exception as ex:
        logger.error(f"cb_rev_preview: {ex}")
        bot.answer_callback_query(call.id, "❌ حصل غلط")

@bot.callback_query_handler(func=lambda c: c.data.startswith("rev_back_"))
def cb_rev_back(call):
    """الرجوع لتفاصيل المراجعة"""
    if not is_admin(call.from_user.id):
        return
    try:
        review_id = int(call.data.replace("rev_back_", ""))
        review = get_review(review_id)
        if not review:
            bot.answer_callback_query(call.id, "❌ مش موجود")
            return

        # إعادة إرسال تفاصيل الملف
        caption = (
            f"<blockquote>{e('eye','👁')} <b>طلب مراجعة #{review_id}</b></blockquote>\n\n"
            f"<blockquote>"
            f"<b>المستخدم:</b> <code>{review['user_id']}</code>\n"
            f"<b>الملف:</b> <code>{review['file_name']}</code>\n"
            f"<b>النوع:</b> {review['file_type'].upper()}\n"
            f"<b>الحجم:</b> {format_size(review['file_size'])}\n"
            f"<b>Hash:</b> <code>{review['file_hash'][:24]}...</code>\n"
            f"<b>نقاط مدفوعة:</b> {review['points_paid']} {e('star','⭐')}"
            f"</blockquote>"
        )

        m = types.InlineKeyboardMarkup(row_width=1)
        m.add(create_emoji_btn("✅ موافقة وتشغيل",
                              callback=f"rev_approve_{review_id}",
                              emoji_id=E['check'], color=get_btn_color('review_approve')))
        m.add(create_emoji_btn("❌ رفض وعدم تشغيل",
                              callback=f"rev_reject_{review_id}",
                              emoji_id=E['cross'], color=get_btn_color('review_reject')))
        m.add(create_emoji_btn("👁 معاينة الملف",
                              callback=f"rev_preview_{review_id}_0",
                              emoji_id=E['eye'], color=get_btn_color('review_preview')))

        try:
            with open(review['file_path'], 'rb') as f:
                bot.send_document(call.message.chat.id, f, caption=caption,
                                reply_markup=m, parse_mode='HTML')
        except:
            bot.send_message(call.message.chat.id, caption, reply_markup=m, parse_mode='HTML')

        bot.answer_callback_query(call.id)

    except Exception as ex:
        logger.error(f"cb_rev_back: {ex}")

# ═══════════════════════════════════════════════════════════════
# ✅ المطور: موافقة وتشغيل
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data.startswith("rev_approve_"))
def cb_rev_approve(call):
    """موافقة المطور + تشغيل الملف"""
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "⛔ للأدمن بس", show_alert=True)
        return

    try:
        review_id = int(call.data.replace("rev_approve_", ""))
        review = get_review(review_id)

        if not review:
            bot.answer_callback_query(call.id, "❌ المراجعة مش موجودة", show_alert=True)
            return

        if review['status'] != 'pending':
            bot.answer_callback_query(call.id, "⚠️ المراجعة دي اتعملت قبل كده", show_alert=True)
            return

        user_id = review['user_id']
        file_name = review['file_name']
        file_type = review['file_type']
        file_path = review['file_path']

        if not os.path.exists(file_path):
            bot.answer_callback_query(call.id, "❌ الملف مش موجود", show_alert=True)
            update_review_status(review_id, 'failed', call.from_user.id)
            refund_on_failure(user_id, file_name, review['points_paid'], "الملف مش موجود")
            return

        # تحديث الحالة
        update_review_status(review_id, 'approved', call.from_user.id)

        # حفظ في DB
        file_hash = review['file_hash']
        file_size = review['file_size']

        db_execute("""INSERT OR REPLACE INTO files
                      (user_id, file_name, file_type, file_hash, file_size, status, uploaded_at)
                      VALUES (?, ?, ?, ?, ?, 'approved', ?)""",
                   (user_id, file_name, file_type, file_hash, file_size,
                    datetime.now().isoformat()))

        if user_id not in user_files:
            user_files[user_id] = []
        user_files[user_id] = [f for f in user_files[user_id] if f[0] != file_name]
        user_files[user_id].append((file_name, file_type))

        # إشعار المستخدم
        try:
            bot_info = extract_bot_info_from_file_or_zip(file_path)
            bot_markup = build_bot_action_buttons(bot_info)
            bot_extra = f"🤖 <b>البوت:</b> {bot_info.get('first_name', '')} (@{bot_info.get('username', '')})\n" if bot_info else ""
            bot.send_message(user_id,
                f"<blockquote>{e('check','✅')} <b>اتوافق على الملف</b></blockquote>\n\n"
                f"<blockquote>📄 <code>{file_name}</code>\n"
                f"{bot_extra}"
                f"⚡ بيتشغّل دلوقتي...</blockquote>",
                parse_mode='HTML',
                reply_markup=bot_markup)
        except:
            pass

        # الإجابة على call
        bot.answer_callback_query(call.id, "✅ موافقة + تشغيل", show_alert=False)

        # تعديل الرسالة
        try:
            edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>{e('check','✅')} <b>اتوافق عليه</b></blockquote>\n\n"
                f"<blockquote>"
                f"📄 <code>{file_name}</code>\n"
                f"👤 <code>{user_id}</code>\n"
                f"🆔 المراجعة: <code>{review_id}</code>"
                f"</blockquote>",
                reply_markup=None)
        except:
            pass

        user_folder = get_user_folder(user_id)

        # ── تشغيل ──
        if file_type == 'zip':
            # نحتاج نستخرج الـ ZIP
            try:
                with open(file_path, 'rb') as f:
                    zip_content = f.read()

                # نستخدم message وهمي
                class FakeMsg:
                    def __init__(self, chat_id):
                        self.chat = type('obj', (object,), {'id': chat_id})()
                        self.message_id = None
                    def __getattr__(self, name):
                        return lambda *a, **k: None

                fake = FakeMsg(user_id)
                handle_zip(zip_content, file_name, fake, review['points_paid'], review['sub_id'])
            except Exception as ex:
                logger.error(f"approve zip: {ex}")
                refund_on_failure(user_id, file_name, review['points_paid'], "فشل فك الضغط")
        else:
            # py أو js أو php
            if file_type == 'py':
                threading.Thread(target=run_py_script,
                    args=(file_path, user_id, user_folder, file_name,
                          call.message, 1, review['points_paid'])).start()
            elif file_type == 'php':
                threading.Thread(target=run_php_script,
                    args=(file_path, user_id, user_folder, file_name,
                          call.message, 1, review['points_paid'])).start()
            else:
                threading.Thread(target=run_js_script,
                    args=(file_path, user_id, user_folder, file_name,
                          call.message, 1, review['points_paid'])).start()

        log_activity(call.from_user.id, "approve_file",
                    f"review={review_id} user={user_id} file={file_name}")

    except Exception as ex:
        logger.error(f"cb_rev_approve: {ex}")
        bot.answer_callback_query(call.id, f"❌ {str(ex)[:100]}", show_alert=True)

# ═══════════════════════════════════════════════════════════════
# ❌ المطور: رفض وعدم تشغيل
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data.startswith("rev_reject_"))
def cb_rev_reject(call):
    """رفض المطور + إرجاع النقاط"""
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "⛔ للأدمن بس", show_alert=True)
        return

    try:
        review_id = int(call.data.replace("rev_reject_", ""))
        review = get_review(review_id)

        if not review:
            bot.answer_callback_query(call.id, "❌ المراجعة مش موجودة", show_alert=True)
            return

        if review['status'] not in ('pending', 'approved'):
            bot.answer_callback_query(call.id, "⚠️ تم اتخاذ إجراء على هذا الملف مسبقاً", show_alert=True)
            return

        user_id = review['user_id']
        file_name = review['file_name']
        file_path = review['file_path']
        was_approved = (review['status'] == 'approved')

        # تحديث الحالة
        update_review_status(review_id, 'rejected', call.from_user.id)

        # إيقاف السكربت وحذف بياناته لو كان معتمداً وشغالاً
        if was_approved:
            try:
                stop_script(user_id, file_name)
            except Exception:
                pass
            try:
                secure_delete_file_data(user_id, file_name)
            except Exception:
                pass
            db_execute("DELETE FROM files WHERE user_id=? AND file_name=?", (user_id, file_name))
            if user_id in user_files:
                user_files[user_id] = [f for f in user_files[user_id] if f[0] != file_name]
        else:
            # حذف الملف
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass

        # إرجاع النقاط
        refund_on_failure(user_id, file_name, review['points_paid'], "رفض المطور" if not was_approved else "إيقاف ورفض المطور")

        # إشعار المستخدم
        try:
            reject_msg = "تم إيقاف ورفض الملف من قبل الإدارة" if was_approved else "الملف اترفض"
            bot.send_message(user_id,
                f"<blockquote>{e('cross','❌')} <b>{reject_msg}</b></blockquote>\n\n"
                f"<blockquote>"
                f"📄 <code>{file_name}</code>\n"
                f"💸 <b>رجّعنالك {review['points_paid']} نقطة</b>\n"
                f"<b>رصيدك دلوقتي:</b> {get_points(user_id)} {e('star','⭐')}"
                f"</blockquote>",
                parse_mode='HTML')
        except:
            pass

        bot.answer_callback_query(call.id, "❌ تم إيقاف ورفض الملف + إرجاع النقاط" if was_approved else "❌ رفض + إرجاع نقاط", show_alert=True)

        # تعديل الرسالة
        try:
            status_text = "تم إيقافه ورفضه" if was_approved else "اترفض"
            edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>{e('cross','❌')} <b>{status_text}</b></blockquote>\n\n"
                f"<blockquote>"
                f"📄 <code>{file_name}</code>\n"
                f"👤 <code>{user_id}</code>\n"
                f"💸 مرتجع: {review['points_paid']} نقطة\n"
                f"🆔 المراجعة: <code>{review_id}</code>"
                f"</blockquote>",
                reply_markup=None)
        except:
            pass

        log_activity(call.from_user.id, "reject_file",
                    f"review={review_id} user={user_id} file={file_name}")

    except Exception as ex:
        logger.error(f"cb_rev_reject: {ex}")
        bot.answer_callback_query(call.id, f"❌ {str(ex)[:100]}", show_alert=True)

# ═══════════════════════════════════════════════════════════════
# 🎯 نهاية Part 7
# ═══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════
# 🎛 لوحة الأدمن الرئيسية
# ═══════════════════════════════════════════════════════════════

def create_admin_menu():
    """منيو الأدمن"""
    m = types.InlineKeyboardMarkup(row_width=2)

    m.row(
        create_emoji_btn("الإحصائيات", callback="admin_stats",
                        emoji_id=E['chart'], color=get_btn_color('admin_stats')),
        create_emoji_btn("المستخدمين", callback="admin_users",
                        emoji_id=E['people'], color=get_btn_color('admin_users'))
    )
    m.row(
        create_emoji_btn("الملفات", callback="admin_files",
                        emoji_id=E['folder'], color=get_btn_color('admin_files')),
        create_emoji_btn("المراجعات", callback="admin_reviews",
                        emoji_id=E['eye'], color=get_btn_color('admin_reviews'))
    )
    m.row(
        create_emoji_btn("باكدجات النجوم", callback="admin_packages",
                        emoji_id=E['star'], color=get_btn_color('admin_packages')),
        create_emoji_btn("باكدجات الرفع", callback="admin_upload_pkgs",
                        emoji_id=E['cart'], color=get_btn_color('admin_upload_pkgs'))
    )
    m.row(
        create_emoji_btn("الاشتراك الإجباري", callback="admin_forced",
                        emoji_id=E['lock'], color=get_btn_color('admin_forced')),
        create_emoji_btn("البث الجماعي", callback="admin_broadcast",
                        emoji_id=E['bell'], color=get_btn_color('admin_broadcast'))
    )
    m.row(
        create_emoji_btn("تخصيص الألوان", callback="admin_colors",
                        emoji_id=E['pencil'], color=get_btn_color('admin_colors')),
        create_emoji_btn("النسخ الاحتياطي", callback="admin_backup",
                        emoji_id=E['disk'], color=get_btn_color('admin_backup'))
    )
    m.row(
        create_emoji_btn("قفل البوت" if not bot_locked else "فتح البوت",
                        callback="admin_lock" if not bot_locked else "admin_unlock",
                        emoji_id=E['lock'] if not bot_locked else E['unlock'],
                        color=get_btn_color('admin_lock')),
        create_emoji_btn("إدارة الأدمنز", callback="admin_manage",
                        emoji_id=E['crown'], color='danger')
    )
    m.row(
        create_emoji_btn("السجلات", callback="admin_logs",
                        emoji_id=E['book'], color='primary'),
        create_emoji_btn("معلومات النظام", callback="admin_system",
                        emoji_id=E['server'], color='primary')
    )
    m.row(
        create_emoji_btn("الملفات المشبوهة", callback="admin_suspicious",
                        emoji_id=E['warning'], color='danger'),
        create_emoji_btn("تعديل رسالة الترحيب", callback="admin_welcome",
                        emoji_id=E['pencil'], color='primary')
    )

    m.row(
        create_emoji_btn("الهدية اليومية", callback="admin_gift",
                        emoji_id=E['gift'], color=get_btn_color('admin_gift')),
        create_emoji_btn("الأكواد", callback="admin_codes",
                        emoji_id=E['points'], color=get_btn_color('admin_codes'))
    )

    auto_appr = is_auto_approve_enabled()
    m.row(
        create_emoji_btn("الموافقة التلقائية: مفعلة" if auto_appr else "الموافقة التلقائية: معطلة",
                        callback="admin_toggle_auto_approve",
                        emoji_id=E['check'] if auto_appr else E['cross'],
                        color='success' if auto_appr else 'danger')
    )

    m.add(create_emoji_btn("رجوع للرئيسية", callback="back_main",
                          emoji_id=E['arrow'], color=get_btn_color('back')))
    return m

def show_admin_panel(user_id, chat_id, message_id=None):
    """عرض لوحة الأدمن"""
    s = get_stats()
    cpu = psutil.cpu_percent(interval=0.3)
    mem = psutil.virtual_memory()

    text = (
        f"<blockquote>{e('settings','🎛')} <b>لوحة الأدمن</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>المستخدمين:</b> {s['total_users']}\n"
        f"<b>الملفات:</b> {s['total_files']}\n"
        f"<b>النشطة:</b> {s['total_active_scripts']}\n"
        f"<b>المحظورين:</b> {s['banned']}\n"
        f"<b>مراجعات معلقة:</b> {s['pending_reviews']}\n"
        f"<b>اشتراكات نشطة:</b> {s['active_subs']}"
        f"</blockquote>\n\n"
        f"<blockquote>"
        f"<b>CPU:</b> {cpu}%\n"
        f"<b>RAM:</b> {mem.percent}%\n"
        f"<b>الحالة:</b> {'🔒 مقفول' if bot_locked else '🔓 مفتوح'}\n"
        f"<b>الموافقة التلقائية:</b> {'⚡ مفعلة (بدون مراجعة)' if is_auto_approve_enabled() else '⏳ معطلة (مراجعة المطور)'}"
        f"</blockquote>"
    )

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=create_admin_menu())
    else:
        bot.send_message(chat_id, text, reply_markup=create_admin_menu(), parse_mode='HTML')

@bot.callback_query_handler(func=lambda c: c.data == "admin_panel")
def cb_admin_panel(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "⛔ للأدمن بس", show_alert=True)
        return
    show_admin_panel(call.from_user.id, call.message.chat.id, call.message.id)
    bot.answer_callback_query(call.id)

# ═══════════════════════════════════════════════════════════════
# 📊 إحصائيات كاملة
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data == "admin_stats")
def cb_admin_stats(call):
    if not is_admin(call.from_user.id):
        return
    s = get_stats()
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')

    text = (
        f"<blockquote>{e('chart','📊')} <b>إحصائيات كاملة</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>المستخدمين:</b> {s['total_users']}\n"
        f"<b>الملفات:</b> {s['total_files']}\n"
        f"<b>النشطة:</b> {s['total_active_scripts']}\n"
        f"<b>المحظورين:</b> {s['banned']}\n"
        f"<b>الإحالات:</b> {s['referrals']}\n"
        f"<b>المحجوزة:</b> {s['quarantined']}\n"
        f"<b>مجموع النقاط:</b> {s['total_points']}\n"
        f"<b>مراجعات معلقة:</b> {s['pending_reviews']}\n"
        f"<b>اشتراكات نشطة:</b> {s['active_subs']}"
        f"</blockquote>\n\n"
        f"<blockquote>{e('server','🖥')} <b>النظام</b></blockquote>\n"
        f"<blockquote>"
        f"<b>CPU:</b> {cpu}%\n"
        f"<b>RAM:</b> {mem.percent}% ({mem.used/(1024**3):.1f}/{mem.total/(1024**3):.1f} GB)\n"
        f"<b>Disk:</b> {disk.percent}% ({disk.used/(1024**3):.1f}/{disk.total/(1024**3):.1f} GB)"
        f"</blockquote>"
    )

    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn("رجوع", callback="admin_panel",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id)

# ═══════════════════════════════════════════════════════════════
# ⭐ إدارة باكدجات النجوم
# ═══════════════════════════════════════════════════════════════

def show_admin_packages(chat_id, message_id=None):
    """عرض باكدجات النجوم"""
    packages = get_star_packages(active_only=False)

    text = f"<blockquote>{e('star','⭐')} <b>باكدجات النجوم</b></blockquote>\n\n"
    text += f"<blockquote>المجموع: {len(packages)}</blockquote>\n\n"

    for pkg in packages:
        status = "🟢" if pkg['is_active'] else "🔴"
        text += (f"<blockquote>{status} <b>#{pkg['id']}</b> — {pkg['name']}\n"
                f"🪙 {pkg['points']} نقطة | ⭐ {pkg['stars']} نجمة</blockquote>\n")

    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(
        create_emoji_btn("إضافة باكدج", callback="pkg_add",
                        emoji_id=E['plus'], color='success'),
        create_emoji_btn("إدارة", callback="pkg_manage",
                        emoji_id=E['wrench'], color='primary')
    )
    m.add(create_emoji_btn("رجوع", callback="admin_panel",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=m)
    else:
        bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')

@bot.callback_query_handler(func=lambda c: c.data == "admin_packages")
def cb_admin_packages(call):
    if not is_admin(call.from_user.id):
        return
    show_admin_packages(call.message.chat.id, call.message.id)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "pkg_manage")
def cb_pkg_manage(call):
    if not is_admin(call.from_user.id):
        return
    packages = get_star_packages(active_only=False)

    if not packages:
        bot.answer_callback_query(call.id, "مفيش باكدجات", show_alert=True)
        return

    m = types.InlineKeyboardMarkup(row_width=1)
    for pkg in packages:
        status = "🟢" if pkg['is_active'] else "🔴"
        m.add(create_emoji_btn(
            f"{status} #{pkg['id']} — {pkg['name']}",
            callback=f"pkg_view_{pkg['id']}",
            color='success' if pkg['is_active'] else 'danger'
        ))
    m.add(create_emoji_btn("رجوع", callback="admin_packages",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>اختار الباكدج اللي عايز تديره:</blockquote>",
                reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("pkg_view_"))
def cb_pkg_view(call):
    if not is_admin(call.from_user.id):
        return
    pkg_id = int(call.data.replace("pkg_view_", ""))
    pkg = get_star_package(pkg_id)
    if not pkg:
        bot.answer_callback_query(call.id, "❌ مش موجود")
        return

    status = "🟢 نشط" if pkg['is_active'] else "🔴 معطل"
    text = (
        f"<blockquote>{e('star','⭐')} <b>باكدج #{pkg['id']}</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>الاسم:</b> {pkg['name']}\n"
        f"<b>النقاط:</b> {pkg['points']}\n"
        f"<b>النجوم:</b> {pkg['stars']}\n"
        f"<b>الحالة:</b> {status}"
        f"</blockquote>"
    )

    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(
        create_emoji_btn("تعديل", callback=f"pkg_edit_{pkg_id}",
                        emoji_id=E['pencil'], color='primary'),
        create_emoji_btn("تفعيل/تعطيل", callback=f"pkg_toggle_{pkg_id}",
                        emoji_id=E['unlock'] if not pkg['is_active'] else E['lock'],
                        color='success' if not pkg['is_active'] else 'danger')
    )
    m.add(create_emoji_btn("حذف", callback=f"pkg_del_{pkg_id}",
                          emoji_id=E['trash'], color='danger'))
    m.add(create_emoji_btn("رجوع", callback="pkg_manage",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("pkg_toggle_"))
def cb_pkg_toggle(call):
    if not is_admin(call.from_user.id):
        return
    pkg_id = int(call.data.replace("pkg_toggle_", ""))
    toggle_star_package(pkg_id)
    bot.answer_callback_query(call.id, "✅ الحالة اتغيّرت", show_alert=True)
    call.data = f"pkg_view_{pkg_id}"
    cb_pkg_view(call)

@bot.callback_query_handler(func=lambda c: c.data.startswith("pkg_del_"))
def cb_pkg_del(call):
    if not is_admin(call.from_user.id):
        return
    pkg_id = int(call.data.replace("pkg_del_", ""))

    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(
        create_emoji_btn("أيوه، امسح", callback=f"pkg_del_confirm_{pkg_id}",
                        emoji_id=E['check'], color='danger'),
        create_emoji_btn("إلغاء", callback=f"pkg_view_{pkg_id}",
                        emoji_id=E['cross'], color='primary')
    )

    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>{e('warning','⚠️')} متأكد إنك عايز تمسح الباكدج؟</blockquote>",
                reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("pkg_del_confirm_"))
def cb_pkg_del_confirm(call):
    if not is_admin(call.from_user.id):
        return
    pkg_id = int(call.data.replace("pkg_del_confirm_", ""))
    delete_star_package(pkg_id)
    bot.answer_callback_query(call.id, "🗑️ اتمسح", show_alert=True)
    show_admin_packages(call.message.chat.id, call.message.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("pkg_edit_"))
def cb_pkg_edit(call):
    if not is_admin(call.from_user.id):
        return
    pkg_id = int(call.data.replace("pkg_edit_", ""))
    user_states[call.from_user.id] = f'edit_star_pkg_{pkg_id}'
    bot.send_message(call.message.chat.id,
        f"<blockquote>✏️ ابعت البيانات الجديدة:</blockquote>\n\n"
        f"<blockquote><code>اسم الباكدج | النقاط | النجوم</code></blockquote>\n\n"
        f"<blockquote>عشان تتخطى اكتب: <code>-</code></blockquote>",
        parse_mode='HTML')
    bot.answer_callback_query(call.id)

# ═══════════════════════════════════════════════════════════════
# 💰 إدارة باكدجات الرفع
# ═══════════════════════════════════════════════════════════════

def show_admin_upload_pkgs(chat_id, message_id=None):
    """عرض باكدجات الرفع"""
    packages = get_upload_packages(active_only=False)

    text = f"<blockquote>{e('cart','💰')} <b>باكدجات الرفع</b></blockquote>\n\n"
    text += f"<blockquote>المجموع: {len(packages)}</blockquote>\n\n"

    for pkg in packages:
        status = "🟢" if pkg['is_active'] else "🔴"
        text += (f"<blockquote>{status} <b>#{pkg['id']}</b> — {pkg['name']}\n"
                f"📅 {pkg['days']} يوم | 🪙 {pkg['points']} نقطة</blockquote>\n")

    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(
        create_emoji_btn("إضافة باكدج", callback="upkg_add",
                        emoji_id=E['plus'], color='success'),
        create_emoji_btn("إدارة", callback="upkg_manage",
                        emoji_id=E['wrench'], color='primary')
    )
    m.add(create_emoji_btn("رجوع", callback="admin_panel",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=m)
    else:
        bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')

@bot.callback_query_handler(func=lambda c: c.data == "admin_upload_pkgs")
def cb_admin_upload_pkgs(call):
    if not is_admin(call.from_user.id):
        return
    show_admin_upload_pkgs(call.message.chat.id, call.message.id)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "upkg_manage")
def cb_upkg_manage(call):
    if not is_admin(call.from_user.id):
        return
    packages = get_upload_packages(active_only=False)

    if not packages:
        bot.answer_callback_query(call.id, "مفيش باكدجات", show_alert=True)
        return

    m = types.InlineKeyboardMarkup(row_width=1)
    for pkg in packages:
        status = "🟢" if pkg['is_active'] else "🔴"
        m.add(create_emoji_btn(
            f"{status} #{pkg['id']} — {pkg['name']} ({pkg['days']}ي / {pkg['points']}ن)",
            callback=f"upkg_view_{pkg['id']}",
            color='success' if pkg['is_active'] else 'danger'
        ))
    m.add(create_emoji_btn("رجوع", callback="admin_upload_pkgs",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>اختار باكدج:</blockquote>",
                reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("upkg_view_"))
def cb_upkg_view(call):
    if not is_admin(call.from_user.id):
        return
    pkg_id = int(call.data.replace("upkg_view_", ""))
    pkg = get_upload_package(pkg_id)
    if not pkg:
        bot.answer_callback_query(call.id, "❌ مش موجود")
        return

    status = "🟢 نشط" if pkg['is_active'] else "🔴 معطل"
    text = (
        f"<blockquote>{e('cart','💰')} <b>باكدج #{pkg['id']}</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>الاسم:</b> {pkg['name']}\n"
        f"<b>الأيام:</b> {pkg['days']}\n"
        f"<b>النقاط:</b> {pkg['points']}\n"
        f"<b>الحالة:</b> {status}"
        f"</blockquote>"
    )

    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(
        create_emoji_btn("تعديل", callback=f"upkg_edit_{pkg_id}",
                        emoji_id=E['pencil'], color='primary'),
        create_emoji_btn("تفعيل/تعطيل", callback=f"upkg_toggle_{pkg_id}",
                        emoji_id=E['unlock'] if not pkg['is_active'] else E['lock'],
                        color='success' if not pkg['is_active'] else 'danger')
    )
    m.add(create_emoji_btn("حذف", callback=f"upkg_del_{pkg_id}",
                          emoji_id=E['trash'], color='danger'))
    m.add(create_emoji_btn("رجوع", callback="upkg_manage",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("upkg_toggle_"))
def cb_upkg_toggle(call):
    if not is_admin(call.from_user.id):
        return
    pkg_id = int(call.data.replace("upkg_toggle_", ""))
    toggle_upload_package(pkg_id)
    bot.answer_callback_query(call.id, "✅ الحالة اتغيّرت", show_alert=True)
    call.data = f"upkg_view_{pkg_id}"
    cb_upkg_view(call)

@bot.callback_query_handler(func=lambda c: c.data.startswith("upkg_del_"))
def cb_upkg_del(call):
    if not is_admin(call.from_user.id):
        return
    pkg_id = int(call.data.replace("upkg_del_", ""))
    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(
        create_emoji_btn("أيوه", callback=f"upkg_del_confirm_{pkg_id}",
                        emoji_id=E['check'], color='danger'),
        create_emoji_btn("إلغاء", callback=f"upkg_view_{pkg_id}",
                        emoji_id=E['cross'], color='primary')
    )
    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>{e('warning','⚠️')} تمسح الباكدج؟</blockquote>",
                reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("upkg_del_confirm_"))
def cb_upkg_del_confirm(call):
    if not is_admin(call.from_user.id):
        return
    pkg_id = int(call.data.replace("upkg_del_confirm_", ""))
    delete_upload_package(pkg_id)
    bot.answer_callback_query(call.id, "🗑️ تم", show_alert=True)
    show_admin_upload_pkgs(call.message.chat.id, call.message.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("upkg_edit_"))
def cb_upkg_edit(call):
    if not is_admin(call.from_user.id):
        return
    pkg_id = int(call.data.replace("upkg_edit_", ""))
    user_states[call.from_user.id] = f'edit_upload_pkg_{pkg_id}'
    bot.send_message(call.message.chat.id,
        f"<blockquote>✏️ ابعت البيانات الجديدة:</blockquote>\n\n"
        f"<blockquote><code>اسم الباكدج | الأيام | النقاط</code></blockquote>\n\n"
        f"<blockquote>للتخطي: <code>-</code></blockquote>",
        parse_mode='HTML')
    bot.answer_callback_query(call.id)

# ═══════════════════════════════════════════════════════════════
# 📢 إدارة الاشتراك الإجباري
# ═══════════════════════════════════════════════════════════════

def show_admin_forced(chat_id, message_id=None):
    """عرض قنوات الاشتراك الإجباري"""
    channels = get_forced_channels(active_only=False)

    text = f"<blockquote>{e('lock','📢')} <b>الاشتراك الإجباري</b></blockquote>\n\n"
    text += f"<blockquote>المجموع: {len(channels)}</blockquote>\n\n"

    for ch in channels:
        status = "🟢" if ch['is_active'] else "🔴"
        ch_type = ch['type']
        if ch_type == 'public':
            type_icon = "🌐"
            extra = f"@{ch['chat_id'].lstrip('@')}"
        elif ch_type == 'private':
            type_icon = "🔒"
            extra = f"<code>{ch['chat_id']}</code>"
        else:
            type_icon = "🔗"
            extra = f"{ch['show_times']}x | skip={'✅' if ch['skip_enabled'] else '❌'}"

        text += (f"<blockquote>{status} {type_icon} <b>#{ch['id']}</b> — {ch['name']}\n"
                f"{extra}</blockquote>\n")

    m = types.InlineKeyboardMarkup(row_width=1)
    m.add(create_emoji_btn("🌐 إضافة قناة عامة", callback="forced_add_public",
                          emoji_id=E['channel'], color='success'))
    m.add(create_emoji_btn("🔒 إضافة قناة خاصة", callback="forced_add_private",
                          emoji_id=E['channel'], color='success'))
    m.add(create_emoji_btn("🔗 إضافة اشتراك خارجي", callback="forced_add_external",
                          emoji_id=E['link'], color='success'))
    m.add(create_emoji_btn("📋 إدارة القنوات", callback="forced_manage",
                          emoji_id=E['wrench'], color='primary'))
    m.add(create_emoji_btn("رجوع", callback="admin_panel",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=m)
    else:
        bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')

@bot.callback_query_handler(func=lambda c: c.data == "admin_forced")
def cb_admin_forced(call):
    if not is_admin(call.from_user.id):
        return
    show_admin_forced(call.message.chat.id, call.message.id)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "forced_manage")
def cb_forced_manage(call):
    if not is_admin(call.from_user.id):
        return
    channels = get_forced_channels(active_only=False)

    if not channels:
        bot.answer_callback_query(call.id, "مفيش قنوات", show_alert=True)
        return

    m = types.InlineKeyboardMarkup(row_width=1)
    for ch in channels:
        status = "🟢" if ch['is_active'] else "🔴"
        type_icon = "🌐" if ch['type'] == 'public' else "🔒" if ch['type'] == 'private' else "🔗"
        m.add(create_emoji_btn(
            f"{status} {type_icon} #{ch['id']} — {ch['name']}",
            callback=f"forced_view_{ch['id']}",
            color='success' if ch['is_active'] else 'danger'
        ))
    m.add(create_emoji_btn("رجوع", callback="admin_forced",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>اختار قناة:</blockquote>",
                reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("forced_view_"))
def cb_forced_view(call):
    if not is_admin(call.from_user.id):
        return
    ch_id = int(call.data.replace("forced_view_", ""))
    ch = get_forced_channel(ch_id)
    if not ch:
        bot.answer_callback_query(call.id, "❌ مش موجود")
        return

    status = "🟢 نشط" if ch['is_active'] else "🔴 معطل"
    ch_type = ch['type']

    if ch_type == 'public':
        type_label = "🌐 عام"
        extra = f"<b>اليوزر:</b> {ch['chat_id']}"
    elif ch_type == 'private':
        type_label = "🔒 خاص"
        extra = f"<b>ChatID:</b> <code>{ch['chat_id']}</code>\n<b>الرابط:</b> {ch['invite_link']}"
    else:
        type_label = "🔗 خارجي"
        extra = f"<b>الرابط:</b> {ch['url']}\n<b>الظهور:</b> {ch['show_times']}\n<b>تخطي:</b> {'✅' if ch['skip_enabled'] else '❌'}"

    text = (
        f"<blockquote>#{ch['id']} — <b>{ch['name']}</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>النوع:</b> {type_label}\n"
        f"{extra}\n"
        f"<b>الحالة:</b> {status}"
        f"</blockquote>"
    )

    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(
        create_emoji_btn("تفعيل/تعطيل", callback=f"forced_toggle_{ch_id}",
                        emoji_id=E['unlock'] if not ch['is_active'] else E['lock'],
                        color='success' if not ch['is_active'] else 'danger'),
        create_emoji_btn("تعديل", callback=f"forced_edit_{ch_id}",
                        emoji_id=E['pencil'], color='primary')
    )
    if ch_type == 'external':
        m.add(create_emoji_btn("تعديل عدد الظهور",
                              callback=f"forced_edit_times_{ch_id}",
                              emoji_id=E['pencil'], color='primary'))
    m.add(create_emoji_btn("حذف", callback=f"forced_del_{ch_id}",
                          emoji_id=E['trash'], color='danger'))
    m.add(create_emoji_btn("رجوع", callback="forced_manage",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("forced_toggle_"))
def cb_forced_toggle(call):
    if not is_admin(call.from_user.id):
        return
    ch_id = int(call.data.replace("forced_toggle_", ""))
    toggle_forced_channel(ch_id)
    bot.answer_callback_query(call.id, "✅ تم", show_alert=True)
    call.data = f"forced_view_{ch_id}"
    cb_forced_view(call)

@bot.callback_query_handler(func=lambda c: c.data.startswith("forced_del_"))
def cb_forced_del(call):
    if not is_admin(call.from_user.id):
        return
    ch_id = int(call.data.replace("forced_del_", ""))
    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(
        create_emoji_btn("أيوه", callback=f"forced_del_confirm_{ch_id}",
                        emoji_id=E['check'], color='danger'),
        create_emoji_btn("إلغاء", callback=f"forced_view_{ch_id}",
                        emoji_id=E['cross'], color='primary')
    )
    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>{e('warning','⚠️')} تمسح القناة؟</blockquote>",
                reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("forced_del_confirm_"))
def cb_forced_del_confirm(call):
    if not is_admin(call.from_user.id):
        return
    ch_id = int(call.data.replace("forced_del_confirm_", ""))
    delete_forced_channel(ch_id)
    bot.answer_callback_query(call.id, "🗑️ اتمسح", show_alert=True)
    show_admin_forced(call.message.chat.id, call.message.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("forced_edit_times_"))
def cb_forced_edit_times(call):
    if not is_admin(call.from_user.id):
        return
    ch_id = int(call.data.replace("forced_edit_times_", ""))
    user_states[call.from_user.id] = f'edit_forced_times_{ch_id}'
    bot.send_message(call.message.chat.id,
        f"<blockquote>✏️ ابعت عدد الظهور الجديد (رقم):</blockquote>",
        parse_mode='HTML')
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("forced_edit_"))
def cb_forced_edit(call):
    if not is_admin(call.from_user.id):
        return
    ch_id = int(call.data.replace("forced_edit_", ""))
    user_states[call.from_user.id] = f'edit_forced_{ch_id}'
    bot.send_message(call.message.chat.id,
        f"<blockquote>✏️ ابعت الاسم الجديد بس:</blockquote>",
        parse_mode='HTML')
    bot.answer_callback_query(call.id)

# ═══════════════════════════════════════════════════════════════
# 👁 إدارة المراجعات (عرض المعلقة)
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data == "admin_reviews")
def cb_admin_reviews(call):
    if not is_admin(call.from_user.id):
        return

    reviews = get_pending_reviews(limit=20)

    if not reviews:
        text = f"<blockquote>{e('check','✅')} مفيش مراجعات معلقة</blockquote>"
        m = types.InlineKeyboardMarkup()
        m.add(create_emoji_btn("رجوع", callback="admin_panel",
                              emoji_id=E['arrow'], color=get_btn_color('back')))
        edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
        bot.answer_callback_query(call.id)
        return

    m = types.InlineKeyboardMarkup(row_width=1)
    for rev in reviews:
        m.add(create_emoji_btn(
            f"#{rev['id']} — {rev['file_name']} ({rev['user_id']})",
            callback=f"rev_view_{rev['id']}",
            emoji_id=E['eye'], color='primary'
        ))
    m.add(create_emoji_btn("رجوع", callback="admin_panel",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>{e('eye','👁')} <b>المراجعات المعلقة ({len(reviews)})</b></blockquote>",
                reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("rev_view_"))
def cb_rev_view(call):
    if not is_admin(call.from_user.id):
        return
    review_id = int(call.data.replace("rev_view_", ""))
    review = get_review(review_id)
    if not review:
        bot.answer_callback_query(call.id, "❌ مش موجود")
        return

    caption = (
        f"<blockquote>{e('eye','👁')} <b>مراجعة #{review_id}</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>المستخدم:</b> <code>{review['user_id']}</code>\n"
        f"<b>الملف:</b> <code>{review['file_name']}</code>\n"
        f"<b>النوع:</b> {review['file_type'].upper()}\n"
        f"<b>الحجم:</b> {format_size(review['file_size'])}\n"
        f"<b>نقاط مدفوعة:</b> {review['points_paid']} {e('star','⭐')}\n"
        f"<b>الحالة:</b> {review['status']}"
        f"</blockquote>"
    )

    m = types.InlineKeyboardMarkup(row_width=1)
    if review['status'] == 'pending':
        m.add(create_emoji_btn("✅ موافقة وتشغيل",
                              callback=f"rev_approve_{review_id}",
                              emoji_id=E['check'], color=get_btn_color('review_approve')))
        m.add(create_emoji_btn("❌ رفض وعدم تشغيل",
                              callback=f"rev_reject_{review_id}",
                              emoji_id=E['cross'], color=get_btn_color('review_reject')))
        m.add(create_emoji_btn("👁 معاينة",
                              callback=f"rev_preview_{review_id}_0",
                              emoji_id=E['eye'], color=get_btn_color('review_preview')))

    m.add(create_emoji_btn("رجوع", callback="admin_reviews",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    try:
        if os.path.exists(review['file_path']):
            with open(review['file_path'], 'rb') as f:
                bot.send_document(call.message.chat.id, f, caption=caption,
                                reply_markup=m, parse_mode='HTML')
        else:
            bot.send_message(call.message.chat.id, caption, reply_markup=m, parse_mode='HTML')
    except:
        bot.send_message(call.message.chat.id, caption, reply_markup=m, parse_mode='HTML')

    bot.answer_callback_query(call.id)

# ═══════════════════════════════════════════════════════════════
# 👥 المستخدمين
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data == "admin_users" or c.data.startswith("admin_users_p_"))
def cb_admin_users(call):
    if not is_admin(call.from_user.id):
        return
    page = 0
    if call.data.startswith("admin_users_p_"):
        try:
            page = int(call.data.replace("admin_users_p_", ""))
        except ValueError:
            page = 0
    total = db_query("SELECT COUNT(*) FROM users", (), "val") or 0
    pages = max(1, -(-total // USERS_PAGE_SIZE))
    page = max(0, min(page, pages - 1))
    users = db_query("SELECT * FROM users ORDER BY joined_at DESC LIMIT ? OFFSET ?",
                     (USERS_PAGE_SIZE, page * USERS_PAGE_SIZE))

    text = (f"<blockquote>{e('people','👥')} <b>المستخدمين</b> — {total} مستخدم</blockquote>\n\n"
            f"<blockquote>اضغط على مستخدم لإدارته، أو استخدم الأزرار اللي فوق.</blockquote>")

    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(create_emoji_btn("حظر مستخدم", callback="wz_new_ban", emoji_id=E['lock'], color=get_btn_color('users_ban')),
          create_emoji_btn("فك حظر", callback="wz_new_unban", emoji_id=E['unlock'], color=get_btn_color('users_unban')))
    m.row(create_emoji_btn("إضافة نقاط", callback="wz_new_addpts", emoji_id=E['star'], color=get_btn_color('users_addpts')),
          create_emoji_btn("خصم نقاط", callback="wz_new_subpts", emoji_id=E['cross'], color=get_btn_color('users_subpts')))
    for u in users:
        status = "🚫" if u['is_banned'] else "✅"
        name = str(u['first_name'] or '?')[:14]
        m.add(create_emoji_btn(f"{status} {name} | {u['user_id']} | ⭐{u['points'] or 0}",
                               callback=f"usr_v_{u['user_id']}",
                               color=get_btn_color('list_item_off' if u['is_banned'] else 'list_item')))
    if pages > 1:
        nav = []
        if page > 0:
            nav.append(create_emoji_btn("السابق", callback=f"admin_users_p_{page - 1}", color=get_btn_color('page_nav')))
        nav.append(create_emoji_btn(f"{page + 1}/{pages}", callback="wz_noop", color=get_btn_color('page_nav')))
        if page < pages - 1:
            nav.append(create_emoji_btn("التالي", callback=f"admin_users_p_{page + 1}", color=get_btn_color('page_nav')))
        m.row(*nav)
    m.add(create_emoji_btn("رجوع", callback="admin_panel",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id)

# ═══════════════════════════════════════════════════════════════
# 📁 الملفات
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data == "admin_files")
def cb_admin_files(call):
    if not is_admin(call.from_user.id):
        return
    files = db_query("SELECT * FROM files ORDER BY uploaded_at DESC LIMIT 20")

    text = f"<blockquote>{e('folder','📁')} <b>الملفات (آخر 20)</b></blockquote>\n\n"
    for f in files:
        text += f"<blockquote>📄 <code>{f['file_name']}</code> ({f['file_type']})\n👤 {f['user_id']} | 📦 {format_size(f['file_size'] or 0)}</blockquote>\n"

    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn("رجوع", callback="admin_panel",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id)

# ═══════════════════════════════════════════════════════════════
# 💾 النسخ الاحتياطي
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data == "admin_backup")
def cb_admin_backup(call):
    if not is_admin(call.from_user.id):
        return

    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(BACKUPS_DIR, f"backup_{timestamp}.zip")

        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as z:
            for root, dirs, files in os.walk(UPLOAD_DIR):
                for f in files:
                    fp = os.path.join(root, f)
                    z.write(fp, os.path.relpath(fp, UPLOAD_DIR))

            if os.path.exists(DB_PATH):
                z.write(DB_PATH, "unified_bot.db")

        with open(backup_path, 'rb') as f:
            bot.send_document(call.message.chat.id, f,
                            caption=f"💾 نسخة احتياطية\n{timestamp}",
                            parse_mode='HTML')

        bot.answer_callback_query(call.id, "✅ تم", show_alert=True)
        log_activity(call.from_user.id, "backup", backup_path)
    except Exception as ex:
        bot.answer_callback_query(call.id, f"❌ {ex}", show_alert=True)

# ═══════════════════════════════════════════════════════════════
# 📢 البث الجماعي
# ═══════════════════════════════════════════════════════════════

BC_PENDING = {}   # admin_id -> {'chat':..., 'msg':...}

def _bc_cancel_kb():
    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn("إلغاء", callback="bc_cancel", emoji_id=E['cross'], color=get_btn_color('cancel')))
    return m

@bot.callback_query_handler(func=lambda c: c.data in ("admin_broadcast", "bc_redo"))
def cb_admin_broadcast(call):
    if not is_admin(call.from_user.id):
        return
    BC_PENDING.pop(call.from_user.id, None)
    user_states[call.from_user.id] = 'waiting_broadcast'
    text = (f"<blockquote>{e('bell','📢')} <b>البث الجماعي</b></blockquote>\n\n"
            f"<blockquote>ابعت الرسالة دلوقتي (نص / صورة / فيديو / ملف...).\n"
            f"هتتبعت للكل <b>زي ما هي</b> بالاقتباس والإيموجي المميز والتنسيق.</blockquote>")
    if call.data == "bc_redo":
        edit_message(call.message.chat.id, call.message.id, text, reply_markup=_bc_cancel_kb())
    else:
        bot.send_message(call.message.chat.id, text, parse_mode='HTML', reply_markup=_bc_cancel_kb())
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "bc_cancel")
def cb_bc_cancel(call):
    if not is_admin(call.from_user.id):
        return
    user_states.pop(call.from_user.id, None)
    BC_PENDING.pop(call.from_user.id, None)
    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn("رجوع", callback="admin_panel", emoji_id=E['arrow'], color=get_btn_color('back')))
    edit_message(call.message.chat.id, call.message.id, "<blockquote>❌ اتلغى البث</blockquote>", reply_markup=m)
    bot.answer_callback_query(call.id)

def _bc_stage(message):
    """استلام رسالة البث → معاينة → تأكيد"""
    uid = message.from_user.id
    user_states.pop(uid, None)
    try:
        bot.copy_message(message.chat.id, message.chat.id, message.message_id)      # المعاينة بنفس الشكل
    except Exception as ex:
        bot.send_message(message.chat.id, f"❌ مقدرتش أجهز الرسالة: {str(ex)[:150]}")
        return
    BC_PENDING[uid] = {'chat': message.chat.id, 'msg': message.message_id}
    total = db_query("SELECT COUNT(*) FROM users WHERE is_banned=0", (), "val") or 0
    m = types.InlineKeyboardMarkup(row_width=2)
    m.add(create_emoji_btn("إرسال للكل", callback="bc_send", emoji_id=E['check'], color=get_btn_color('confirm')))
    m.row(create_emoji_btn("تغيير الرسالة", callback="bc_redo", emoji_id=E['pencil'], color=get_btn_color('bc_redo')),
          create_emoji_btn("إلغاء", callback="bc_cancel", emoji_id=E['cross'], color=get_btn_color('cancel')))
    bot.send_message(message.chat.id,
        f"<blockquote>👁 <b>معاينة البث</b></blockquote>\n\n"
        f"<blockquote>الرسالة اللي فوق هتتبعت لـ <b>{total}</b> مستخدم بنفس الشكل.\nراجعها وبعدين اضغط إرسال.</blockquote>",
        parse_mode='HTML', reply_markup=m)

def _bc_run(chat_id, status_id, src_chat, src_msg, admin_id):
    users = db_query("SELECT user_id FROM users WHERE is_banned=0")
    total = len(users)
    ok = fail = 0
    for i, u in enumerate(users, 1):
        for attempt in (1, 2):
            try:
                bot.copy_message(u['user_id'], src_chat, src_msg)
                ok += 1
                break
            except Exception as ex:
                if getattr(ex, 'error_code', None) == 429 and attempt == 1:
                    try:
                        wait = int((getattr(ex, 'result_json', None) or {}).get('parameters', {}).get('retry_after', 3))
                    except Exception:
                        wait = 3
                    time.sleep(wait + 1)
                    continue
                fail += 1
                break
        time.sleep(BROADCAST_DELAY)
        if i % 25 == 0:
            try:
                edit_message(chat_id, status_id, f"<blockquote>📢 {i}/{total} | ✅ {ok} | ❌ {fail}</blockquote>")
            except Exception:
                pass
    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn("رجوع", callback="admin_panel", emoji_id=E['arrow'], color=get_btn_color('back')))
    edit_message(chat_id, status_id,
                 f"<blockquote>✅ <b>خلص البث</b>\n\nوصلت: {ok}\nفشلت: {fail}\nالإجمالي: {total}</blockquote>", reply_markup=m)
    log_activity(admin_id, "broadcast", f"ok={ok} fail={fail}")

@bot.callback_query_handler(func=lambda c: c.data == "bc_send")
def cb_bc_send(call):
    uid = call.from_user.id
    if not is_admin(uid):
        return
    pend = BC_PENDING.pop(uid, None)
    if not pend:
        bot.answer_callback_query(call.id, "⌛ الجلسة انتهت، ابدأ البث من جديد", show_alert=True)
        return
    edit_message(call.message.chat.id, call.message.id, "<blockquote>📢 بنبعت...</blockquote>")
    bot.answer_callback_query(call.id)
    threading.Thread(target=_bc_run, args=(call.message.chat.id, call.message.id, pend['chat'], pend['msg'], uid),
                     daemon=True).start()

@bot.message_handler(content_types=['video', 'animation', 'audio', 'voice', 'video_note', 'sticker'],
                     func=lambda m: user_states.get(m.from_user.id) == 'waiting_broadcast' and is_admin(m.from_user.id))
def handle_bc_media(message):
    _bc_stage(message)

# ═══════════════════════════════════════════════════════════════
# 🔒 قفل/فتح البوت
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data == "admin_lock")
def cb_admin_lock(call):
    global bot_locked
    if not is_admin(call.from_user.id):
        return
    bot_locked = True
    bot.answer_callback_query(call.id, "🔒 البوت اتقفل", show_alert=True)
    show_admin_panel(call.from_user.id, call.message.chat.id, call.message.id)

@bot.callback_query_handler(func=lambda c: c.data == "admin_unlock")
def cb_admin_unlock(call):
    global bot_locked
    if not is_admin(call.from_user.id):
        return
    bot_locked = False
    bot.answer_callback_query(call.id, "🔓 البوت اتفتح", show_alert=True)
    show_admin_panel(call.from_user.id, call.message.chat.id, call.message.id)

@bot.callback_query_handler(func=lambda c: c.data == "admin_toggle_auto_approve")
def cb_admin_toggle_auto_approve(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "⛔ للأدمن بس", show_alert=True)
        return
    current = is_auto_approve_enabled()
    new_state = not current
    set_auto_approve(new_state)
    alert_txt = "⚡ تم تفعيل الموافقة التلقائية على الملفات بدون مراجعة المطور" if new_state else "⏳ تم تعطيل الموافقة التلقائية (تتطلب مراجعة المطور)"
    bot.answer_callback_query(call.id, alert_txt, show_alert=True)
    show_admin_panel(call.from_user.id, call.message.chat.id, call.message.id)

# ═══════════════════════════════════════════════════════════════
# 👑 إدارة الأدمنز
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data == "admin_manage")
def cb_admin_manage(call):
    if not is_admin(call.from_user.id):
        return

    admins = db_query("SELECT user_id FROM admins")
    text = f"<blockquote>{e('crown','👑')} <b>إدارة الأدمنز</b></blockquote>\n\n"
    for a in admins:
        role = "المالك" if a['user_id'] == OWNER_ID else "أدمن"
        text += f"<blockquote>• <code>{a['user_id']}</code> ({role})</blockquote>"

    m = types.InlineKeyboardMarkup()
    if is_owner(call.from_user.id):
        m.add(create_emoji_btn("إضافة أدمن", callback="admin_add",
                              emoji_id=E['plus'], color='success'))
        m.add(create_emoji_btn("إزالة أدمن", callback="admin_remove",
                              emoji_id=E['cross'], color='danger'))
    m.add(create_emoji_btn("رجوع", callback="admin_panel",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "admin_add")
def cb_admin_add(call):
    if not is_owner(call.from_user.id):
        return
    user_states[call.from_user.id] = 'add_admin_id'
    bot.send_message(call.message.chat.id, "👑 ابعت ID المستخدم:")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "admin_remove")
def cb_admin_remove(call):
    if not is_owner(call.from_user.id):
        return
    user_states[call.from_user.id] = 'remove_admin_id'
    bot.send_message(call.message.chat.id, "👑 ابعت ID الأدمن:")
    bot.answer_callback_query(call.id)

# ═══════════════════════════════════════════════════════════════
# 📋 السجلات + النظام + المشبوهة
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data == "admin_logs")
def cb_admin_logs(call):
    if not is_admin(call.from_user.id):
        return
    logs = db_query("SELECT * FROM activity_logs ORDER BY created_at DESC LIMIT 30")
    text = f"<blockquote>{e('book','📋')} <b>آخر 30 نشاط</b></blockquote>\n\n"
    for l in logs:
        sev = {"info": "ℹ️", "warn": "⚠️", "critical": "🚨"}.get(l['severity'], "ℹ️")
        text += f"<blockquote>{sev} <b>{l['action']}</b> | {l['user_id']}\n{(l['details'] or '')[:60]}</blockquote>\n"

    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn("رجوع", callback="admin_panel",
                          emoji_id=E['arrow'], color=get_btn_color('back')))
    edit_message(call.message.chat.id, call.message.id, text[:4000], reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "admin_suspicious")
def cb_admin_suspicious(call):
    if not is_admin(call.from_user.id):
        return
    try:
        files = os.listdir(SUSPICIOUS_DIR) if os.path.exists(SUSPICIOUS_DIR) else []
    except:
        files = []

    if not files:
        text = f"<blockquote>{e('check','✅')} مفيش ملفات مشبوهة</blockquote>"
    else:
        text = f"<blockquote>{e('warning','🚨')} <b>ملفات مشبوهة ({len(files)})</b></blockquote>\n\n"
        for f in files[:15]:
            size = os.path.getsize(os.path.join(SUSPICIOUS_DIR, f))
            text += f"<blockquote>• <code>{f}</code> ({format_size(size)})</blockquote>\n"

    m = types.InlineKeyboardMarkup()
    if files:
        m.add(create_emoji_btn("مسح الكل", callback="admin_clear_suspicious",
                              emoji_id=E['trash'], color='danger'))
    m.add(create_emoji_btn("رجوع", callback="admin_panel",
                          emoji_id=E['arrow'], color=get_btn_color('back')))
    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "admin_clear_suspicious")
def cb_admin_clear_suspicious(call):
    if not is_admin(call.from_user.id):
        return
    try:
        count = 0
        for f in os.listdir(SUSPICIOUS_DIR):
            os.remove(os.path.join(SUSPICIOUS_DIR, f))
            count += 1
        bot.answer_callback_query(call.id, f"✅ اتمسح {count}", show_alert=True)
    except Exception as ex:
        bot.answer_callback_query(call.id, f"❌ {ex}", show_alert=True)

# ═══════════════════════════════════════════════════════════════
# 🖼 رسالة الترحيب (صورة)
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data == "admin_welcome")
def cb_admin_welcome(call):
    if not is_admin(call.from_user.id):
        return
    current = get_setting('welcome_photo')
    text = f"<blockquote>{e('picture','🖼')} <b>صورة الترحيب</b></blockquote>\n\n"
    if current:
        text += f"<blockquote>الحالية: <code>{current[:60]}...</code></blockquote>"
    else:
        text += f"<blockquote>مفيش صورة دلوقتي</blockquote>"
    text += f"\n\n<blockquote>ابعت صورة عشان تتحط، أو /cancel عشان تلغي</blockquote>"

    m = types.InlineKeyboardMarkup()
    if current:
        m.add(create_emoji_btn("حذف الصورة", callback="admin_welcome_clear",
                              emoji_id=E['trash'], color='danger'))
    m.add(create_emoji_btn("رجوع", callback="admin_panel",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    user_states[call.from_user.id] = 'waiting_welcome_photo'
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "admin_welcome_clear")
def cb_admin_welcome_clear(call):
    if not is_admin(call.from_user.id):
        return
    set_setting('welcome_photo', '')
    bot.answer_callback_query(call.id, "✅ اتمسح", show_alert=True)
    cb_admin_welcome(call)

# ═══════════════════════════════════════════════════════════════
# 🎯 نهاية Part 8
# ═══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════
# 📢 فحص الاشتراك الإجباري
# ═══════════════════════════════════════════════════════════════

def check_subscription(user_id):
    """فحص الاشتراك في القنوات الإجبارية
       يرجّع: (ok: bool, missing: list)
    """
    if is_admin(user_id):
        return True, []

    channels = get_forced_channels(active_only=True)
    missing = []

    for ch in channels:
        ch_type = ch['type']

        # ── ① عام / ② خاص (Telegram) ──
        if ch_type in ('public', 'private'):
            try:
                chat_id = ch['chat_id']
                if ch_type == 'public' and not chat_id.startswith('@'):
                    chat_id = '@' + chat_id.lstrip('@')
                elif ch_type == 'private':
                    chat_id = int(chat_id)

                member = bot.get_chat_member(chat_id, user_id)
                if member.status in ['left', 'kicked']:
                    missing.append(ch)
            except Exception as ex:
                logger.warning(f"فشل فحص {ch['name']} ({ch['chat_id']}): {ex}")
                # لو فشل الفحص، نعتبره غير مشترك (أكثر أماناً)
                missing.append(ch)

        # ── ③ خارجي (External) ──
        elif ch_type == 'external':
            views = get_external_views(user_id, ch['id'])
            show_times = ch['show_times'] or 0
            # يظهر طالما عدد المشاهدات أقل من الحد
            if show_times > 0 and views < show_times:
                missing.append(ch)

    return len(missing) == 0, missing

# ═══════════════════════════════════════════════════════════════
# 📢 عرض رسالة الاشتراك الإجباري
# ═══════════════════════════════════════════════════════════════

def show_subscription_msg(user_id, chat_id, missing):
    """عرض قنوات الاشتراك الإجباري"""
    m = types.InlineKeyboardMarkup(row_width=1)

    text = (
        f"<blockquote>{e('lock','🔒')} "
        f"<b>{language_text(user_id, 'subscription_title')}</b></blockquote>\n\n"
        f"<blockquote>{language_text(user_id, 'subscription_body')}</blockquote>\n\n"
    )

    # زرار التحقق الرئيسي
    need_check = False

    for idx, ch in enumerate(missing, 1):
        ch_type = ch['type']
        name = ch['name']

        if ch_type == 'public':
            icon = "🌐"
            link = f"https://t.me/{ch['chat_id'].lstrip('@')}"
            text += f"<blockquote>{idx}. {icon} {name}</blockquote>\n"
            m.add(create_emoji_btn(f"{icon} {name}", url=link,
                                  emoji_id=E['link'], color='primary'))
            need_check = True

        elif ch_type == 'private':
            icon = "🔒"
            link = ch.get('invite_link') or "https://t.me"
            text += f"<blockquote>{idx}. {icon} {name}</blockquote>\n"
            m.add(create_emoji_btn(f"{icon} {name}", url=link,
                                  emoji_id=E['lock'], color='primary'))
            need_check = True

        elif ch_type == 'external':
            icon = "🔗"
            views = get_external_views(user_id, ch['id'])
            show_times = ch['show_times'] or 0
            remaining = max(0, show_times - views)

            remaining_text = language_text(
                user_id,
                "subscription_remaining",
                remaining=remaining,
                total=show_times,
            )
            text += f"<blockquote>{idx}. {icon} {name} ({remaining_text})</blockquote>\n"

            # زرار الرابط
            m.add(create_emoji_btn(f"{icon} {name}", url=ch['url'],
                                  emoji_id=E['link'], color='primary'))

            # زرار متابعة (يزيد العداد)
            follow_text = language_text(
                user_id,
                "subscription_follow",
                views=views,
                total=show_times,
            )
            m.add(create_emoji_btn(f"✅ {follow_text}",
                                  callback=f"ext_follow_{ch['id']}",
                                  emoji_id=E['check'], color='success'))

            # لو skip مفعّل، زرار تخطي
            if ch.get('skip_enabled'):
                m.add(create_emoji_btn(f"⏭ {language_text(user_id, 'subscription_skip')}",
                                      callback=f"ext_skip_{ch['id']}",
                                      emoji_id=E['arrow'], color='danger'))

    # زرار التحقق
    if need_check:
        m.add(create_emoji_btn(f"✅ {language_text(user_id, 'subscription_check')}",
                              callback="check_sub",
                              emoji_id=E['check'], color='success'))

    try:
        bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')
    except Exception as ex:
        logger.error(f"show_subscription_msg: {ex}")

# ═══════════════════════════════════════════════════════════════
# ✅ التحقق من الاشتراك
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data == "check_sub")
def cb_check_sub(call):
    user_id = call.from_user.id
    ok, missing = check_subscription(user_id)

    if ok:
        bot.answer_callback_query(
            call.id,
            f"✅ {language_text(user_id, 'subscription_verified')}",
            show_alert=True,
        )
        try:
            bot.delete_message(call.message.chat.id, call.message.id)
        except:
            pass
        welcome(user_id, call.message.chat.id, call.from_user.first_name or "مستخدم")
    else:
        bot.answer_callback_query(call.id,
            f"❌ {language_text(user_id, 'subscription_incomplete', count=len(missing))}",
            show_alert=True)

# ═══════════════════════════════════════════════════════════════
# 🔗 الاشتراك الخارجي - متابعة / تخطي
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data.startswith("ext_follow_"))
def cb_ext_follow(call):
    """المستخدم ضغط متابعة على اشتراك خارجي"""
    try:
        ch_id = int(call.data.replace("ext_follow_", ""))
        user_id = call.from_user.id

        ch = get_forced_channel(ch_id)
        if not ch or ch['type'] != 'external':
            bot.answer_callback_query(
                call.id, f"❌ {language_text(user_id, 'channel_missing')}")
            return

        current = get_external_views(user_id, ch_id)
        show_times = ch['show_times'] or 0

        # زيادة العداد لو لسه
        if current < show_times:
            increment_external_views(user_id, ch_id)
            new = get_external_views(user_id, ch_id)
            bot.answer_callback_query(call.id,
                f"✅ {language_text(user_id, 'subscription_progress', views=new, total=show_times)}",
                show_alert=False)
        else:
            bot.answer_callback_query(
                call.id, f"✅ {language_text(user_id, 'subscription_complete')}",
                show_alert=False)

        # تحديث الرسالة
        ok, missing = check_subscription(user_id)
        if ok:
            try:
                bot.delete_message(call.message.chat.id, call.message.id)
            except:
                pass
            welcome(user_id, call.message.chat.id, call.from_user.first_name or "مستخدم")
        else:
            show_subscription_msg(user_id, call.message.chat.id, missing)

    except Exception as ex:
        logger.error(f"cb_ext_follow: {ex}")
        bot.answer_callback_query(
            call.id, f"❌ {language_text(call.from_user.id, 'generic_error')}")

@bot.callback_query_handler(func=lambda c: c.data.startswith("ext_skip_"))
def cb_ext_skip(call):
    """المستخدم ضغط تخطي على اشتراك خارجي"""
    try:
        ch_id = int(call.data.replace("ext_skip_", ""))
        user_id = call.from_user.id

        ch = get_forced_channel(ch_id)
        if not ch or ch['type'] != 'external' or not ch.get('skip_enabled'):
            bot.answer_callback_query(
                call.id,
                f"❌ {language_text(user_id, 'subscription_skip_not_allowed')}",
                show_alert=True,
            )
            return

        # نزيد العداد للحد الأقصى
        show_times = ch['show_times'] or 0
        current = get_external_views(user_id, ch_id)
        while current < show_times:
            increment_external_views(user_id, ch_id)
            current += 1

        bot.answer_callback_query(
            call.id, f"⏭ {language_text(user_id, 'subscription_skipped')}",
            show_alert=False)

        # تحديث
        ok, missing = check_subscription(user_id)
        if ok:
            try:
                bot.delete_message(call.message.chat.id, call.message.id)
            except:
                pass
            welcome(user_id, call.message.chat.id, call.from_user.first_name or "مستخدم")
        else:
            show_subscription_msg(user_id, call.message.chat.id, missing)

    except Exception as ex:
        logger.error(f"cb_ext_skip: {ex}")
        bot.answer_callback_query(
            call.id, f"❌ {language_text(call.from_user.id, 'generic_error')}")

# ═══════════════════════════════════════════════════════════════
# 🖼 استقبال صورة الترحيب
# ═══════════════════════════════════════════════════════════════

@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    user_id = message.from_user.id
    state = user_states.get(user_id)

    if not captcha_is_verified(user_id) and not is_admin(user_id):
        return

    if state == 'waiting_broadcast' and is_admin(user_id):
        _bc_stage(message)
        return

    # ── صورة الترحيب ──
    if state == 'waiting_welcome_photo' and is_admin(user_id):
        try:
            file_id = message.photo[-1].file_id
            set_setting('welcome_photo', file_id)
            user_states.pop(user_id, None)
            bot.reply_to(message,
                f"<blockquote>{e('check','✅')} <b>صورة الترحيب اتحفظت</b></blockquote>",
                parse_mode='HTML')
            log_activity(user_id, "set_welcome_photo", "")
        except Exception as ex:
            bot.reply_to(message, f"❌ حصل غلط: {ex}")
        return

    bot.reply_to(message, "اكتب /start عشان تبدأ")

# ═══════════════════════════════════════════════════════════════
# 🧙 معالج الإضافة خطوة بخطوة (رجوع / إلغاء / معاينة) + إدارة المستخدمين
# ═══════════════════════════════════════════════════════════════

from html import escape as _esc

WZ = {}   # user_id -> حالة المعالج
WZ_USER_KINDS = {'redeem'}   # معالجات مسموحة للمستخدم العادي

def _wz_allowed(uid, st):
    return is_admin(uid) or st['kind'] in WZ_USER_KINDS

_WZ_TR = {
    'back':   {'ar': "رجوع", 'en': "Back", 'ru': "Назад", 'fr': "Retour"},
    'cancel': {'ar': "إلغاء", 'en': "Cancel", 'ru': "Отмена", 'fr': "Annuler"},
    'step':   {'ar': "الخطوة", 'en': "Step", 'ru': "Шаг", 'fr': "Étape"},
    'cancelled': {'ar': "❌ اتلغت العملية", 'en': "❌ Cancelled", 'ru': "❌ Отменено", 'fr': "❌ Annulé"},
}

def _wzt(uid, key):
    lang = (get_user_language(uid) or 'ar')
    return _WZ_TR[key].get(lang) or _WZ_TR[key]['en']

def _wz_txt(x, uid):
    return x(uid) if callable(x) else x

def _fmt_user(uid):
    u = get_user(uid) or {}
    return f"{u.get('first_name') or '?'} ({uid})"

def _wz_user(t, d):
    try:
        uid = int(t.replace(" ", ""))
    except ValueError:
        raise ValueError("ابعت ID رقمي صحيح")
    if not get_user(uid):
        raise ValueError("المستخدم ده مش موجود في البوت")
    return uid

def _wz_user_ban(t, d):
    uid = _wz_user(t, d)
    if is_admin(uid):
        raise ValueError("مينفعش تحظر أدمن")
    if is_banned(uid):
        raise ValueError("المستخدم محظور بالفعل")
    return uid

def _wz_user_unban(t, d):
    uid = _wz_user(t, d)
    if not is_banned(uid):
        raise ValueError("المستخدم ده مش محظور")
    return uid

def _wz_user_sub(t, d):
    uid = _wz_user(t, d)
    if get_points(uid) <= 0:
        raise ValueError("رصيد المستخدم صفر")
    return uid

def _wz_reason(t, d):
    return "قرار الأدمن" if t.strip() in ("-", "") else t.strip()[:200]

def _wz_pos_int(maxv=10**9, what="الرقم"):
    def p(t, d):
        try:
            v = int(t.strip())
        except ValueError:
            raise ValueError(f"{what} لازم يكون رقم صحيح")
        if v <= 0:
            raise ValueError(f"{what} لازم يكون أكبر من صفر")
        if v > maxv:
            raise ValueError(f"{what} كبير أوي (الحد {maxv})")
        return v
    return p

def _wz_sub_amount(t, d):
    v = _wz_pos_int(1_000_000, "عدد النقاط")(t, d)
    cur = get_points(d['user_id'])
    if v > cur:
        raise ValueError(f"رصيد المستخدم {cur} نقطة بس")
    return v

def _wz_name(t, d):
    t = t.strip()
    if not t or len(t) > 64:
        raise ValueError("الاسم لازم يكون من 1 إلى 64 حرف")
    return t

def _wz_public_username(t, d):
    t = t.strip()
    if not re.match(r'^@[A-Za-z0-9_]{4,32}$', t):
        raise ValueError("اليوزر لازم يبدأ بـ @ (مثال: @NewsChannel)")
    try:
        bot.get_chat(t)
    except Exception as ex:
        raise ValueError(f"مش قادر أوصل للقناة (لازم البوت يكون أدمن): {str(ex)[:120]}")
    return t

def _wz_private_chat_id(t, d):
    try:
        cid = int(t.strip())
    except ValueError:
        raise ValueError("ChatID لازم يكون رقم (مثال: -1001234567890)")
    try:
        bot.get_chat(cid)
    except Exception as ex:
        raise ValueError(f"مش قادر أوصل للقناة (لازم البوت يكون أدمن): {str(ex)[:120]}")
    return cid

def _wz_link(t, d):
    t = t.strip()
    if not t.startswith("http"):
        raise ValueError("الرابط لازم يبدأ بـ http")
    return t

def _wz_yesno(v):
    return "✅ مسموح" if v else "❌ ممنوع"

# ── نهايات التنفيذ ──
def _fin_ban(aid, d):
    ban_user(d['user_id'], d.get('reason') or "قرار الأدمن")
    log_activity(aid, "admin_ban", f"{d['user_id']} | {d.get('reason')}")
    safe_send(d['user_id'], "🚫 تم حظرك من استخدام البوت.")
    return f"🚫 تم حظر {_esc(_fmt_user(d['user_id']))}"

def _fin_unban(aid, d):
    unban_user(d['user_id'])
    log_activity(aid, "admin_unban", f"{d['user_id']}")
    safe_send(d['user_id'], "✅ تم فك الحظر عنك. تقدر تستخدم البوت تاني.")
    return f"✅ تم فك حظر {_esc(_fmt_user(d['user_id']))}"

def _fin_addpts(aid, d):
    add_points(d['user_id'], d['amount'], f"أدمن {aid}")
    safe_send(d['user_id'], f"⭐ اتضاف {d['amount']} نقطة لرصيدك. رصيدك الآن: {get_points(d['user_id'])}")
    return f"⭐ اتضاف {d['amount']} نقطة لـ {_esc(_fmt_user(d['user_id']))}\nالرصيد الآن: {get_points(d['user_id'])}"

def _fin_subpts(aid, d):
    if not deduct_points(d['user_id'], d['amount'], f"أدمن {aid}"):
        return "❌ الرصيد مش كفاية"
    safe_send(d['user_id'], f"➖ اتخصم {d['amount']} نقطة من رصيدك. رصيدك الآن: {get_points(d['user_id'])}")
    return f"➖ اتخصم {d['amount']} نقطة من {_esc(_fmt_user(d['user_id']))}\nالرصيد الآن: {get_points(d['user_id'])}"

def _fin_star_pkg(aid, d):
    add_star_package(d['name'], d['points'], d['stars'])
    return f"✅ باكدج النجوم اتضاف: {_esc(d['name'])}"

def _fin_upload_pkg(aid, d):
    add_upload_package(d['name'], d['days'], d['points'])
    return f"✅ باكدج الرفع اتضاف: {_esc(d['name'])}"

def _fin_forced_public(aid, d):
    add_public_channel(d['name'], d['chat_id'])
    return f"✅ القناة العامة اتضافت: {_esc(d['name'])}"

def _fin_forced_private(aid, d):
    add_private_channel(d['name'], d['chat_id'], d['invite'])
    return f"✅ القناة الخاصة اتضافت: {_esc(d['name'])}"

def _fin_forced_external(aid, d):
    add_external_channel(d['name'], d['url'], d['times'], d['skip'])
    return f"✅ الاشتراك الخارجي اتضاف: {_esc(d['name'])}"

WZ_KINDS = {
    'ban': {'title': "🚫 حظر مستخدم", 'finish': _fin_ban, 'steps': [
        {'key': 'user_id', 'label': 'المستخدم', 'prompt': "ابعت <b>ID المستخدم</b>", 'parse': _wz_user_ban, 'fmt': _fmt_user},
        {'key': 'reason', 'label': 'السبب', 'prompt': "ابعت <b>سبب الحظر</b> (أو ابعت <code>-</code> للتخطي)", 'parse': _wz_reason},
    ]},
    'unban': {'title': "✅ فك حظر مستخدم", 'finish': _fin_unban, 'steps': [
        {'key': 'user_id', 'label': 'المستخدم', 'prompt': "ابعت <b>ID المستخدم</b> المحظور", 'parse': _wz_user_unban, 'fmt': _fmt_user},
    ]},
    'addpts': {'title': "⭐ إضافة نقاط", 'finish': _fin_addpts, 'steps': [
        {'key': 'user_id', 'label': 'المستخدم', 'prompt': "ابعت <b>ID المستخدم</b>", 'parse': _wz_user, 'fmt': _fmt_user},
        {'key': 'amount', 'label': 'النقاط', 'prompt': "ابعت <b>عدد النقاط</b> اللي هتتضاف", 'parse': _wz_pos_int(1_000_000, "عدد النقاط")},
    ]},
    'subpts': {'title': "➖ خصم نقاط", 'finish': _fin_subpts, 'steps': [
        {'key': 'user_id', 'label': 'المستخدم', 'prompt': "ابعت <b>ID المستخدم</b>", 'parse': _wz_user_sub, 'fmt': _fmt_user},
        {'key': 'amount', 'label': 'النقاط', 'prompt': "ابعت <b>عدد النقاط</b> اللي هتتخصم", 'parse': _wz_sub_amount},
    ]},
    'star_pkg': {'title': "⭐ إضافة باكدج نجوم", 'finish': _fin_star_pkg, 'steps': [
        {'key': 'name', 'label': 'الاسم', 'prompt': "ابعت <b>اسم الباكدج</b>", 'hint': "باكدج ذهبي", 'parse': _wz_name},
        {'key': 'points', 'label': 'النقاط', 'prompt': "ابعت <b>عدد النقاط</b> اللي المستخدم هياخدها", 'hint': "50", 'parse': _wz_pos_int(1_000_000, "النقاط")},
        {'key': 'stars', 'label': 'النجوم', 'prompt': "ابعت <b>سعر الباكدج بالنجوم</b>", 'hint': "40", 'parse': _wz_pos_int(100_000, "النجوم")},
    ]},
    'upload_pkg': {'title': "💰 إضافة باكدج رفع", 'finish': _fin_upload_pkg, 'steps': [
        {'key': 'name', 'label': 'الاسم', 'prompt': "ابعت <b>اسم الباكدج</b>", 'hint': "يوم كامل", 'parse': _wz_name},
        {'key': 'days', 'label': 'الأيام', 'prompt': "ابعت <b>عدد الأيام</b>", 'hint': "1", 'parse': _wz_pos_int(3650, "الأيام")},
        {'key': 'points', 'label': 'النقاط', 'prompt': "ابعت <b>سعر الباكدج بالنقاط</b>", 'hint': "2", 'parse': _wz_pos_int(1_000_000, "النقاط")},
    ]},
    'forced_public': {'title': "🌐 إضافة قناة عامة", 'finish': _fin_forced_public, 'steps': [
        {'key': 'name', 'label': 'الاسم', 'prompt': "ابعت <b>اسم القناة</b> (اللي هيظهر للمستخدم)", 'hint': "قناة الأخبار", 'parse': _wz_name},
        {'key': 'chat_id', 'label': 'اليوزر', 'prompt': "ابعت <b>يوزر القناة</b>\n⚠️ لازم البوت يكون أدمن فيها", 'hint': "@NewsChannel", 'parse': _wz_public_username},
    ]},
    'forced_private': {'title': "🔒 إضافة قناة خاصة", 'finish': _fin_forced_private, 'steps': [
        {'key': 'name', 'label': 'الاسم', 'prompt': "ابعت <b>اسم القناة</b>", 'hint': "قناة VIP", 'parse': _wz_name},
        {'key': 'chat_id', 'label': 'ChatID', 'prompt': "ابعت <b>ChatID</b> بتاع القناة\n⚠️ لازم البوت يكون أدمن فيها", 'hint': "-1001234567890", 'parse': _wz_private_chat_id},
        {'key': 'invite', 'label': 'رابط الدعوة', 'prompt': "ابعت <b>رابط الدعوة</b>", 'hint': "https://t.me/+AbCdEf", 'parse': _wz_link},
    ]},
    'forced_external': {'title': "🔗 إضافة اشتراك خارجي", 'finish': _fin_forced_external, 'steps': [
        {'key': 'name', 'label': 'الاسم', 'prompt': "ابعت <b>اسم الاشتراك</b>", 'hint': "قناة اليوتيوب", 'parse': _wz_name},
        {'key': 'url', 'label': 'الرابط', 'prompt': "ابعت <b>الرابط</b>", 'hint': "https://youtube.com/@x", 'parse': _wz_link},
        {'key': 'times', 'label': 'عدد الظهور', 'prompt': "ابعت <b>عدد مرات الظهور</b> للمستخدم", 'hint': "5", 'parse': _wz_pos_int(1000, "عدد الظهور")},
        {'key': 'skip', 'label': 'التخطي', 'prompt': "<b>المستخدم يقدر يتخطى الاشتراك؟</b>", 'choices': [("✅ مسموح", 1), ("❌ ممنوع", 0)], 'fmt': _wz_yesno},
    ]},
}

def _wz_val(s, v):
    f = s.get('fmt')
    return _esc(str(f(v) if f else v))

def _wz_render(uid, error=None):
    st = WZ.get(uid)
    if not st:
        return
    k = WZ_KINDS[st['kind']]
    steps = k['steps']
    i = st['step']
    n = len(steps)
    title = _wz_txt(k['title'], uid)
    step_word = _wzt(uid, 'step')

    done = ""
    for s in steps:
        if s['key'] in st['data']:
            done += f"✅ <b>{_wz_txt(s['label'], uid)}:</b> {_wz_val(s, st['data'][s['key']])}\n"

    m = types.InlineKeyboardMarkup(row_width=2)
    if i < n:
        s = steps[i]
        text = f"<blockquote><b>{title}</b> — {step_word} {i + 1}/{n}</blockquote>\n\n"
        if done:
            text += f"<blockquote>{done.rstrip()}</blockquote>\n\n"
        text += f"<blockquote>{_wz_txt(s['prompt'], uid)}</blockquote>"
        if s.get('hint'):
            text += f"\n<blockquote>مثال: <code>{_esc(s['hint'])}</code></blockquote>"
        if error:
            text += f"\n\n<blockquote>❌ {_esc(error)}</blockquote>"
        if s.get('choices'):
            m.row(*[create_emoji_btn(_wz_txt(lbl, uid), callback=f"wz_pick_{val}", color=get_btn_color('wz_choice')) for lbl, val in s['choices']])
    else:
        text = f"<blockquote><b>{title}</b> — 👁 معاينة</blockquote>\n\n"
        text += f"<blockquote>{done.rstrip()}</blockquote>\n\n"
        text += "<blockquote>راجع البيانات، وبعدين اضغط تأكيد.</blockquote>"
        m.add(create_emoji_btn("تأكيد", callback="wz_ok", emoji_id=E['check'], color=get_btn_color('confirm')))
    m.row(
        create_emoji_btn(_wzt(uid, 'back'), callback="wz_back", emoji_id=E['arrow'], color=get_btn_color('back')),
        create_emoji_btn(_wzt(uid, 'cancel'), callback="wz_cancel", emoji_id=E['cross'], color=get_btn_color('cancel')),
    )
    _wz_show(uid, text, m)

def _wz_show(uid, text, markup):
    st = WZ.get(uid)
    if not st:
        return
    chat, msg = st['chat'], st['msg']
    for fn in (bot.edit_message_caption, bot.edit_message_text):
        try:
            if fn is bot.edit_message_caption:
                fn(chat_id=chat, message_id=msg, caption=text, reply_markup=markup, parse_mode='HTML')
            else:
                fn(text, chat, msg, reply_markup=markup, parse_mode='HTML')
            return
        except Exception as ex:
            if 'not modified' in str(ex).lower():
                return
    try:
        try:
            bot.delete_message(chat, msg)
        except Exception:
            pass
        sent = bot.send_message(chat, text, reply_markup=markup, parse_mode='HTML')
        st['msg'] = sent.message_id
    except Exception as ex:
        logger.error(f"wizard show: {ex}")

def wz_start(call, kind, prefill=None, parent='admin_users'):
    uid = call.from_user.id
    user_states.pop(uid, None)
    steps = WZ_KINDS[kind]['steps']
    data = dict(prefill or {})
    step = 0
    while step < len(steps) and steps[step]['key'] in data:
        step += 1
    data['_uid'] = uid
    WZ[uid] = {'kind': kind, 'step': step, 'min': step, 'data': data, 'parent': parent,
               'chat': call.message.chat.id, 'msg': call.message.id}
    _wz_render(uid)
    bot.answer_callback_query(call.id)

def _wz_leave(call, st):
    p = st['parent']
    call.data = p
    if p.startswith('usr_v_'):
        cb_user_card(call)
    elif p == 'admin_forced':
        cb_admin_forced(call)
    elif p == 'admin_packages':
        cb_admin_packages(call)
    elif p == 'admin_upload_pkgs':
        cb_admin_upload_pkgs(call)
    elif p == 'admin_codes':
        cb_admin_codes(call)
    elif p.startswith('code_v_'):
        cb_code_card(call)
    elif p == 'admin_gift':
        cb_admin_gift(call)
    elif p == 'back_main':
        cb_back_main(call)
    else:
        cb_admin_users(call)

def _wz_expired(call):
    bot.answer_callback_query(call.id, "⌛ الجلسة انتهت، افتح اللوحة من جديد", show_alert=True)

def wz_on_text(message):
    uid = message.from_user.id
    st = WZ.get(uid)
    if not st:
        return
    text = (message.text or "").strip()
    try:
        bot.delete_message(message.chat.id, message.message_id)
    except Exception:
        pass
    if text.lower() in ('/cancel', 'الغاء', 'إلغاء'):
        WZ.pop(uid, None)
        m = types.InlineKeyboardMarkup()
        m.add(create_emoji_btn(_wzt(uid, 'back'), callback=st['parent'], emoji_id=E['arrow'], color=get_btn_color('back')))
        WZ[uid] = st
        _wz_show(uid, f"<blockquote>{_wzt(uid, 'cancelled')}</blockquote>", m)
        WZ.pop(uid, None)
        return
    steps = WZ_KINDS[st['kind']]['steps']
    if st['step'] >= len(steps):
        return
    s = steps[st['step']]
    if s.get('choices'):
        _wz_render(uid, error="اختار من الأزرار اللي تحت")
        return
    try:
        val = s['parse'](text, st['data'])
    except ValueError as ex:
        _wz_render(uid, error=str(ex))
        return
    st['data'][s['key']] = val
    st['step'] += 1
    if WZ_KINDS[st['kind']].get('no_preview') and st['step'] >= len(steps):
        _wz_do_finish(uid)
        return
    _wz_render(uid)

@bot.callback_query_handler(func=lambda c: c.data == "wz_back")
def cb_wz_back(call):
    uid = call.from_user.id
    st = WZ.get(uid)
    if not st or not _wz_allowed(uid, st):
        return _wz_expired(call)
    if st['step'] <= st['min']:
        WZ.pop(uid, None)
        return _wz_leave(call, st)
    steps = WZ_KINDS[st['kind']]['steps']
    st['step'] -= 1
    st['data'].pop(steps[st['step']]['key'], None)
    _wz_render(uid)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "wz_cancel")
def cb_wz_cancel(call):
    uid = call.from_user.id
    st = WZ.pop(uid, None)
    if not st or not _wz_allowed(uid, st):
        return _wz_expired(call)
    _wz_leave(call, st)

@bot.callback_query_handler(func=lambda c: c.data.startswith("wz_pick_"))
def cb_wz_pick(call):
    uid = call.from_user.id
    st = WZ.get(uid)
    if not st or not _wz_allowed(uid, st):
        return _wz_expired(call)
    steps = WZ_KINDS[st['kind']]['steps']
    if st['step'] >= len(steps) or not steps[st['step']].get('choices'):
        return bot.answer_callback_query(call.id)
    s = steps[st['step']]
    try:
        val = int(call.data.replace("wz_pick_", ""))
    except ValueError:
        return bot.answer_callback_query(call.id)
    if val not in [v for _, v in s['choices']]:
        return bot.answer_callback_query(call.id)
    st['data'][s['key']] = val
    st['step'] += 1
    _wz_render(uid)
    bot.answer_callback_query(call.id)

def _wz_do_finish(uid):
    st = WZ.pop(uid, None)
    if not st:
        return
    k = WZ_KINDS[st['kind']]
    try:
        result = k['finish'](uid, st['data'])
    except Exception as ex:
        logger.error(f"wizard finish {st['kind']}: {ex}", exc_info=True)
        result = f"❌ {_esc(str(ex)[:200])}"
    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn(_wzt(uid, 'back'), callback=st['parent'], emoji_id=E['arrow'], color=get_btn_color('back')))
    _wz_show(uid, f"<blockquote>{result}</blockquote>", m)

@bot.callback_query_handler(func=lambda c: c.data == "wz_ok")
def cb_wz_ok(call):
    uid = call.from_user.id
    st = WZ.get(uid)
    if not st or not _wz_allowed(uid, st):
        return _wz_expired(call)
    if st['step'] < len(WZ_KINDS[st['kind']]['steps']):
        return bot.answer_callback_query(call.id)
    _wz_do_finish(uid)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "wz_noop")
def cb_wz_noop(call):
    bot.answer_callback_query(call.id)

# ── نقاط الدخول (إضافة باكدجات/اشتراك إجباري) ──
def _wz_admin_entry(kind, parent):
    def h(call):
        if not is_admin(call.from_user.id):
            return
        wz_start(call, kind, parent=parent)
    return h

for _cb, _kind, _parent in [
    ("forced_add_public", "forced_public", "admin_forced"),
    ("forced_add_private", "forced_private", "admin_forced"),
    ("forced_add_external", "forced_external", "admin_forced"),
    ("pkg_add", "star_pkg", "admin_packages"),
    ("upkg_add", "upload_pkg", "admin_upload_pkgs"),
]:
    bot.callback_query_handler(func=(lambda data: (lambda c: c.data == data))(_cb))(_wz_admin_entry(_kind, _parent))

# ── المستخدمين: قائمة بصفحات + كارت مستخدم ──
USERS_PAGE_SIZE = 8

@bot.callback_query_handler(func=lambda c: c.data.startswith("wz_new_"))
def cb_wz_new(call):
    if not is_admin(call.from_user.id):
        return
    kind = call.data.replace("wz_new_", "")
    parents = {'ban': 'admin_users', 'unban': 'admin_users', 'addpts': 'admin_users', 'subpts': 'admin_users',
               'code1': 'admin_codes', 'codesN': 'admin_codes',
               'gift_pts': 'admin_gift', 'gift_hrs': 'admin_gift'}
    if kind in WZ_KINDS and kind in parents:
        wz_start(call, kind, parent=parents[kind])

def _user_card_text(u):
    status = "🚫 محظور" if u['is_banned'] else "✅ نشط"
    text = (f"<blockquote>{e('people','👤')} <b>{_esc(str(u.get('first_name') or '?'))}</b></blockquote>\n\n"
            f"<blockquote>"
            f"<b>ID:</b> <code>{u['user_id']}</code>\n"
            f"<b>اليوزر:</b> {('@' + u['username']) if u.get('username') else '—'}\n"
            f"<b>النقاط:</b> ⭐ {u.get('points') or 0}\n"
            f"<b>الحالة:</b> {status}\n")
    if u['is_banned'] and u.get('ban_reason'):
        text += f"<b>سبب الحظر:</b> {_esc(str(u['ban_reason']))}\n"
    text += f"<b>التحذيرات:</b> {u.get('warn_count') or 0}\n"
    text += f"<b>انضم:</b> {_esc(str(u.get('joined_at') or '—'))}</blockquote>"
    return text

@bot.callback_query_handler(func=lambda c: c.data.startswith("usr_v_"))
def cb_user_card(call):
    if not is_admin(call.from_user.id):
        return
    try:
        uid = int(call.data.replace("usr_v_", ""))
    except ValueError:
        return
    u = get_user(uid)
    if not u:
        bot.answer_callback_query(call.id, "❌ المستخدم مش موجود", show_alert=True)
        return
    m = types.InlineKeyboardMarkup(row_width=2)
    if u['is_banned']:
        m.add(create_emoji_btn("فك الحظر", callback=f"wz_u_unban_{uid}", emoji_id=E['unlock'], color=get_btn_color('users_unban')))
    else:
        m.add(create_emoji_btn("حظر", callback=f"wz_u_ban_{uid}", emoji_id=E['lock'], color=get_btn_color('users_ban')))
    m.row(
        create_emoji_btn("إضافة نقاط", callback=f"wz_u_addpts_{uid}", emoji_id=E['star'], color=get_btn_color('users_addpts')),
        create_emoji_btn("خصم نقاط", callback=f"wz_u_subpts_{uid}", emoji_id=E['cross'], color=get_btn_color('users_subpts')),
    )
    m.add(create_emoji_btn("رجوع", callback="admin_users", emoji_id=E['arrow'], color=get_btn_color('back')))
    edit_message(call.message.chat.id, call.message.id, _user_card_text(u), reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("wz_u_"))
def cb_wz_user_action(call):
    if not is_admin(call.from_user.id):
        return
    try:
        _, _, kind, uid = call.data.split("_", 3)
        uid = int(uid)
    except ValueError:
        return
    if kind in ('ban', 'unban', 'addpts', 'subpts') and get_user(uid):
        wz_start(call, kind, prefill={'user_id': uid}, parent=f"usr_v_{uid}")


# ═══════════════════════════════════════════════════════════════
# 🎁 الهدية اليومية + 🎟 الأكواد + 💻 معلومات النظام وأدواته
# ═══════════════════════════════════════════════════════════════

import gc as _gc

# ── ترجمات رسائل المستخدم ──
_FT = {
    'btn_daily': {'ar': "الهدية اليومية", 'en': "Daily Gift", 'ru': "Ежедневный подарок", 'fr': "Cadeau quotidien"},
    'btn_redeem': {'ar': "استخدام كود", 'en': "Redeem Code", 'ru': "Ввести код", 'fr': "Utiliser un code"},
    'btn_claim': {'ar': "استلام الهدية", 'en': "Claim Gift", 'ru': "Получить подарок", 'fr': "Récupérer"},
    'gift_title': {'ar': "الهدية اليومية", 'en': "Daily Gift", 'ru': "Ежедневный подарок", 'fr': "Cadeau quotidien"},
    'gift_ready': {'ar': "هديتك جاهزة: <b>{pts}</b> نقطة 🎁", 'en': "Your gift is ready: <b>{pts}</b> points 🎁",
                   'ru': "Ваш подарок готов: <b>{pts}</b> баллов 🎁", 'fr': "Votre cadeau est prêt : <b>{pts}</b> points 🎁"},
    'gift_wait': {'ar': "استلمت هديتك النهارده ✅\nتقدر تستلم الجاية بعد: <b>{t}</b>", 'en': "Already claimed ✅\nNext gift in: <b>{t}</b>",
                  'ru': "Уже получено ✅\nСледующий подарок через: <b>{t}</b>", 'fr': "Déjà récupéré ✅\nProchain cadeau dans : <b>{t}</b>"},
    'gift_done': {'ar': "🎉 اتضاف <b>{pts}</b> نقطة لرصيدك!\nرصيدك الآن: <b>{bal}</b>", 'en': "🎉 <b>{pts}</b> points added!\nBalance: <b>{bal}</b>",
                  'ru': "🎉 Добавлено <b>{pts}</b> баллов!\nБаланс: <b>{bal}</b>", 'fr': "🎉 <b>{pts}</b> points ajoutés !\nSolde : <b>{bal}</b>"},
    'gift_off': {'ar': "الهدية اليومية متوقفة حالياً.", 'en': "Daily gift is currently disabled.",
                 'ru': "Ежедневный подарок временно отключён.", 'fr': "Le cadeau quotidien est désactivé."},
    'redeem_title': {'ar': "🎟 استخدام كود", 'en': "🎟 Redeem Code", 'ru': "🎟 Ввод кода", 'fr': "🎟 Utiliser un code"},
    'redeem_label': {'ar': "الكود", 'en': "Code", 'ru': "Код", 'fr': "Code"},
    'redeem_prompt': {'ar': "ابعت <b>الكود</b>", 'en': "Send the <b>code</b>", 'ru': "Отправьте <b>код</b>", 'fr': "Envoyez le <b>code</b>"},
    'err_invalid': {'ar': "الكود غير صحيح", 'en': "Invalid code", 'ru': "Неверный код", 'fr': "Code invalide"},
    'err_expired': {'ar': "الكود منتهي", 'en': "Code expired", 'ru': "Срок кода истёк", 'fr': "Code expiré"},
    'err_used_up': {'ar': "الكود خلص عدد استخداماته", 'en': "Code fully used", 'ru': "Код исчерпан", 'fr': "Code épuisé"},
    'err_already': {'ar': "انت استخدمت الكود ده قبل كده", 'en': "You already used this code", 'ru': "Вы уже использовали этот код", 'fr': "Vous avez déjà utilisé ce code"},
    'err_disabled': {'ar': "الكود متوقف", 'en': "Code disabled", 'ru': "Код отключён", 'fr': "Code désactivé"},
    'redeem_ok': {'ar': "✅ اتضاف <b>{pts}</b> نقطة لرصيدك!\nرصيدك الآن: <b>{bal}</b>", 'en': "✅ <b>{pts}</b> points added!\nBalance: <b>{bal}</b>",
                  'ru': "✅ Добавлено <b>{pts}</b> баллов!\nБаланс: <b>{bal}</b>", 'fr': "✅ <b>{pts}</b> points ajoutés !\nSolde : <b>{bal}</b>"},
    'h': {'ar': "س", 'en': "h", 'ru': "ч", 'fr': "h"},
    'm': {'ar': "د", 'en': "m", 'ru': "мин", 'fr': "min"},
}

def _T(uid, key, **kw):
    lang = get_user_language(uid) or 'ar'
    d = _FT[key]
    return (d.get(lang) or d['en']).format(**kw)

def _fmt_secs(uid, secs):
    secs = max(0, int(secs))
    h, r = divmod(secs, 3600)
    mn = r // 60
    return f"{h}{_T(uid, 'h')} {mn}{_T(uid, 'm')}"

# ═══════════════ 🎁 الهدية اليومية ═══════════════
_GIFT_LOCK = threading.Lock()

def gift_cfg():
    def _i(k, d):
        try:
            return int(get_setting(k, str(d)))
        except (TypeError, ValueError):
            return d
    return {'points': _i('daily_gift_points', 5), 'hours': max(1, _i('daily_gift_hours', 24)),
            'enabled': get_setting('daily_gift_enabled', '1') == '1'}

def gift_remaining(uid):
    """ثواني متبقية لحد ما يقدر يستلم (0 = جاهزة)"""
    row = db_query("SELECT last_claim FROM daily_gifts WHERE user_id=?", (uid,), "one")
    if not row or not row['last_claim']:
        return 0
    try:
        last = datetime.fromisoformat(row['last_claim'])
    except ValueError:
        return 0
    left = gift_cfg()['hours'] * 3600 - (datetime.now() - last).total_seconds()
    return max(0, int(left))

def gift_claim(uid):
    """يرجّع (True, points) أو (False, ثواني_متبقية)"""
    with _GIFT_LOCK:
        left = gift_remaining(uid)
        if left > 0:
            return False, left
        pts = gift_cfg()['points']
        db_execute("""INSERT INTO daily_gifts (user_id, last_claim, total) VALUES (?, ?, ?)
                      ON CONFLICT(user_id) DO UPDATE SET last_claim=excluded.last_claim, total=total+excluded.total""",
                   (uid, datetime.now().isoformat(), pts))
        add_points(uid, pts, "هدية يومية")
        return True, pts

def _gift_screen(call):
    uid = call.from_user.id
    cfg = gift_cfg()
    m = types.InlineKeyboardMarkup(row_width=1)
    title = f"<blockquote>{e('gift','🎁')} <b>{_T(uid, 'gift_title')}</b></blockquote>\n\n"
    if not cfg['enabled']:
        body = _T(uid, 'gift_off')
    else:
        left = gift_remaining(uid)
        if left > 0:
            body = _T(uid, 'gift_wait', t=_fmt_secs(uid, left))
        else:
            body = _T(uid, 'gift_ready', pts=cfg['points'])
            m.add(create_emoji_btn(_T(uid, 'btn_claim'), callback="daily_claim", emoji_id=E['gift'], color=get_btn_color('gift_claim')))
    m.add(create_emoji_btn(_wzt(uid, 'back'), callback="back_main", emoji_id=E['arrow'], color=get_btn_color('back')))
    edit_message(call.message.chat.id, call.message.id, title + f"<blockquote>{body}</blockquote>", reply_markup=m)

@bot.callback_query_handler(func=lambda c: c.data == "daily_gift")
def cb_daily_gift(call):
    _gift_screen(call)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "daily_claim")
def cb_daily_claim(call):
    uid = call.from_user.id
    if not gift_cfg()['enabled']:
        _gift_screen(call)
        return bot.answer_callback_query(call.id)
    ok, val = gift_claim(uid)
    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn(_wzt(uid, 'back'), callback="back_main", emoji_id=E['arrow'], color=get_btn_color('back')))
    title = f"<blockquote>{e('gift','🎁')} <b>{_T(uid, 'gift_title')}</b></blockquote>\n\n"
    if ok:
        body = _T(uid, 'gift_done', pts=val, bal=get_points(uid))
    else:
        body = _T(uid, 'gift_wait', t=_fmt_secs(uid, val))
    edit_message(call.message.chat.id, call.message.id, title + f"<blockquote>{body}</blockquote>", reply_markup=m)
    bot.answer_callback_query(call.id)

# ── إعدادات الهدية للأدمن ──
def _fin_gift_pts(aid, d):
    set_setting('daily_gift_points', d['points'])
    return f"✅ الهدية اليومية بقت <b>{d['points']}</b> نقطة"

def _fin_gift_hrs(aid, d):
    set_setting('daily_gift_hours', d['hours'])
    return f"✅ مدة الانتظار بين الهدايا بقت <b>{d['hours']}</b> ساعة"

@bot.callback_query_handler(func=lambda c: c.data in ("admin_gift", "admin_gift_toggle"))
def cb_admin_gift(call):
    if not is_admin(call.from_user.id):
        return
    if call.data == "admin_gift_toggle":
        set_setting('daily_gift_enabled', '0' if gift_cfg()['enabled'] else '1')
    cfg = gift_cfg()
    total_claims = db_query("SELECT COUNT(*) FROM daily_gifts", (), "val") or 0
    total_pts = db_query("SELECT COALESCE(SUM(total),0) FROM daily_gifts", (), "val") or 0
    text = (f"<blockquote>{e('gift','🎁')} <b>الهدية اليومية</b></blockquote>\n\n"
            f"<blockquote>"
            f"<b>الحالة:</b> {'🟢 شغالة' if cfg['enabled'] else '🔴 متوقفة'}\n"
            f"<b>عدد النقاط:</b> ⭐ {cfg['points']}\n"
            f"<b>المدة بين الهدايا:</b> {cfg['hours']} ساعة\n"
            f"<b>مستخدمين استلموا:</b> {total_claims}\n"
            f"<b>مجموع النقاط الموزعة:</b> {total_pts}"
            f"</blockquote>")
    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(create_emoji_btn("تغيير النقاط", callback="wz_new_gift_pts", emoji_id=E['star'], color=get_btn_color('gift_set_points')),
          create_emoji_btn("تغيير المدة", callback="wz_new_gift_hrs", emoji_id=E['pencil'], color=get_btn_color('gift_set_hours')))
    m.add(create_emoji_btn("إيقاف الهدية" if cfg['enabled'] else "تفعيل الهدية", callback="admin_gift_toggle",
                           emoji_id=E['lock'] if cfg['enabled'] else E['unlock'],
                           color=get_btn_color('gift_disable') if cfg['enabled'] else get_btn_color('gift_enable')))
    m.add(create_emoji_btn("رجوع", callback="admin_panel", emoji_id=E['arrow'], color=get_btn_color('back')))
    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id)

# ═══════════════ 🎟 الأكواد ═══════════════
_CODE_LOCK = threading.Lock()
_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

def code_normalize(t):
    return re.sub(r'\s+', '', t or '').upper()

def code_generate():
    while True:
        c = "-".join("".join(secrets.choice(_CODE_ALPHABET) for _ in range(4)) for _ in range(3))
        if not db_query("SELECT 1 FROM codes WHERE code=?", (c,), "one"):
            return c

def code_check(uid, code):
    """يرجّع صف الكود أو يرفع ValueError برسالة مترجمة"""
    row = db_query("SELECT * FROM codes WHERE code=?", (code,), "one")
    if not row:
        raise ValueError(_T(uid, 'err_invalid'))
    if not row['active']:
        raise ValueError(_T(uid, 'err_disabled'))
    if row['expires_at']:
        try:
            if datetime.now() > datetime.fromisoformat(row['expires_at']):
                raise ValueError(_T(uid, 'err_expired'))
        except ValueError as ex:
            if str(ex) == _T(uid, 'err_expired'):
                raise
    if row['max_uses'] and row['used'] >= row['max_uses']:
        raise ValueError(_T(uid, 'err_used_up'))
    if db_query("SELECT 1 FROM code_uses WHERE code=? AND user_id=?", (code, uid), "one"):
        raise ValueError(_T(uid, 'err_already'))
    return row

def _wz_redeem_parse(t, d):
    code = code_normalize(t)
    code_check(d['_uid'], code)
    return code

def _fin_redeem(uid, d):
    with _CODE_LOCK:
        row = code_check(uid, d['code'])      # فحص تاني جوه القفل (سباق)
        db_execute("INSERT INTO code_uses (code, user_id, used_at) VALUES (?, ?, ?)",
                   (d['code'], uid, datetime.now().isoformat()))
        db_execute("UPDATE codes SET used = used + 1 WHERE code=?", (d['code'],))
        add_points(uid, row['points'], f"كود {d['code']}")
    log_activity(uid, "redeem_code", f"{d['code']} +{row['points']}")
    return _T(uid, 'redeem_ok', pts=row['points'], bal=get_points(uid))

@bot.callback_query_handler(func=lambda c: c.data == "redeem_code")
def cb_redeem_code(call):
    wz_start(call, 'redeem', parent='back_main')

# ── إنشاء أكواد (أدمن) ──
def _wz_code_name(t, d):
    t = t.strip()
    if t in ("-", ""):
        return "-"
    c = code_normalize(t)
    if not re.match(r'^[A-Z0-9_\-]{3,32}$', c):
        raise ValueError("الكود حروف إنجليزية وأرقام و - _ بس (3 إلى 32)")
    if db_query("SELECT 1 FROM codes WHERE code=?", (c,), "one"):
        raise ValueError("الكود ده موجود قبل كده")
    return c

def _wz_nonneg(maxv, what):
    def p(t, d):
        try:
            v = int(t.strip())
        except ValueError:
            raise ValueError(f"{what} لازم يكون رقم")
        if v < 0 or v > maxv:
            raise ValueError(f"{what} من 0 إلى {maxv}")
        return v
    return p

_UNITS = [
    (60,     ("m", "min", "mins", "minute", "minutes", "د", "دقيقة", "دقيقه", "دقايق", "دقائق")),
    (3600,   ("h", "hr", "hrs", "hour", "hours", "س", "ساعة", "ساعه", "ساعات")),
    (86400,  ("d", "day", "days", "ي", "يوم", "ايام", "أيام")),
    (604800, ("w", "week", "weeks", "اسبوع", "أسبوع", "اسابيع", "أسابيع")),
]

def _wz_duration(t, d):
    """بيقرا مدة زي: 30m / 12h / 7d / 2w / 3 ايام / 5 ساعات — الرقم لوحده = أيام — 0 = بدون انتهاء. بيرجّع ثواني"""
    s = t.strip().lower().replace("٠", "0")
    if s in ("0", "-", "بدون", "no", "none"):
        return 0
    m = re.match(r'^(\d+)\s*([^\d\s]*)$', s)
    if not m:
        raise ValueError("اكتب المدة زي: 30m أو 12h أو 7d أو 2w (أو رقم = أيام، أو 0 = بدون انتهاء)")
    n, unit = int(m.group(1)), m.group(2)
    mult = 86400
    if unit:
        for secs, names in _UNITS:
            if unit in names:
                mult = secs
                break
        else:
            raise ValueError("وحدة غير معروفة. استخدم m (دقايق) أو h (ساعات) أو d (أيام) أو w (أسابيع)")
    total = n * mult
    if total <= 0:
        return 0
    if total < 60:
        raise ValueError("أقل مدة دقيقة واحدة")
    if total > 3650 * 86400:
        raise ValueError("أقصى مدة 10 سنين")
    return total

def _fmt_dur(secs):
    secs = int(secs or 0)
    if secs <= 0:
        return "بدون انتهاء"
    for unit, word in ((86400, "يوم"), (3600, "ساعة"), (60, "دقيقة")):
        if secs % unit == 0:
            return f"{secs // unit} {word}"
    d, r = divmod(secs, 86400)
    h, r = divmod(r, 3600)
    return " ".join(x for x in (f"{d} يوم" if d else "", f"{h} ساعة" if h else "", f"{r // 60} دقيقة" if r // 60 else "") if x)

def _fmt_remaining(secs):
    secs = max(0, int(secs))
    d, r = divmod(secs, 86400)
    h, r = divmod(r, 3600)
    mn = r // 60
    parts = [f"{d} يوم" if d else "", f"{h} ساعة" if h else "", f"{mn} دقيقة" if (mn and not d) else ""]
    return " ".join(x for x in parts if x) or "أقل من دقيقة"

def _exp_iso(secs):
    return (datetime.now() + timedelta(seconds=secs)).isoformat() if secs else None

def _fin_code1(aid, d):
    code = d['code'] if d['code'] != "-" else code_generate()
    db_execute("""INSERT INTO codes (code, points, max_uses, used, expires_at, created_by, created_at, active)
                  VALUES (?, ?, ?, 0, ?, ?, ?, 1)""",
               (code, d['points'], d['max_uses'], _exp_iso(d['expire']), aid, datetime.now().isoformat()))
    log_activity(aid, "code_created", f"{code} {d['points']}")
    return (f"✅ <b>اتعمل الكود</b>\n\n<code>{code}</code>\n\n"
            f"⭐ {d['points']} نقطة\n👥 {d['max_uses'] or 'بدون حد'} مستخدم\n⏳ {_fmt_dur(d['expire'])}")

def _fin_codesN(aid, d):
    codes = []
    for _ in range(d['count']):
        c = code_generate()
        db_execute("""INSERT INTO codes (code, points, max_uses, used, expires_at, created_by, created_at, active)
                      VALUES (?, ?, ?, 0, ?, ?, ?, 1)""",
                   (c, d['points'], d['max_uses'], _exp_iso(d['expire']), aid, datetime.now().isoformat()))
        codes.append(c)
    log_activity(aid, "codes_bulk", f"{d['count']} x {d['points']}")
    lines = "\n".join(f"<code>{c}</code>" for c in codes)
    return (f"✅ <b>اتعمل {len(codes)} كود</b>\n⭐ {d['points']} نقطة | 👥 {d['max_uses'] or 'بدون حد'} مستخدم لكل كود | ⏳ {_fmt_dur(d['expire'])}\n\n{lines}")


def _code_hdr(uid):
    c = (WZ.get(uid) or {}).get('data', {}).get('code', '')
    return f"<b>الكود:</b> <code>{c}</code>\n\n"

def _wz_code_uses_edit(t, d):
    v = _wz_nonneg(1_000_000, "عدد المستخدمين")(t, d)
    row = db_query("SELECT used FROM codes WHERE code=?", (d['code'],), "one")
    if row and v and v < row['used']:
        raise ValueError(f"الكود اتستخدم {row['used']} مرة، فالحد لازم يكون {row['used']} أو أكتر (أو 0 = بدون حد)")
    return v

def _fin_code_exp(aid, d):
    db_execute("UPDATE codes SET expires_at=? WHERE code=?", (_exp_iso(d['expire']), d['code']))
    log_activity(aid, "code_exp", f"{d['code']} {d['expire']}")
    return f"✅ مدة الكود <code>{d['code']}</code> بقت: <b>{_fmt_dur(d['expire'])}</b>" + ("" if not d['expire'] else " (من دلوقتي)")

def _fin_code_uses(aid, d):
    db_execute("UPDATE codes SET max_uses=? WHERE code=?", (d['max_uses'], d['code']))
    log_activity(aid, "code_uses", f"{d['code']} {d['max_uses']}")
    return f"✅ عدد المستخدمين للكود <code>{d['code']}</code> بقى: <b>{d['max_uses'] or 'بدون حد'}</b>"

WZ_KINDS.update({
    'redeem': {'title': lambda uid: _T(uid, 'redeem_title'), 'finish': _fin_redeem, 'no_preview': True, 'steps': [
        {'key': 'code', 'label': lambda uid: _T(uid, 'redeem_label'), 'prompt': lambda uid: _T(uid, 'redeem_prompt'),
         'parse': _wz_redeem_parse},
    ]},
    'code1': {'title': "🎟 إنشاء كود", 'finish': _fin_code1, 'steps': [
        {'key': 'code', 'label': 'الكود', 'prompt': "ابعت <b>اسم الكود</b> (أو <code>-</code> لتوليد كود عشوائي)", 'hint': "WELCOME50",
         'parse': _wz_code_name, 'fmt': lambda v: "🎲 عشوائي" if v == "-" else v},
        {'key': 'points', 'label': 'النقاط', 'prompt': "ابعت <b>عدد النقاط</b> اللي الكود هيدّيها", 'hint': "20",
         'parse': _wz_pos_int(1_000_000, "النقاط")},
        {'key': 'max_uses', 'label': 'عدد الاستخدامات', 'prompt': "ابعت <b>أقصى عدد استخدامات</b> (<code>0</code> = بدون حد)", 'hint': "100",
         'parse': _wz_nonneg(1_000_000, "عدد الاستخدامات"), 'fmt': lambda v: v or "بدون حد"},
        {'key': 'expire', 'label': 'مدة الصلاحية',
         'prompt': "ابعت <b>مدة صلاحية الكود</b>\nدقايق <code>30m</code> | ساعات <code>12h</code> | أيام <code>7d</code> | أسابيع <code>2w</code>\n(رقم لوحده = أيام، و <code>0</code> = بدون انتهاء)",
         'hint': "7d", 'parse': _wz_duration, 'fmt': _fmt_dur},
    ]},
    'codesN': {'title': "📦 إنشاء عدة أكواد", 'finish': _fin_codesN, 'steps': [
        {'key': 'points', 'label': 'النقاط', 'prompt': "ابعت <b>نقاط كل كود</b>", 'hint': "10", 'parse': _wz_pos_int(1_000_000, "النقاط")},
        {'key': 'count', 'label': 'عدد الأكواد', 'prompt': "ابعت <b>عدد الأكواد</b> اللي هتتعمل", 'hint': "10", 'parse': _wz_pos_int(100, "العدد")},
        {'key': 'max_uses', 'label': 'مستخدمين لكل كود', 'prompt': "ابعت <b>عدد المستخدمين</b> اللي يقدروا يستخدموا <b>كل كود</b> (<code>0</code> = بدون حد)", 'hint': "1",
         'parse': _wz_nonneg(1_000_000, "عدد المستخدمين"), 'fmt': lambda v: v or "بدون حد"},
        {'key': 'expire', 'label': 'مدة الصلاحية',
         'prompt': "ابعت <b>مدة صلاحية الكود</b>\nدقايق <code>30m</code> | ساعات <code>12h</code> | أيام <code>7d</code> | أسابيع <code>2w</code>\n(رقم لوحده = أيام، و <code>0</code> = بدون انتهاء)",
         'hint': "7d", 'parse': _wz_duration, 'fmt': _fmt_dur},
    ]},
    'code_exp': {'title': "⏳ تعديل مدة الكود", 'finish': _fin_code_exp, 'steps': [
        {'key': 'expire', 'label': 'المدة الجديدة',
         'prompt': lambda uid: _code_hdr(uid) + "ابعت <b>المدة الجديدة</b> (بتتحسب من دلوقتي)\nدقايق <code>30m</code> | ساعات <code>12h</code> | أيام <code>7d</code> | أسابيع <code>2w</code>\n(<code>0</code> = بدون انتهاء)",
         'hint': "3d", 'parse': _wz_duration, 'fmt': _fmt_dur},
    ]},
    'code_uses': {'title': "👥 تعديل عدد المستخدمين", 'finish': _fin_code_uses, 'steps': [
        {'key': 'max_uses', 'label': 'عدد المستخدمين',
         'prompt': lambda uid: _code_hdr(uid) + "ابعت <b>أقصى عدد مستخدمين</b> للكود (<code>0</code> = بدون حد)", 'hint': "50",
         'parse': _wz_code_uses_edit, 'fmt': lambda v: v or "بدون حد"},
    ]},
    'gift_pts': {'title': "🎁 نقاط الهدية اليومية", 'finish': _fin_gift_pts, 'steps': [
        {'key': 'points', 'label': 'النقاط',
         'prompt': lambda uid: f"ابعت <b>عدد نقاط الهدية اليومية</b>\n(الحالي: {gift_cfg()['points']})", 'hint': "5",
         'parse': _wz_pos_int(100_000, "النقاط")},
    ]},
    'gift_hrs': {'title': "⏱ مدة الهدية اليومية", 'finish': _fin_gift_hrs, 'steps': [
        {'key': 'hours', 'label': 'الساعات',
         'prompt': lambda uid: f"ابعت <b>عدد الساعات</b> بين كل هدية والتانية\n(الحالي: {gift_cfg()['hours']})", 'hint': "24",
         'parse': _wz_pos_int(720, "الساعات")},
    ]},
})

CODES_PAGE_SIZE = 6

def _code_status(r):
    if not r['active']:
        return "⚪"
    if r['max_uses'] and r['used'] >= r['max_uses']:
        return "🔴"
    if r['expires_at']:
        try:
            if datetime.now() > datetime.fromisoformat(r['expires_at']):
                return "🔴"
        except ValueError:
            pass
    return "🟢"

@bot.callback_query_handler(func=lambda c: c.data == "admin_codes" or c.data.startswith("admin_codes_p_"))
def cb_admin_codes(call):
    if not is_admin(call.from_user.id):
        return
    page = 0
    if call.data.startswith("admin_codes_p_"):
        try:
            page = int(call.data.replace("admin_codes_p_", ""))
        except ValueError:
            page = 0
    total = db_query("SELECT COUNT(*) FROM codes", (), "val") or 0
    pages = max(1, -(-total // CODES_PAGE_SIZE))
    page = max(0, min(page, pages - 1))
    rows = db_query("SELECT * FROM codes ORDER BY created_at DESC LIMIT ? OFFSET ?",
                    (CODES_PAGE_SIZE, page * CODES_PAGE_SIZE))
    text = (f"<blockquote>{e('gift','🎟')} <b>الأكواد</b> — {total} كود</blockquote>\n\n"
            f"<blockquote>🟢 شغال | 🔴 منتهي/خلص | ⚪ متوقف</blockquote>")
    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(create_emoji_btn("كود جديد", callback="wz_new_code1", emoji_id=E['check'], color=get_btn_color('codes_new')),
          create_emoji_btn("عدة أكواد", callback="wz_new_codesN", emoji_id=E['star'], color=get_btn_color('codes_bulk')))
    for r in rows:
        m.add(create_emoji_btn(f"{_code_status(r)} {r['code']} | ⭐{r['points']} | {r['used']}/{r['max_uses'] or '∞'}",
                               callback=f"code_v_{r['code']}",
                               color=get_btn_color('list_item' if _code_status(r) == '🟢' else 'list_item_off')))
    if pages > 1:
        nav = []
        if page > 0:
            nav.append(create_emoji_btn("السابق", callback=f"admin_codes_p_{page - 1}", color=get_btn_color('page_nav')))
        nav.append(create_emoji_btn(f"{page + 1}/{pages}", callback="wz_noop", color=get_btn_color('page_nav')))
        if page < pages - 1:
            nav.append(create_emoji_btn("التالي", callback=f"admin_codes_p_{page + 1}", color=get_btn_color('page_nav')))
        m.row(*nav)
    m.add(create_emoji_btn("رجوع", callback="admin_panel", emoji_id=E['arrow'], color=get_btn_color('back')))
    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith(("code_v_", "code_t_", "code_d_", "code_dy_")))
def cb_code_card(call):
    if not is_admin(call.from_user.id):
        return
    action, code = None, ""
    for pre in ("code_dy_", "code_d_", "code_t_", "code_v_"):
        if call.data.startswith(pre):
            action, code = pre, call.data[len(pre):]
            break
    row = db_query("SELECT * FROM codes WHERE code=?", (code,), "one")
    if not row:
        bot.answer_callback_query(call.id, "❌ الكود مش موجود", show_alert=True)
        return
    if action == "code_t_":
        db_execute("UPDATE codes SET active=? WHERE code=?", (0 if row['active'] else 1, code))
        row = db_query("SELECT * FROM codes WHERE code=?", (code,), "one")
    elif action == "code_d_":
        m = types.InlineKeyboardMarkup()
        m.row(create_emoji_btn("أيوه احذف", callback=f"code_dy_{code}", emoji_id=E['trash'], color=get_btn_color('codes_delete')),
              create_emoji_btn("إلغاء", callback=f"code_v_{code}", emoji_id=E['cross'], color=get_btn_color('cancel')))
        edit_message(call.message.chat.id, call.message.id,
                     f"<blockquote>⚠️ تحذف الكود <code>{code}</code>؟</blockquote>", reply_markup=m)
        return bot.answer_callback_query(call.id)
    elif action == "code_dy_":
        db_execute("DELETE FROM code_uses WHERE code=?", (code,))
        db_execute("DELETE FROM codes WHERE code=?", (code,))
        call.data = "admin_codes"
        return cb_admin_codes(call)

    exp = row['expires_at'][:16].replace("T", " ") if row['expires_at'] else "بدون انتهاء"
    rem_txt = ""
    if row['expires_at']:
        try:
            left = (datetime.fromisoformat(row['expires_at']) - datetime.now()).total_seconds()
            rem_txt = f"\n<b>المتبقي:</b> {_fmt_remaining(left)}" if left > 0 else "\n<b>المتبقي:</b> ⛔ منتهي"
        except ValueError:
            pass
    text = (f"<blockquote>{e('gift','🎟')} <b>كود</b></blockquote>\n\n"
            f"<blockquote><b>الكود:</b> <code>{row['code']}</code>\n"
            f"<b>الحالة:</b> {_code_status(row)} {'شغال' if row['active'] else 'متوقف'}\n"
            f"<b>النقاط:</b> ⭐ {row['points']}\n"
            f"<b>المستخدمين:</b> {row['used']}/{row['max_uses'] or '∞'}"
            f"{(' (باقي ' + str(row['max_uses'] - row['used']) + ')') if row['max_uses'] else ''}\n"
            f"<b>ينتهي:</b> {exp}{rem_txt}</blockquote>")
    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(create_emoji_btn("إيقاف" if row['active'] else "تفعيل", callback=f"code_t_{code}",
                           emoji_id=E['lock'] if row['active'] else E['unlock'],
                           color=get_btn_color('codes_disable') if row['active'] else get_btn_color('codes_enable')),
          create_emoji_btn("حذف", callback=f"code_d_{code}", emoji_id=E['trash'], color=get_btn_color('codes_delete')))
    m.row(create_emoji_btn("تعديل المدة", callback=f"wz_c_exp_{code}", emoji_id=E['pencil'], color=get_btn_color('codes_edit_exp')),
          create_emoji_btn("تعديل المستخدمين", callback=f"wz_c_uses_{code}", emoji_id=E['people'], color=get_btn_color('codes_edit_uses')))
    m.add(create_emoji_btn("رجوع", callback="admin_codes", emoji_id=E['arrow'], color=get_btn_color('back')))
    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith(("wz_c_exp_", "wz_c_uses_")))
def cb_wz_code_edit(call):
    if not is_admin(call.from_user.id):
        return
    kind, code = ("code_exp", call.data[len("wz_c_exp_"):]) if call.data.startswith("wz_c_exp_") else ("code_uses", call.data[len("wz_c_uses_"):])
    if not db_query("SELECT 1 FROM codes WHERE code=?", (code,), "one"):
        bot.answer_callback_query(call.id, "❌ الكود مش موجود", show_alert=True)
        return
    wz_start(call, kind, prefill={'code': code}, parent=f"code_v_{code}")

# ═══════════════ 💻 معلومات النظام وأدواته ═══════════════
_ipinfo = {'t': 0, 'data': None}

def _get_ipinfo():
    if _ipinfo['data'] and time.time() - _ipinfo['t'] < 600:
        return _ipinfo['data']
    data = None
    try:
        r = requests.get("http://ip-api.com/json/?fields=status,country,regionName,city,isp,query", timeout=4).json()
        if r.get('status') == 'success':
            data = r
    except Exception:
        pass
    if not data:
        try:
            ip = requests.get("https://api.ipify.org", timeout=4).text.strip()
            data = {'query': ip}
        except Exception:
            data = {}
    _ipinfo.update(t=time.time(), data=data)
    return data

def _dir_size(path, limit=50000):
    total, n = 0, 0
    stack = [path]
    while stack and n < limit:
        try:
            with os.scandir(stack.pop()) as it:
                for ent in it:
                    n += 1
                    try:
                        if ent.is_symlink():
                            continue
                        if ent.is_dir(follow_symlinks=False):
                            stack.append(ent.path)
                        else:
                            total += ent.stat(follow_symlinks=False).st_size
                    except OSError:
                        pass
        except OSError:
            pass
    return total

def _gb(x):
    return f"{x / (1024 ** 3):.1f}"

def _mb(x):
    return f"{x / (1024 ** 2):.0f}"

def _sys_kb():
    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(create_emoji_btn("تحديث", callback="admin_system", emoji_id=E['check'], color=get_btn_color('sys_refresh')),
          create_emoji_btn("تنظيف الرامات", callback="sys_clean_ram", emoji_id=E['fire'], color=get_btn_color('sys_ram')))
    m.row(create_emoji_btn("ملفات مؤقتة", callback="sys_clean_tmp", emoji_id=E['trash'], color=get_btn_color('sys_tmp')),
          create_emoji_btn("تنظيف اللوجات", callback="sys_clean_logs", emoji_id=E['trash'], color=get_btn_color('sys_logs')))
    m.row(create_emoji_btn("أكبر استهلاك", callback="sys_top", emoji_id=E['chart'], color=get_btn_color('sys_top')),
          create_emoji_btn("إعادة تشغيل", callback="sys_restart", emoji_id=E['warning'], color=get_btn_color('sys_restart')))
    m.add(create_emoji_btn("رجوع", callback="admin_panel", emoji_id=E['arrow'], color=get_btn_color('back')))
    return m

def _sys_back_kb():
    m = types.InlineKeyboardMarkup()
    m.add(create_emoji_btn("رجوع", callback="admin_system", emoji_id=E['arrow'], color=get_btn_color('back')))
    return m

@bot.callback_query_handler(func=lambda c: c.data == "admin_system")
def cb_admin_system(call):
    if not is_admin(call.from_user.id):
        return
    import platform
    bot.answer_callback_query(call.id)
    per = psutil.cpu_percent(interval=0.5, percpu=True)
    cpu_total = sum(per) / max(1, len(per))
    logical = psutil.cpu_count(logical=True) or len(per)
    physical = psutil.cpu_count(logical=False) or logical
    try:
        freq = psutil.cpu_freq()
        freq_s = f"{freq.current:.0f} MHz" if freq else "—"
    except Exception:
        freq_s = "—"
    try:
        load = " / ".join(f"{x:.2f}" for x in os.getloadavg())
    except Exception:
        load = "—"
    mem = psutil.virtual_memory()
    sw = psutil.swap_memory()
    try:
        disk = psutil.disk_usage(os.path.abspath("."))
    except Exception:
        disk = psutil.disk_usage('/')
    users_size = _dir_size(UPLOAD_DIR)
    proc = psutil.Process()
    ip = _get_ipinfo()
    place = " - ".join(x for x in (ip.get('country'), ip.get('regionName'), ip.get('city')) if x) or "غير متاح"
    uname = platform.uname()
    boot = datetime.now() - datetime.fromtimestamp(proc.create_time())
    cores_line = " ".join(f"{p:.0f}%" for p in per) if len(per) <= 16 else f"{len(per)} نواة"

    text = (
        f"<blockquote>{e('server','💻')} <b>معلومات النظام</b></blockquote>\n\n"
        f"<blockquote>"
        f"🌍 <b>الموقع:</b> {_esc(place)}\n"
        f"🌐 <b>IP:</b> <code>{_esc(str(ip.get('query', 'غير متاح')))}</code>\n"
        f"🏢 <b>المزود:</b> {_esc(str(ip.get('isp', '—')))}"
        f"</blockquote>\n\n"
        f"<blockquote>"
        f"🧠 <b>CPU:</b> {cpu_total:.0f}% | {freq_s}\n"
        f"⚙️ <b>Cores:</b> {physical} فعلي / {logical} منطقي\n"
        f"📊 <b>الأنوية:</b> {cores_line}\n"
        f"📈 <b>Load:</b> {load}"
        f"</blockquote>\n\n"
        f"<blockquote>"
        f"💾 <b>RAM:</b> {_gb(mem.used)}/{_gb(mem.total)} GB ({mem.percent}%)\n"
        f"✅ <b>متاح:</b> {_gb(mem.available)} GB\n"
        f"🔁 <b>Swap:</b> {_gb(sw.used)}/{_gb(sw.total)} GB"
        f"</blockquote>\n\n"
        f"<blockquote>"
        f"💽 <b>التخزين:</b> {_gb(disk.used)}/{_gb(disk.total)} GB ({disk.percent}%)\n"
        f"🆓 <b>فاضي:</b> {_gb(disk.free)} GB\n"
        f"📁 <b>ملفات المستخدمين:</b> {_mb(users_size)} MB"
        f"</blockquote>\n\n"
        f"<blockquote>"
        f"🤖 <b>البوت:</b> {_mb(proc.memory_info().rss)} MB | {proc.num_threads()} thread\n"
        f"▶️ <b>سكربتات شغالة:</b> {len(bot_scripts)}\n"
        f"⏱ <b>تشغيل البوت:</b> {str(boot).split('.')[0]}\n"
        f"🖥 <b>OS:</b> {uname.system} {uname.release} | Python {platform.python_version()}"
        f"</blockquote>"
    )
    edit_message(call.message.chat.id, call.message.id, text, reply_markup=_sys_kb())

def _sys_result(call, text):
    edit_message(call.message.chat.id, call.message.id, f"<blockquote>{text}</blockquote>", reply_markup=_sys_back_kb())

@bot.callback_query_handler(func=lambda c: c.data == "sys_clean_ram")
def cb_sys_clean_ram(call):
    if not is_admin(call.from_user.id):
        return
    bot.answer_callback_query(call.id, "🧹 جاري التنظيف...")
    proc = psutil.Process()
    before_rss = proc.memory_info().rss
    before_avail = psutil.virtual_memory().available
    for _ in range(3):
        _gc.collect()
    try:
        import ctypes
        ctypes.CDLL("libc.so.6").malloc_trim(0)        # بيرجّع الذاكرة الفاضية لنظام التشغيل
    except Exception:
        pass
    dropped = False
    try:
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            os.sync()
            with open("/proc/sys/vm/drop_caches", "w") as f:
                f.write("1")
            dropped = True
    except Exception:
        pass
    after_rss = proc.memory_info().rss
    after_avail = psutil.virtual_memory().available
    freed_bot = max(0, before_rss - after_rss)
    gained = max(0, after_avail - before_avail)
    _sys_result(call,
        f"🧹 <b>تم تنظيف الرامات</b>\n\n"
        f"🤖 البوت: {_mb(before_rss)} → {_mb(after_rss)} MB (وفّر {_mb(freed_bot)} MB)\n"
        f"💾 المتاح في السيرفر: +{_mb(gained)} MB\n"
        f"🗂 كاش النظام: {'اتمسح' if dropped else 'مش متاح (محتاج root)'}")

@bot.callback_query_handler(func=lambda c: c.data == "sys_clean_tmp")
def cb_sys_clean_tmp(call):
    if not is_admin(call.from_user.id):
        return
    bot.answer_callback_query(call.id, "🗑 جاري التنظيف...")
    freed, count = 0, 0
    cutoff = time.time() - 3600
    # 1) ملفات tmp القديمة بتاعتنا
    tmpdir = tempfile.gettempdir()
    try:
        for name in os.listdir(tmpdir):
            p = os.path.join(tmpdir, name)
            try:
                st = os.lstat(p)
                if hasattr(os, "getuid") and st.st_uid != os.getuid():
                    continue
                if st.st_mtime > cutoff:
                    continue
                size = _dir_size(p) if os.path.isdir(p) and not os.path.islink(p) else st.st_size
                if os.path.isdir(p) and not os.path.islink(p):
                    shutil.rmtree(p, ignore_errors=True)
                else:
                    os.remove(p)
                freed += size
                count += 1
            except OSError:
                pass
    except OSError:
        pass
    # 2) مجلدات .tmp الخاصة بالمستخدمين + __pycache__
    try:
        for root, dirs, files in os.walk(UPLOAD_DIR):
            for d in list(dirs):
                if d in ("__pycache__", ".tmp"):
                    p = os.path.join(root, d)
                    if os.path.islink(p):
                        continue
                    try:
                        if d == ".tmp" and os.path.getmtime(p) > cutoff:
                            continue
                        freed += _dir_size(p)
                        shutil.rmtree(p, ignore_errors=True)
                        count += 1
                    except OSError:
                        pass
                    dirs.remove(d)
    except Exception:
        pass
    _sys_result(call, f"🗑 <b>تم تنظيف الملفات المؤقتة</b>\n\n🧾 عناصر اتمسحت: {count}\n💽 مساحة اتحررت: {_mb(freed)} MB")

@bot.callback_query_handler(func=lambda c: c.data == "sys_clean_logs")
def cb_sys_clean_logs(call):
    if not is_admin(call.from_user.id):
        return
    bot.answer_callback_query(call.id, "📜 جاري التنظيف...")
    running = set()
    for info in list(bot_scripts.values()):
        running.add((str(info.get('owner_id')), os.path.splitext(info.get('file_name', ''))[0]))
    freed, count = 0, 0
    limit = MAX_LOG_SIZE_KB * 1024
    try:
        for uid_dir in os.listdir(UPLOAD_DIR):
            folder = os.path.join(UPLOAD_DIR, uid_dir)
            if not os.path.isdir(folder) or os.path.islink(folder):
                continue
            for name in os.listdir(folder):
                if not name.endswith(".log"):
                    continue
                p = os.path.join(folder, name)
                try:
                    if os.path.islink(p) or (uid_dir, name[:-4]) in running:
                        continue
                    size = os.path.getsize(p)
                    if size > limit:
                        os.remove(p)
                        freed += size
                        count += 1
                except OSError:
                    pass
    except OSError:
        pass
    _sys_result(call, f"📜 <b>تم تنظيف اللوجات</b>\n\nاتمسح {count} لوج (أكبر من {MAX_LOG_SIZE_KB}KB وسكربتها واقف)\n💽 مساحة اتحررت: {_mb(freed)} MB")

@bot.callback_query_handler(func=lambda c: c.data == "sys_top")
def cb_sys_top(call):
    if not is_admin(call.from_user.id):
        return
    bot.answer_callback_query(call.id)
    by_pid = {}
    for info in list(bot_scripts.values()):
        p = info.get('process')
        if p is not None and hasattr(p, 'pid'):
            by_pid[p.pid] = info
    rows = []
    try:
        me = psutil.Process()
        procs = [me] + me.children(recursive=True)
        for pr in procs:
            try:
                rss = pr.memory_info().rss
                cpu = pr.cpu_percent(interval=None)
                rows.append((rss, pr.pid, cpu))
            except psutil.Error:
                pass
    except Exception:
        pass
    rows.sort(reverse=True)
    lines = []
    for rss, pid, cpu in rows[:8]:
        if pid == os.getpid():
            who = "🤖 البوت نفسه"
        elif pid in by_pid:
            inf = by_pid[pid]
            who = f"📄 {_esc(str(inf.get('file_name')))} (<code>{inf.get('owner_id')}</code>)"
        else:
            who = f"⚙️ PID {pid}"
        lines.append(f"{who} — <b>{_mb(rss)} MB</b>")
    body = "\n".join(lines) if lines else "مفيش بيانات"
    _sys_result(call, f"📈 <b>أكبر استهلاك للرامات</b>\n\n{body}")

@bot.callback_query_handler(func=lambda c: c.data == "sys_restart")
def cb_sys_restart(call):
    if not is_owner(call.from_user.id):
        bot.answer_callback_query(call.id, "⛔ للمالك بس", show_alert=True)
        return
    m = types.InlineKeyboardMarkup()
    m.row(create_emoji_btn("أيوه، أعد التشغيل", callback="sys_restart_yes", emoji_id=E['check'], color=get_btn_color('sys_restart')),
          create_emoji_btn("إلغاء", callback="admin_system", emoji_id=E['cross'], color=get_btn_color('cancel')))
    edit_message(call.message.chat.id, call.message.id,
                 f"<blockquote>⚠️ <b>إعادة تشغيل البوت؟</b>\n\nهيتوقف كل السكربتات الشغالة ({len(bot_scripts)}) والمستخدمين لازم يشغّلوها تاني.</blockquote>",
                 reply_markup=m)
    bot.answer_callback_query(call.id)

def _do_restart():
    for info in list(bot_scripts.values()):
        try:
            kill_process_tree(info)
        except Exception:
            pass
    os.execv(sys.executable, [sys.executable] + sys.argv)

@bot.callback_query_handler(func=lambda c: c.data == "sys_restart_yes")
def cb_sys_restart_yes(call):
    if not is_owner(call.from_user.id):
        return
    bot.answer_callback_query(call.id, "♻️ جاري إعادة التشغيل...")
    edit_message(call.message.chat.id, call.message.id, "<blockquote>♻️ <b>البوت بيعيد التشغيل... ثواني</b></blockquote>")
    log_activity(call.from_user.id, "bot_restart", "from admin panel")
    threading.Timer(1.5, _do_restart).start()


# ═══════════════════════════════════════════════════════════════
# 🎯 معالج الرسائل النصية (كل الحالات)
# ═══════════════════════════════════════════════════════════════

@bot.message_handler(func=lambda m: True, content_types=['text'])
def handle_text(message):
    user_id = message.from_user.id
    if not captcha_is_verified(user_id) and not is_admin(user_id):
        return

    if user_id in WZ and _wz_allowed(user_id, WZ[user_id]):
        wz_on_text(message)
        return

    state = user_states.get(user_id)
    text = (message.text or "").strip()

    # إلغاء
    if text.lower() in ['/cancel', 'الغاء', 'إلغاء']:
        user_states.pop(user_id, None)
        bot.reply_to(message, "❌ اتلغى")
        return

    if not state:
        bot.reply_to(message,
            f"<blockquote>اكتب /start عشان تبدأ</blockquote>",
            parse_mode='HTML')
        return

    # 🔑 تغيير توكن بوت جوه ملف
    if isinstance(state, str) and state.startswith('change_token|'):
        handle_change_token_input(message, state)
        return

    if isinstance(state, str) and state.startswith('ai_repair|'):
        handle_ai_repair_input(message, state)
        return

    if isinstance(state, str) and state.startswith('update_file|'):
        bot.reply_to(message,
            "<blockquote>⚠️ <b>يرجى إرسال ملف البوت الفردي المحدث كملف (Document) وليس نصاً</b>\n"
            "📌 التحديث متاح لملف بوت فردي فقط (.py, .js, .php) ويتم خصم 1 نقطة عند الرفع.\n"
            "أو أرسل /cancel للإلغاء.</blockquote>",
            parse_mode='HTML')
        return

    # ═══════════════════════════════════════════
    # 📢 البث الجماعي
    # ═══════════════════════════════════════════
    if state == 'waiting_broadcast':
        if is_admin(user_id):
            _bc_stage(message)
        return

    # ═══════════════════════════════════════════
    # ⭐ إضافة باكدج نجوم
    # ═══════════════════════════════════════════
    elif state == 'add_star_pkg':
        if not is_admin(user_id):
            return
        try:
            parts = [p.strip() for p in text.split("|")]
            if len(parts) != 3:
                raise ValueError("الصيغة: اسم | نقاط | نجوم")
            name = parts[0]
            points = int(parts[1])
            stars = int(parts[2])
            if points <= 0 or stars <= 0:
                raise ValueError("الأرقام لازم تكون موجبة")
            add_star_package(name, points, stars)
            user_states.pop(user_id, None)
            bot.reply_to(message,
                f"<blockquote>{e('check','✅')} <b>الباكدج اتضاف</b></blockquote>\n\n"
                f"<blockquote>"
                f"<b>الاسم:</b> {name}\n"
                f"<b>النقاط:</b> {points}\n"
                f"<b>النجوم:</b> {stars}"
                f"</blockquote>",
                parse_mode='HTML')
        except ValueError as ex:
            bot.reply_to(message, f"❌ حصل غلط: {ex}")

    # ═══════════════════════════════════════════
    # ✏️ تعديل باكدج نجوم
    # ═══════════════════════════════════════════
    elif state.startswith('edit_star_pkg_'):
        if not is_admin(user_id):
            return
        try:
            pkg_id = int(state.replace('edit_star_pkg_', ''))
            parts = [p.strip() for p in text.split("|")]
            if len(parts) != 3:
                raise ValueError("الصيغة: اسم | نقاط | نجوم")

            kwargs = {}
            if parts[0] != '-':
                kwargs['name'] = parts[0]
            if parts[1] != '-':
                kwargs['points'] = int(parts[1])
            if parts[2] != '-':
                kwargs['stars'] = int(parts[2])

            if kwargs:
                update_star_package(pkg_id, **kwargs)

            user_states.pop(user_id, None)
            bot.reply_to(message, "✅ اتعدّل")
        except ValueError as ex:
            bot.reply_to(message, f"❌ حصل غلط: {ex}")

    # ═══════════════════════════════════════════
    # 💰 إضافة باكدج رفع
    # ═══════════════════════════════════════════
    elif state == 'add_upload_pkg':
        if not is_admin(user_id):
            return
        try:
            parts = [p.strip() for p in text.split("|")]
            if len(parts) != 3:
                raise ValueError("الصيغة: اسم | أيام | نقاط")
            name = parts[0]
            days = int(parts[1])
            points = int(parts[2])
            if days <= 0 or points <= 0:
                raise ValueError("الأرقام لازم تكون موجبة")
            add_upload_package(name, days, points)
            user_states.pop(user_id, None)
            bot.reply_to(message,
                f"<blockquote>{e('check','✅')} <b>باكدج الرفع اتضاف</b></blockquote>\n\n"
                f"<blockquote>"
                f"<b>الاسم:</b> {name}\n"
                f"<b>الأيام:</b> {days}\n"
                f"<b>النقاط:</b> {points}"
                f"</blockquote>",
                parse_mode='HTML')
        except ValueError as ex:
            bot.reply_to(message, f"❌ حصل غلط: {ex}")

    # ═══════════════════════════════════════════
    # ✏️ تعديل باكدج رفع
    # ═══════════════════════════════════════════
    elif state.startswith('edit_upload_pkg_'):
        if not is_admin(user_id):
            return
        try:
            pkg_id = int(state.replace('edit_upload_pkg_', ''))
            parts = [p.strip() for p in text.split("|")]
            if len(parts) != 3:
                raise ValueError("الصيغة: اسم | أيام | نقاط")

            kwargs = {}
            if parts[0] != '-':
                kwargs['name'] = parts[0]
            if parts[1] != '-':
                kwargs['days'] = int(parts[1])
            if parts[2] != '-':
                kwargs['points'] = int(parts[2])

            if kwargs:
                update_upload_package(pkg_id, **kwargs)

            user_states.pop(user_id, None)
            bot.reply_to(message, "✅ اتعدّل")
        except ValueError as ex:
            bot.reply_to(message, f"❌ حصل غلط: {ex}")

    # ═══════════════════════════════════════════
    # 🌐 إضافة قناة عامة
    # ═══════════════════════════════════════════
    elif state == 'add_forced_public':
        if not is_admin(user_id):
            return
        try:
            parts = [p.strip() for p in text.split("|")]
            if len(parts) != 2:
                raise ValueError("الصيغة: اسم القناة | @username")
            name = parts[0]
            chat_id = parts[1]

            if not chat_id.startswith("@"):
                raise ValueError("يوزر القناة لازم يبدأ بـ @")

            # فحص الوصول للقناة
            try:
                bot.get_chat(chat_id)
            except Exception as ex:
                raise ValueError(f"مش قادر أوصل للقناة: {ex}")

            add_public_channel(name, chat_id)
            user_states.pop(user_id, None)
            bot.reply_to(message,
                f"<blockquote>{e('check','✅')} <b>القناة العامة اتضافت</b></blockquote>\n\n"
                f"<blockquote>"
                f"<b>الاسم:</b> {name}\n"
                f"<b>اليوزر:</b> {chat_id}"
                f"</blockquote>",
                parse_mode='HTML')
        except ValueError as ex:
            bot.reply_to(message, f"❌ {ex}")

    # ═══════════════════════════════════════════
    # 🔒 إضافة قناة خاصة
    # ═══════════════════════════════════════════
    elif state == 'add_forced_private':
        if not is_admin(user_id):
            return
        try:
            parts = [p.strip() for p in text.split("|")]
            if len(parts) != 3:
                raise ValueError("الصيغة: الاسم | ChatID | رابط الدعوة")
            name = parts[0]
            chat_id = parts[1]
            invite_link = parts[2]

            # فحص ChatID
            try:
                chat_id_int = int(chat_id)
            except:
                raise ValueError("ChatID مش صحيح")

            if not invite_link.startswith("http"):
                raise ValueError("رابط الدعوة مش صحيح")

            # فحص الوصول
            try:
                bot.get_chat(chat_id_int)
            except Exception as ex:
                raise ValueError(f"مش قادر أوصل للقناة: {ex}")

            add_private_channel(name, chat_id_int, invite_link)
            user_states.pop(user_id, None)
            bot.reply_to(message,
                f"<blockquote>{e('check','✅')} <b>القناة الخاصة اتضافت</b></blockquote>\n\n"
                f"<blockquote>"
                f"<b>الاسم:</b> {name}\n"
                f"<b>ChatID:</b> <code>{chat_id_int}</code>"
                f"</blockquote>",
                parse_mode='HTML')
        except ValueError as ex:
            bot.reply_to(message, f"❌ {ex}")

    # ═══════════════════════════════════════════
    # 🔗 إضافة اشتراك خارجي
    # ═══════════════════════════════════════════
    elif state == 'add_forced_external':
        if not is_admin(user_id):
            return
        try:
            parts = [p.strip() for p in text.split("|")]
            if len(parts) != 4:
                raise ValueError("الصيغة: الاسم | الرابط | عدد الظهور | تخطي (0/1)")
            name = parts[0]
            url = parts[1]
            show_times = int(parts[2])
            skip = int(parts[3])

            if not url.startswith("http"):
                raise ValueError("الرابط مش صحيح")
            if show_times <= 0:
                raise ValueError("عدد الظهور لازم يكون موجب")
            if skip not in (0, 1):
                raise ValueError("تخطي لازم يكون 0 أو 1")

            add_external_channel(name, url, show_times, skip)
            user_states.pop(user_id, None)
            bot.reply_to(message,
                f"<blockquote>{e('check','✅')} <b>الاشتراك الخارجي اتضاف</b></blockquote>\n\n"
                f"<blockquote>"
                f"<b>الاسم:</b> {name}\n"
                f"<b>الرابط:</b> {url}\n"
                f"<b>الظهور:</b> {show_times}x\n"
                f"<b>تخطي:</b> {'✅' if skip else '❌'}"
                f"</blockquote>",
                parse_mode='HTML')
        except ValueError as ex:
            bot.reply_to(message, f"❌ {ex}")

    # ═══════════════════════════════════════════
    # ✏️ تعديل عدد ظهور (خارجي)
    # ═══════════════════════════════════════════
    elif state.startswith('edit_forced_times_'):
        if not is_admin(user_id):
            return
        try:
            ch_id = int(state.replace('edit_forced_times_', ''))
            times = int(text)
            if times <= 0:
                raise ValueError("لازم يكون موجب")
            update_forced_channel(ch_id, show_times=times)
            user_states.pop(user_id, None)
            bot.reply_to(message, f"✅ اتعدّل: {times}x")
        except ValueError as ex:
            bot.reply_to(message, f"❌ {ex}")

    # ═══════════════════════════════════════════
    # ✏️ تعديل اسم قناة
    # ═══════════════════════════════════════════
    elif state.startswith('edit_forced_'):
        if not is_admin(user_id):
            return
        try:
            ch_id = int(state.replace('edit_forced_', ''))
            update_forced_channel(ch_id, name=text)
            user_states.pop(user_id, None)
            bot.reply_to(message, f"✅ اتعدّل: {text}")
        except ValueError as ex:
            bot.reply_to(message, f"❌ {ex}")

    # ═══════════════════════════════════════════
    # 👑 إضافة أدمن
    # ═══════════════════════════════════════════
    elif state == 'add_admin_id':
        if not is_owner(user_id):
            return
        try:
            new_id = int(text)
            db_execute("INSERT OR IGNORE INTO admins (user_id) VALUES (?)", (new_id,))
            admin_ids.add(new_id)
            user_states.pop(user_id, None)
            bot.reply_to(message, f"✅ أدمن جديد: {new_id}")
            log_activity(user_id, "add_admin", str(new_id))
        except ValueError:
            bot.reply_to(message, "❌ ID مش صحيح")

    # ═══════════════════════════════════════════
    # 👑 إزالة أدمن
    # ═══════════════════════════════════════════
    elif state == 'remove_admin_id':
        if not is_owner(user_id):
            return
        try:
            rem_id = int(text)
            if rem_id == OWNER_ID:
                bot.reply_to(message, "❌ مينفعش تشيل المالك")
                return
            db_execute("DELETE FROM admins WHERE user_id=?", (rem_id,))
            admin_ids.discard(rem_id)
            user_states.pop(user_id, None)
            bot.reply_to(message, f"✅ اتشال: {rem_id}")
        except ValueError:
            bot.reply_to(message, "❌ ID مش صحيح")

    else:
        bot.reply_to(message, f"<blockquote>اكتب /start</blockquote>", parse_mode='HTML')

# ═══════════════════════════════════════════════════════════════
# 🎯 نهاية Part 9
# ═══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════
# 🎨 تخصيص الألوان
# ═══════════════════════════════════════════════════════════════

def create_colors_menu(group='main'):
    """منيو تخصيص الألوان"""
    m = types.InlineKeyboardMarkup(row_width=1)

    tabs = []
    for g, label in [('main', 'الرئيسية'), ('file', 'الملفات'), ('admin', 'الأدمن'), ('new', 'الجديدة'), ('general', 'عام')]:
        prefix = "◀️ " if g == group else ""
        tabs.append(create_emoji_btn(f"{prefix}{label}",
                                     callback=f"colors_tab_{g}",
                                     emoji_id=E['folder'] if g == group else None,
                                     color='success' if g == group else 'primary'))
    m.row(*tabs[:3])
    m.row(*tabs[3:])

    for key, label in COLOR_GROUPS.get(group, []):
        current = get_btn_color(key)
        c_emoji = COLOR_EMOJI.get(
            'blue' if current == 'primary' else
            'green' if current == 'success' else
            'red' if current == 'danger' else 'blue', '⚪')
        m.add(create_emoji_btn(f"{c_emoji} {label}",
                              callback=f"colors_pick_{key}",
                              color=current))

    m.row(
        create_emoji_btn("عشوائي للكل", callback="colors_random_all",
                        emoji_id=E['sparkles'], color='success'),
        create_emoji_btn("إعادة تعيين", callback="colors_reset_all",
                        emoji_id=E['warning'], color='danger')
    )

    m.add(create_emoji_btn("رجوع للوحة الأدمن", callback="admin_panel",
                          emoji_id=E['arrow'], color='primary'))
    return m

def create_color_picker_for(button_key):
    """اختيار لون لزر معين"""
    current = get_btn_color(button_key)
    m = types.InlineKeyboardMarkup(row_width=3)

    m.row(
        create_emoji_btn("أزرق", callback=f"colors_set_{button_key}_primary",
                        color='primary'),
        create_emoji_btn("أخضر", callback=f"colors_set_{button_key}_success",
                        color='success'),
        create_emoji_btn("أحمر", callback=f"colors_set_{button_key}_danger",
                        color='danger')
    )

    group = None
    for g, items in COLOR_GROUPS.items():
        if any(k == button_key for k, _ in items):
            group = g
            break

    m.add(create_emoji_btn("رجوع", callback=f"colors_tab_{group or 'main'}",
                          emoji_id=E['arrow'], color='primary'))
    return m

@bot.callback_query_handler(func=lambda c: c.data == "admin_colors")
def cb_admin_colors(call):
    if not is_admin(call.from_user.id):
        return
    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>{e('pencil','🎨')} <b>تخصيص ألوان الأزرار</b></blockquote>\n\n"
                f"<blockquote>اختار الزرار اللي عايز تغيّر لونه</blockquote>",
                reply_markup=create_colors_menu('main'))
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("colors_tab_"))
def cb_colors_tab(call):
    if not is_admin(call.from_user.id):
        return
    group = call.data.replace("colors_tab_", "")
    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>{e('pencil','🎨')} <b>المجموعة: {group}</b></blockquote>",
                reply_markup=create_colors_menu(group))
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("colors_pick_"))
def cb_colors_pick(call):
    if not is_admin(call.from_user.id):
        return
    key = call.data.replace("colors_pick_", "")
    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>🎨 اختار لون لـ <b>{key}</b></blockquote>",
                reply_markup=create_color_picker_for(key))
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("colors_set_"))
def cb_colors_set(call):
    if not is_admin(call.from_user.id):
        return
    parts = call.data.split("_")
    key = "_".join(parts[2:-1])
    color = parts[-1]

    if color in ('primary', 'success', 'danger'):
        BUTTON_COLORS[key] = color
        set_setting(f'btn_color_{key}', color)

        group = 'main'
        for g, items in COLOR_GROUPS.items():
            if any(k == key for k, _ in items):
                group = g
                break

        edit_message(call.message.chat.id, call.message.id,
                    f"<blockquote>{e('check','✅')} لون <b>{key}</b> اتغيّر</blockquote>",
                    reply_markup=create_colors_menu(group))
        bot.answer_callback_query(call.id, f"✅ تم", show_alert=True)
    else:
        bot.answer_callback_query(call.id, "❌ لون مش صحيح", show_alert=True)

@bot.callback_query_handler(func=lambda c: c.data == "colors_random_all")
def cb_colors_random_all(call):
    if not is_admin(call.from_user.id):
        return
    import random
    colors = ['primary', 'success', 'danger']
    for key in BUTTON_COLORS.keys():
        c_choice = random.choice(colors)
        BUTTON_COLORS[key] = c_choice
        set_setting(f'btn_color_{key}', c_choice)
    bot.answer_callback_query(call.id, "✅ عشوائي", show_alert=True)
    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>{e('sparkles','✨')} اتطبّق</blockquote>",
                reply_markup=create_colors_menu('main'))

@bot.callback_query_handler(func=lambda c: c.data == "colors_reset_all")
def cb_colors_reset_all(call):
    if not is_admin(call.from_user.id):
        return
    defaults = dict(_DEFAULT_BUTTON_COLORS)
    for key, color in defaults.items():
        BUTTON_COLORS[key] = color
        set_setting(f'btn_color_{key}', color)
    bot.answer_callback_query(call.id, "✅ إعادة تعيين", show_alert=True)
    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>{e('check','✅')} اتعمل ريسيت</blockquote>",
                reply_markup=create_colors_menu('main'))

# ═══════════════════════════════════════════════════════════════
# 🎯 أزرار التحكم بالملفات (file_start/stop/...)
# ═══════════════════════════════════════════════════════════════

def editor_button(owner_id, file_name):
    """فتح المحرر المحلي كـ Web App، أو استخدام EDITOR_URL عند ضبطه."""
    tok = file_token(file_name)
    editor_page = EDITOR_URL or (
        f"{WEBAPP_URL.rstrip('/')}/editor" if WEBAPP_URL.startswith("https://") else ""
    )
    if editor_page.startswith("https://") and WEBAPP_URL.startswith("https://"):
        from urllib.parse import quote
        base = f"{editor_page.rstrip('/')}/" if EDITOR_URL else editor_page
        url = f"{base}?o={owner_id}&f={tok}&api={quote(WEBAPP_URL.rstrip('/'), safe='')}"
        btn = create_emoji_btn("تحرير الملف", color='primary')
        btn.web_app = types.WebAppInfo(url=url)
        return btn
    return create_emoji_btn("تحرير الملف", callback=f"feditor_{owner_id}_{tok}", color='primary')

@bot.callback_query_handler(func=lambda c: c.data.startswith("feditor_"))
def cb_editor_not_configured(call):
    bot.answer_callback_query(call.id,
        "⚠️ المحرر مش مفعّل: لازم تضبط WEBAPP_URL (رابط HTTPS للاستضافة) في إعدادات البوت",
        show_alert=True)

AI_REPAIR_ACTIVE = set()
AI_REPAIR_ACTIVE_LOCK = threading.Lock()

def _get_ai_repair_file(call):
    parsed = _parse_file_call(call)
    if not parsed:
        return None
    owner_id, file_name = parsed
    if not any(item[0] == file_name for item in user_files.get(owner_id, [])):
        bot.answer_callback_query(call.id, "⚠️ الملف مش موجود", show_alert=True)
        return None
    if os.path.splitext(file_name)[1].lower() not in ('.py', '.js', '.php'):
        bot.answer_callback_query(call.id, "⚠️ الإصلاح بالذكاء الاصطناعي متاح لملفات .py و.js و.php فقط", show_alert=True)
        return None
    file_path = os.path.join(get_user_folder(owner_id), file_name)
    if not os.path.isfile(file_path):
        bot.answer_callback_query(call.id, "⚠️ الملف مش موجود على السيرفر", show_alert=True)
        return None
    return owner_id, file_name, file_path

@bot.callback_query_handler(func=lambda c: c.data.startswith("fai_"))
def cb_ai_repair_request(call):
    """Show external-processing disclosure before any source is sent."""
    parsed = _get_ai_repair_file(call)
    if not parsed:
        return
    owner_id, file_name, _file_path = parsed
    token = file_token(file_name)
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        create_emoji_btn("أوافق وأكمل", callback=f"faic_{owner_id}_{token}", color='success'),
        create_emoji_btn("إلغاء", callback=f"faix_{owner_id}_{token}", color='danger'),
    )
    bot.send_message(
        call.message.chat.id,
        f"<blockquote><b>إصلاح وتعديل الملف بAI</b></blockquote>\n\n"
        f"<blockquote>لو كملت، هيتبعت محتوى <code>{_esc_h(file_name)}</code> إلى خدمة "
        f"<code>ptero.pro</code> الخارجية لتحليله. الخدمة مش تابعة لـReplit، وممكن تتغير أو تتوقف. "
        f"الملف الأصلي مش هيتغيّر ومش هيشتغل تلقائيًا؛ هتستلم نسخة تراجعها بنفسك.</blockquote>\n\n"
        f"<blockquote>اضغط موافقة لو حابب تكمل.</blockquote>",
        reply_markup=markup, parse_mode='HTML'
    )
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("faic_"))
def cb_ai_repair_consent(call):
    """Record consent, then collect a short instruction before processing."""
    parsed = _get_ai_repair_file(call)
    if not parsed:
        return
    owner_id, file_name, _file_path = parsed
    user_states[call.from_user.id] = f"ai_repair|{owner_id}|{file_token(file_name)}"
    from ai_repair import MAX_SOURCE_BYTES
    bot.send_message(
        call.message.chat.id,
        f"<blockquote>اكتب وصف الإصلاح أو التعديل المطلوب لملف "
        f"<code>{_esc_h(file_name)}</code>.\n"
        f"لإصلاح تلقائي من غير تفاصيل، اكتب: <code>إصلاح تلقائي</code>\n"
        f"الحد الأقصى للوصف 1500 حرف؛ وحجم الكود المرسل للخدمة {format_size(MAX_SOURCE_BYTES)}.</blockquote>\n\n"
        f"<blockquote>أرسل /cancel للإلغاء.</blockquote>",
        parse_mode='HTML'
    )
    bot.answer_callback_query(call.id, "✅ تم تسجيل موافقتك")

@bot.callback_query_handler(func=lambda c: c.data.startswith("faix_"))
def cb_ai_repair_cancel(call):
    bot.answer_callback_query(call.id, "تم الإلغاء")
    bot.send_message(call.message.chat.id, "تم إلغاء إرسال الملف لخدمة الذكاء الاصطناعي.")

def _run_ai_repair(chat_id, requester_id, owner_id, file_name, file_path, instructions):
    import io
    from ai_repair import MAX_SOURCE_BYTES, RepairServiceError, repair_source

    try:
        with open(file_path, 'rb') as source_file:
            source_bytes = source_file.read(MAX_SOURCE_BYTES + 1)
        if len(source_bytes) > MAX_SOURCE_BYTES:
            bot.send_message(chat_id, f"❌ الملف أكبر من الحد المسموح لإرساله للخدمة ({format_size(MAX_SOURCE_BYTES)}).")
            return
        try:
            source = source_bytes.decode('utf-8-sig')
        except UnicodeDecodeError:
            bot.send_message(chat_id, "❌ الملف مش محفوظ بترميز UTF-8، ومش هيتبعت للخدمة.")
            return

        revised = repair_source(source, instructions, file_name)
        if not revised.strip():
            raise RepairServiceError("الخدمة لم تُرجع ملفًا صالحًا.")

        stem, extension = os.path.splitext(file_name)
        if extension.lower() == '.py':
            try:
                ast.parse(revised, filename=file_name)
            except SyntaxError as ex:
                raise RepairServiceError(
                    f"النسخة المقترحة فيها خطأ صياغة Python عند السطر {ex.lineno or '?'}؛ لم أرسلها."
                ) from ex
        elif extension.lower() == '.js':
            try:
                check_res = subprocess.run(
                    ['docker', 'run', '--rm', '-i', DOCKER_NODE_IMAGE, 'node', '--check'],
                    input=revised.encode('utf-8'),
                    capture_output=True,
                    timeout=8
                )
                if check_res.returncode != 0 and check_res.stderr:
                    err_txt = check_res.stderr.decode('utf-8', errors='ignore')
                    if "SyntaxError" in err_txt and "Cannot use import statement" not in err_txt:
                        err_line = next((l.strip() for l in err_txt.splitlines() if 'SyntaxError' in l), None)
                        if not err_line:
                            err_line = err_txt.strip().splitlines()[-1] if err_txt.strip() else "خطأ صياغة"
                        raise RepairServiceError(
                            f"النسخة المقترحة فيها خطأ صياغة JavaScript ({err_line[:120]})؛ لم أرسلها."
                        )
            except RepairServiceError:
                raise
            except Exception:
                pass
        elif extension.lower() == '.php':
            try:
                check_res = subprocess.run(
                    ['php', '-l'],
                    input=revised.encode('utf-8'),
                    capture_output=True,
                    timeout=8
                )
                if check_res.returncode != 0:
                    raw_err = (check_res.stderr or check_res.stdout or b'').decode('utf-8', errors='ignore')
                    err_lines = [l.strip() for l in raw_err.splitlines() if 'Parse error' in l or 'Fatal error' in l or 'syntax error' in l.lower()]
                    err_line = err_lines[0] if err_lines else (raw_err.strip().splitlines()[0] if raw_err.strip() else "SyntaxError")
                    raise RepairServiceError(
                        f"النسخة المقترحة فيها خطأ صياغة PHP ({err_line[:120]})؛ لم أرسلها."
                    )
            except RepairServiceError:
                raise
            except Exception:
                pass
        output_name = f"{stem}_ai_fixed{extension}"
        fixed_path = os.path.join(get_user_folder(owner_id), output_name)
        try:
            with open(fixed_path, 'w', encoding='utf-8') as f:
                f.write(revised)
        except Exception as ex:
            logger.warning(f"ai_repair save fixed file: {ex}")

        document = io.BytesIO(revised.encode('utf-8'))
        document.name = output_name
        caption = (
            f"<blockquote>✅ <b>نسخة AI المعدّلة:</b> <code>{_esc_h(output_name)}</code>\n\n"
            f"تم فحص الكود وتصحيحه بنجاح.\n"
            f"يمكنك مراجعة الملف المرفق، أو الضغط على الزر أدناه لتطبيق التعديل على ملفك الأصلي مباشرة!</blockquote>"
        )
        markup = types.InlineKeyboardMarkup()
        tok = file_token(file_name)
        markup.add(
            create_emoji_btn("✅ تطبيق التعديل على الملف الأصلي", callback=f"faiapply_{owner_id}_{tok}", emoji_id=E['check'], color='success')
        )
        bot.send_document(chat_id, document, caption=caption, parse_mode='HTML', reply_markup=markup)
        log_activity(requester_id, "ai_repair", f"{owner_id}/{file_name}")
    except RepairServiceError as ex:
        bot.send_message(chat_id, f"❌ { _esc_h(str(ex)) }")
    except Exception as ex:
        logger.error(f"ai_repair failed: {type(ex).__name__}")
        bot.send_message(chat_id, "❌ حصل خطأ أثناء إصلاح الملف. الملف الأصلي لم يتغيّر.")
    finally:
        with AI_REPAIR_ACTIVE_LOCK:
            AI_REPAIR_ACTIVE.discard(requester_id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("faiapply_"))
def cb_ai_repair_apply(call):
    try:
        parts = call.data.split("_", 2)
        owner_id = int(parts[1])
        file_name = resolve_file_name(owner_id, parts[2])
        requester = call.from_user.id

        if requester != owner_id and not is_admin(requester):
            bot.answer_callback_query(call.id, "⚠️ غير مصرح لك", show_alert=True)
            return

        user_folder = get_user_folder(owner_id)
        stem, extension = os.path.splitext(file_name)
        fixed_path = os.path.join(user_folder, f"{stem}_ai_fixed{extension}")
        orig_path = os.path.join(user_folder, file_name)

        if not os.path.exists(fixed_path):
            bot.answer_callback_query(call.id, "⚠️ النسخة المعدلة لم تعد متوفرة", show_alert=True)
            return

        was_running = is_script_running(owner_id, file_name)
        if was_running:
            stop_script(owner_id, file_name)
            time.sleep(1)

        # حفظ نسخة احتياطية
        backup_path = os.path.join(user_folder, f"{stem}_backup{extension}")
        try:
            if os.path.exists(orig_path):
                shutil.copy2(orig_path, backup_path)
        except Exception:
            pass

        # استبدال بالنسخة المصححة
        shutil.copy2(fixed_path, orig_path)
        try:
            os.remove(fixed_path)
        except Exception:
            pass

        # تحديث بيانات الملف
        new_size = os.path.getsize(orig_path)
        new_hash = compute_hash(orig_path)
        db_execute("UPDATE files SET file_size=?, file_hash=? WHERE user_id=? AND file_name=?",
                   (new_size, new_hash, owner_id, file_name))

        bot.answer_callback_query(call.id, "✅ تم تطبيق التعديل على الملف الأصلي!", show_alert=True)

        tok = file_token(file_name)
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.add(
            create_emoji_btn("⚙️ إدارة الملف", callback=f"fctrl_{owner_id}_{tok}", emoji_id=E['settings']),
            create_emoji_btn("🚀 تشغيل الآن", callback=f"fstart_{owner_id}_{tok}", emoji_id=E['rocket'], color='success')
        )
        bot.send_message(
            call.message.chat.id,
            f"<blockquote>✅ <b>تم استبدال الكود وتطبيق الإصلاح على <code>{_esc_h(file_name)}</code> بنجاح!</b>\n\n"
            f"تم حفظ نسخة احتياطية باسم <code>{_esc_h(stem)}_backup{extension}</code>.</blockquote>",
            parse_mode='HTML',
            reply_markup=markup
        )
        log_activity(requester, "ai_repair_apply", f"{owner_id}/{file_name}")

    except Exception as ex:
        logger.error(f"faiapply: {ex}")
        bot.answer_callback_query(call.id, f"❌ خطأ: {ex}", show_alert=True)

def handle_ai_repair_input(message, state):
    user_id = message.from_user.id
    instructions = (message.text or "").strip()
    if len(instructions) > 1500:
        bot.reply_to(message, "❌ الوصف طويل؛ الحد الأقصى 1500 حرف. ابعته تاني بشكل أقصر.")
        return
    if not instructions:
        bot.reply_to(message, "اكتب وصف التعديل أو «إصلاح تلقائي».")
        return

    try:
        _, owner_text, token = state.split("|", 2)
        owner_id = int(owner_text)
        file_name = resolve_file_name(owner_id, token)
    except (ValueError, TypeError):
        user_states.pop(user_id, None)
        bot.reply_to(message, "❌ الطلب انتهى؛ افتح زر الإصلاح من جديد.")
        return

    if user_id != owner_id and not is_admin(user_id):
        user_states.pop(user_id, None)
        bot.reply_to(message, "⚠️ معندكش صلاحية على الملف.")
        return
    if not any(item[0] == file_name for item in user_files.get(owner_id, [])):
        user_states.pop(user_id, None)
        bot.reply_to(message, "⚠️ الملف مش موجود.")
        return
    if os.path.splitext(file_name)[1].lower() not in ('.py', '.js', '.php'):
        user_states.pop(user_id, None)
        bot.reply_to(message, "⚠️ الإصلاح بالذكاء الاصطناعي متاح لملفات .py و.js و.php فقط.")
        return

    file_path = os.path.join(get_user_folder(owner_id), file_name)
    if not os.path.isfile(file_path):
        user_states.pop(user_id, None)
        bot.reply_to(message, "⚠️ الملف مش موجود على السيرفر.")
        return

    with AI_REPAIR_ACTIVE_LOCK:
        if user_id in AI_REPAIR_ACTIVE:
            bot.reply_to(message, "⏳ عندك طلب إصلاح شغّال بالفعل.")
            return
        AI_REPAIR_ACTIVE.add(user_id)
    user_states.pop(user_id, None)
    bot.reply_to(message, "⏳ جاري إرسال الكود للخدمة بعد موافقتك وتحليله...")
    threading.Thread(
        target=_run_ai_repair,
        args=(message.chat.id, user_id, owner_id, file_name, file_path, instructions),
        daemon=True
    ).start()

def create_file_control(owner_id, file_name, is_running):
    """أزرار التحكم بالملف"""
    m = types.InlineKeyboardMarkup(row_width=2)

    if is_running:
        tok = file_token(file_name)
        if is_script_paused(owner_id, file_name):
            first = create_emoji_btn("استئناف", callback=f"fresume_{owner_id}_{tok}",
                                    emoji_id=E['play'], color=get_btn_color('file_resume'))
        else:
            first = create_emoji_btn("إيقاف مؤقت", callback=f"fpause_{owner_id}_{tok}",
                                    emoji_id=E['pause'], color=get_btn_color('file_pause'))
        m.row(
            first,
            create_emoji_btn("إيقاف", callback=f"fstop_{owner_id}_{tok}",
                            emoji_id=E['stop_all'], color=get_btn_color('file_stop'))
        )
        m.row(
            create_emoji_btn("إعادة تشغيل", callback=f"frestart_{owner_id}_{tok}",
                            emoji_id=E['rocket'], color=get_btn_color('file_restart')),
            create_emoji_btn("حذف", callback=f"fdelete_{owner_id}_{tok}",
                            emoji_id=E['trash'], color=get_btn_color('file_delete'))
        )
        m.row(
            create_emoji_btn("السجلات", callback=f"flogs_{owner_id}_{tok}",
                            emoji_id=E['terminal'], color=get_btn_color('file_logs')),
            create_emoji_btn("تغيير توكن البوت", callback=f"ftoken_{owner_id}_{tok}",
                            color='primary')
        )
        m.row(editor_button(owner_id, file_name))
        if os.path.splitext(file_name)[1].lower() in ('.py', '.js', '.php'):
            m.row(create_emoji_btn(
                "إصلاح وتعديل الملف بAI",
                callback=f"fai_{owner_id}_{tok}",
                color='primary'
            ))
    else:
        m.row(
            create_emoji_btn("بدء", callback=f"fstart_{owner_id}_{file_token(file_name)}",
                            emoji_id=E['rocket'], color=get_btn_color('file_start')),
            create_emoji_btn("حذف", callback=f"fdelete_{owner_id}_{file_token(file_name)}",
                            emoji_id=E['trash'], color=get_btn_color('file_delete'))
        )
        m.row(
            create_emoji_btn("عرض السجلات", callback=f"flogs_{owner_id}_{file_token(file_name)}",
                            emoji_id=E['terminal'], color=get_btn_color('file_logs')),
            create_emoji_btn("تغيير توكن البوت", callback=f"ftoken_{owner_id}_{file_token(file_name)}",
                            color='primary')
        )
        m.row(editor_button(owner_id, file_name))
        if os.path.splitext(file_name)[1].lower() in ('.py', '.js', '.php'):
            m.row(create_emoji_btn(
                "إصلاح وتعديل الملف بAI",
                callback=f"fai_{owner_id}_{file_token(file_name)}",
                color='primary'
            ))

    # زر تحديث الملف (متاح لملفات البوت الفردية فقط، ويخصم 1 نقطة)
    if os.path.splitext(file_name)[1].lower() in ('.py', '.js', '.php'):
        tok = file_token(file_name)
        m.row(create_emoji_btn(
            "🔄 تحديث الملف (-1 ⭐)",
            callback=f"fupdate_{owner_id}_{tok}",
            emoji_id=E['sparkles'],
            color='primary'
        ))

    try:
        user_folder = get_user_folder(owner_id)
        fpath = os.path.join(user_folder, file_name)
        binfo = extract_bot_info_from_file_or_zip(fpath)
        if binfo and binfo.get('username'):
            b_first = binfo.get('first_name', 'معلومات')
            m.row(
                types.InlineKeyboardButton(text=f"ℹ️ {b_first[:15]}", callback_data=f"binfo_{binfo.get('id')}"),
                types.InlineKeyboardButton(text="🚀 فتح البوت", url=f"https://t.me/{binfo['username']}")
            )
    except Exception:
        pass

    m.add(create_emoji_btn("رجوع للملفات", callback="my_files",
                          emoji_id=E['arrow'], color=get_btn_color('back')))
    return m

# ═══════════════════════════════════════════════════════════════
# 🔑 تغيير توكن البوت جوه الملف
# ═══════════════════════════════════════════════════════════════

BOT_TOKEN_RE = re.compile(r'\b\d{6,12}:[A-Za-z0-9_-]{30,50}\b')

def _mask_token(tok):
    return tok[:6] + "…" + tok[-4:] if len(tok) > 12 else "…"

def replace_token_in_file(file_path, new_token):
    """يبدّل كل توكنات تيليجرام في الملف بالتوكن الجديد. بيرجّع عدد التوكنات المتبدّلة."""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    found = BOT_TOKEN_RE.findall(content)
    if not found:
        return 0
    new_content = BOT_TOKEN_RE.sub(lambda _m: new_token, content)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    return len(found)

@bot.callback_query_handler(func=lambda c: c.data.startswith("ftoken_"))
def cb_change_token(call):
    try:
        parsed = _parse_file_call(call)
        if not parsed:
            return
        owner_id, file_name = parsed
        user_id = call.from_user.id

        if not any(f[0] == file_name for f in user_files.get(owner_id, [])):
            bot.answer_callback_query(call.id, "❌ الملف مش موجود", show_alert=True)
            return

        # نحفظ الحالة: مين المالك + كود الملف
        user_states[user_id] = f"change_token|{owner_id}|{file_token(file_name)}"
        bot.answer_callback_query(call.id)

        m = types.InlineKeyboardMarkup()
        m.add(create_emoji_btn("إلغاء", callback=f"file_{owner_id}_{file_token(file_name)}",
                              color='danger'))
        edit_message(call.message.chat.id, call.message.id,
            f"<blockquote>🔑 <b>تغيير توكن البوت</b></blockquote>\n\n"
            f"<blockquote>📄 <code>{file_name}</code>\n\n"
            f"ابعتلي التوكن الجديد دلوقتي (من @BotFather)</blockquote>",
            reply_markup=m)
    except Exception as ex:
        logger.error(f"ftoken: {ex}")

def handle_change_token_input(message, state):
    """بيتنادى من handle_text لما الحالة تبقى change_token|owner|tok"""
    user_id = message.from_user.id
    new_token = (message.text or "").strip()

    # نمسح رسالة التوكن من الشات لحمايته
    try:
        bot.delete_message(message.chat.id, message.message_id)
    except Exception:
        pass

    try:
        _, owner_s, tok = state.split("|", 2)
        owner_id = int(owner_s)
    except Exception:
        user_states.pop(user_id, None)
        return

    if user_id != owner_id and not is_admin(user_id):
        user_states.pop(user_id, None)
        return

    file_name = resolve_file_name(owner_id, tok)
    ftype = next((f[1] for f in user_files.get(owner_id, []) if f[0] == file_name), None)
    file_path = os.path.join(get_user_folder(owner_id), file_name)
    if not ftype or not os.path.exists(file_path):
        user_states.pop(user_id, None)
        bot.send_message(message.chat.id, "❌ الملف مش موجود", parse_mode='HTML')
        return

    # تحقق من شكل التوكن (بيفضل في الحالة عشان يجرب تاني)
    if not re.fullmatch(BOT_TOKEN_RE.pattern, new_token):
        bot.send_message(message.chat.id,
            "<blockquote>❌ التوكن شكله غلط. ابعته تاني أو اكتب /cancel</blockquote>",
            parse_mode='HTML')
        return

    # تحقق اختياري من تيليجرام (لو مفيش نت نكمل عادي)
    try:
        info = telebot.TeleBot(new_token).get_me()
        bot_username = f"@{info.username}"
    except telebot.apihelper.ApiTelegramException as ex:
        if getattr(ex, 'error_code', None) in (401, 404):
            bot.send_message(message.chat.id,
                "<blockquote>❌ تيليجرام رفض التوكن ده. اتأكد منه وابعته تاني أو اكتب /cancel</blockquote>",
                parse_mode='HTML')
            return
        bot_username = ""
    except Exception:
        bot_username = ""

    user_states.pop(user_id, None)

    # نوقف البوت لو شغال قبل التعديل
    was_running = is_script_running(owner_id, file_name)
    if was_running:
        stop_script(owner_id, file_name)
        time.sleep(1.5)

    try:
        count = replace_token_in_file(file_path, new_token)
    except Exception as ex:
        logger.error(f"replace_token: {ex}")
        bot.send_message(message.chat.id, "❌ حصل خطأ وأنا بعدّل الملف", parse_mode='HTML')
        return

    if count == 0:
        bot.send_message(message.chat.id,
            "<blockquote>⚠️ مالقيتش أي توكن قديم جوه الملف عشان أبدّله</blockquote>",
            parse_mode='HTML')
        return

    log_activity(owner_id, "change_token", f"{file_name} ({count})")

    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(
        create_emoji_btn("تشغيل البوت", callback=f"fstart_{owner_id}_{file_token(file_name)}",
                        emoji_id=E['rocket'], color='success'),
        create_emoji_btn("لا، رجوع", callback=f"file_{owner_id}_{file_token(file_name)}",
                        color='danger')
    )
    extra = f"\n🤖 البوت: <b>{bot_username}</b>" if bot_username else ""
    bot.send_message(message.chat.id,
        f"<blockquote>✅ <b>التوكن اتغيّر</b>\n\n"
        f"📄 <code>{file_name}</code>{extra}\n"
        f"🔑 التوكن الجديد: <code>{_mask_token(new_token)}</code>"
        f"{chr(10) + '⏹ البوت كان شغال واتوقف عشان التعديل' if was_running else ''}"
        f"</blockquote>\n\n"
        f"<blockquote>عايز تشغّل البوت؟</blockquote>",
        reply_markup=m, parse_mode='HTML')

@bot.callback_query_handler(func=lambda c: c.data.startswith("fupdate_"))
def cb_update_file_request(call):
    """طلب تحديث ملف بوت فردي (خصم 1 نقطة)"""
    try:
        parsed = _parse_file_call(call)
        if not parsed:
            return
        owner_id, file_name = parsed
        user_id = call.from_user.id

        if not any(f[0] == file_name for f in user_files.get(owner_id, [])):
            bot.answer_callback_query(call.id, "❌ الملف مش موجود", show_alert=True)
            return

        ext = os.path.splitext(file_name)[1].lower()
        if ext not in ('.py', '.js', '.php'):
            bot.answer_callback_query(call.id, "⚠️ يمكنك فقط تحديث ملفات البوت الفردية (.py, .js, .php)", show_alert=True)
            return

        user_pts = get_points(user_id)
        if user_pts < 1 and not is_admin(user_id):
            bot.answer_callback_query(call.id, f"⚠️ معندكش نقاط كافية للتحديث!\nتكلفة التحديث: 1 نقطة ⭐\nرصيدك الحالي: {user_pts} ⭐", show_alert=True)
            return

        tok = file_token(file_name)
        user_states[user_id] = f"update_file|{owner_id}|{tok}"
        bot.answer_callback_query(call.id)

        m = types.InlineKeyboardMarkup()
        m.add(create_emoji_btn("إلغاء", callback=f"file_{owner_id}_{tok}", color='danger'))
        edit_message(call.message.chat.id, call.message.id,
            f"<blockquote>🔄 <b>تحديث ملف البوت</b></blockquote>\n\n"
            f"<blockquote>"
            f"📄 <b>الملف المستهدف:</b> <code>{file_name}</code>\n"
            f"💳 <b>تكلفة التحديث:</b> سيتم خصم <b>1 نقطة {e('star','⭐')}</b>\n"
            f"💰 <b>رصيدك الحالي:</b> {user_pts} {e('star','⭐')}\n\n"
            f"📌 <b>تنبيه هام:</b> يمكنك فقط تحديث <b>ملف بوت فردي</b> بصيغة <code>.py</code> أو <code>.js</code> أو <code>.php</code> (لا يمكن رفع حزم ZIP).\n"
            f"</blockquote>\n\n"
            f"<blockquote>أرسل النسخة الجديدة من الملف كـ Document بنفس الصيغة الآن، أو أرسل /cancel للإلغاء.</blockquote>",
            reply_markup=m)
    except Exception as ex:
        logger.error(f"fupdate: {ex}")

@bot.callback_query_handler(func=lambda c: c.data.startswith("file_"))
def cb_file_control(call):
    """عرض تحكم بملف"""
    try:
        parts = call.data.split("_", 2)
        if len(parts) < 3:
            return
        owner_id = int(parts[1])
        file_name = resolve_file_name(owner_id, parts[2])
        requester = call.from_user.id
        user_states.pop(requester, None)

        if requester != owner_id and not is_admin(requester):
            bot.answer_callback_query(call.id, "⚠️ معندكش صلاحية", show_alert=True)
            return

        user_files_list = user_files.get(owner_id, [])
        if not any(f[0] == file_name for f in user_files_list):
            bot.answer_callback_query(call.id, "⚠️ الملف مش موجود", show_alert=True)
            return

        is_running = is_script_running(owner_id, file_name)
        if is_running and is_script_paused(owner_id, file_name):
            status = "⏸ متوقف مؤقتاً"
        else:
            status = f"{e('check','🟢')} شغال" if is_running else "🔴 واقف"

        ftype = next((f[1] for f in user_files_list if f[0] == file_name), '?')

        text = (
            f"<blockquote>⚙️ <b>إدارة الملف</b></blockquote>\n\n"
            f"<blockquote>"
            f"📄 <code>{file_name}</code> ({ftype})\n"
            f"👤 المالك: <code>{owner_id}</code>\n"
            f"<b>الحالة:</b> {status}"
            f"</blockquote>"
        )

        edit_message(call.message.chat.id, call.message.id, text,
                    reply_markup=create_file_control(owner_id, file_name, is_running))
        bot.answer_callback_query(call.id)

    except Exception as ex:
        logger.error(f"file_control: {ex}")

# ═══════════════════════════════════════════════════════════════
# ⏸ إيقاف مؤقت / استئناف لملف واحد
# ═══════════════════════════════════════════════════════════════

def _refresh_file_panel(call, owner_id, file_name):
    """تحديث شاشة إدارة الملف بعد أي إجراء"""
    is_running = is_script_running(owner_id, file_name)
    if is_running and is_script_paused(owner_id, file_name):
        status = "⏸ متوقف مؤقتاً"
    else:
        status = f"{e('check','🟢')} شغال" if is_running else "🔴 واقف"
    text = (
        f"<blockquote>⚙️ <b>إدارة الملف</b></blockquote>\n\n"
        f"<blockquote>"
        f"📄 <code>{file_name}</code>\n"
        f"<b>الحالة:</b> {status}"
        f"</blockquote>"
    )
    edit_message(call.message.chat.id, call.message.id, text,
                reply_markup=create_file_control(owner_id, file_name, is_running))

def _parse_file_call(call):
    """يفك owner_id واسم الملف من الـ callback ويتأكد من الصلاحية"""
    parts = call.data.split("_", 2)
    owner_id = int(parts[1])
    file_name = resolve_file_name(owner_id, parts[2])
    if call.from_user.id != owner_id and not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "⚠️ معندكش صلاحية", show_alert=True)
        return None
    return owner_id, file_name

@bot.callback_query_handler(func=lambda c: c.data.startswith("fpause_"))
def cb_pause_file(call):
    parsed = _parse_file_call(call)
    if not parsed:
        return
    owner_id, file_name = parsed

    if not is_script_running(owner_id, file_name):
        bot.answer_callback_query(call.id, "🔴 الملف واقف أصلاً", show_alert=True)
        return
    if is_script_paused(owner_id, file_name):
        bot.answer_callback_query(call.id, "⏸ متوقف مؤقتاً بالفعل", show_alert=True)
        return

    if pause_script(owner_id, file_name):
        log_activity(owner_id, "pause_script", file_name)
        bot.answer_callback_query(call.id, "⏸ اتوقف مؤقتاً")
    else:
        bot.answer_callback_query(call.id, "❌ معرفناش نوقفه مؤقتاً", show_alert=True)
    _refresh_file_panel(call, owner_id, file_name)

@bot.callback_query_handler(func=lambda c: c.data.startswith("fresume_"))
def cb_resume_file(call):
    parsed = _parse_file_call(call)
    if not parsed:
        return
    owner_id, file_name = parsed

    if resume_script(owner_id, file_name):
        log_activity(owner_id, "resume_script", file_name)
        bot.answer_callback_query(call.id, "▶️ كمّل شغل")
    else:
        bot.answer_callback_query(call.id, "⚠️ الملف مش متوقف مؤقتاً", show_alert=True)
    _refresh_file_panel(call, owner_id, file_name)

# ═══════════════════════════════════════════════════════════════
# ⚙️ إعدادات الملفات (تحكم جماعي من لوحة المستخدم)
# ═══════════════════════════════════════════════════════════════

def secure_delete_file_data(owner_id, file_name):
    """
    حذف شامل وآمن لجميع بيانات الملف وتصفير أي أثر له:
    - إيقاف السكربت لو شغال فوراً
    - إزالة أي حاوية Docker مرتبطة بالملف نهائياً فورس (force remove)
    - إتلاف وتصفير محتويات الملف واللوجات وملفات الجلسات وقواعد البيانات المرتبطة (shred)
    - حذف السجلات المرتبطة من قواعد البيانات (files, review_queue, quarantine, activity_logs)
    - إزالة الملف من الذاكرة الحية bot_scripts و user_files
    """
    try:
        stop_script(owner_id, file_name)
    except Exception as ex:
        logger.warning(f"secure_delete stop_script: {ex}")

    # 1. إزالة حاويات Docker المرتبطة بالملف نهائياً
    try:
        if docker_available():
            import hashlib
            token = hashlib.md5(f"{owner_id}_{file_name}".encode('utf-8')).hexdigest()[:10]
            base_container_name = f"u{owner_id}_{token}"
            client = get_docker_client()
            if client:
                for c in client.containers.list(all=True):
                    try:
                        if c.name == base_container_name or c.name.startswith(f"{base_container_name}_"):
                            try:
                                c.stop(timeout=1)
                            except Exception:
                                pass
                            c.remove(force=True)
                            logger.info(f"🗑️ Removed Docker container: {c.name}")
                    except Exception:
                        pass
    except Exception as ex:
        logger.warning(f"secure_delete docker cleanup: {ex}")

    # 2. إتلاف ومسح الملفات من القرص (Secure wipe / shred)
    user_folder = get_user_folder(owner_id)
    base = os.path.splitext(file_name)[0]

    def _shred_file(p):
        try:
            if os.path.islink(p) or os.path.isfile(p):
                size = os.path.getsize(p) if os.path.isfile(p) else 0
                if size > 0:
                    with open(p, "ba+", buffering=0) as f:
                        f.seek(0)
                        f.write(os.urandom(min(size, 1024 * 1024)))
                        f.flush()
                        os.fsync(f.fileno())
                try:
                    os.truncate(p, 0)
                except Exception:
                    pass
                os.remove(p)
            elif os.path.isdir(p):
                shutil.rmtree(p, ignore_errors=True)
        except Exception as e:
            logger.debug(f"_shred_file failed on {p}: {e}")

    target_paths = [
        os.path.join(user_folder, file_name),
        os.path.join(user_folder, f"{base}.log"),
        os.path.join(user_folder, f"{base}.session"),
        os.path.join(user_folder, f"{base}.session-journal"),
        os.path.join(user_folder, f"{base}.session-wal"),
        os.path.join(user_folder, f"{base}.session-shm"),
        os.path.join(user_folder, f"{base}.db"),
        os.path.join(user_folder, f"{base}.db-journal"),
        os.path.join(user_folder, f"{base}.db-wal"),
        os.path.join(user_folder, f"{base}.sqlite"),
        os.path.join(user_folder, f"{base}.sqlite3"),
        os.path.join(user_folder, f"{base}.sqlite-journal"),
    ]

    try:
        if os.path.exists(user_folder):
            for item in os.listdir(user_folder):
                if item.startswith(f"{base}_") or item.startswith(f"{base}."):
                    full_p = os.path.join(user_folder, item)
                    if full_p not in target_paths:
                        target_paths.append(full_p)
    except Exception:
        pass

    for p in target_paths:
        _shred_file(p)

    try:
        pycache_dir = os.path.join(user_folder, "__pycache__")
        if os.path.exists(pycache_dir):
            for item in os.listdir(pycache_dir):
                if item.startswith(base):
                    _shred_file(os.path.join(pycache_dir, item))
    except Exception:
        pass

    # 3. تنظيف كل أثر في قواعد البيانات
    try:
        db_execute("DELETE FROM files WHERE user_id=? AND file_name=?", (owner_id, file_name))
        db_execute("DELETE FROM review_queue WHERE user_id=? AND file_name=?", (owner_id, file_name))
        db_execute("DELETE FROM quarantine WHERE user_id=? AND file_name=?", (owner_id, file_name))
        db_execute("DELETE FROM activity_logs WHERE user_id=? AND details LIKE ?", (owner_id, f"%{file_name}%"))
    except Exception as ex:
        logger.warning(f"secure_delete DB cleanup: {ex}")

    # 4. تنظيف الذاكرة المؤقتة والحية
    script_key = f"{owner_id}_{file_name}"
    bot_scripts.pop(script_key, None)
    if owner_id in user_files:
        user_files[owner_id] = [f for f in user_files[owner_id] if f[0] != file_name]
    log_activity(owner_id, "secure_delete_file", file_name)

def delete_user_file(owner_id, file_name):
    """حذف ملف وتصفير كل بياناته وأثره بالكامل"""
    secure_delete_file_data(owner_id, file_name)

def show_file_settings(user_id, chat_id, message_id=None):
    """شاشة إعدادات الملفات"""
    files = user_files.get(user_id, [])
    total = len(files)
    running = paused = 0
    for fname, _ftype in files:
        if is_script_running(user_id, fname):
            running += 1
            if is_script_paused(user_id, fname):
                paused += 1
    active = running - paused
    stopped = total - running

    text = (
        f"<blockquote>⚙️ <b>إعدادات الملفات</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>إجمالي ملفاتك:</b> {total}\n"
        f"🟢 <b>شغّالة:</b> {active}\n"
        f"⏸ <b>متوقفة مؤقتاً:</b> {paused}\n"
        f"🔴 <b>واقفة:</b> {stopped}"
        f"</blockquote>\n\n"
        f"<blockquote>"
        f"<b>الإيقاف المؤقت</b> بيجمّد الملف ويحتفظ بحالته، وتكمّله بعدين بـ«استئناف».\n"
        f"<b>الإيقاف</b> بيقفل الملف خالص.\n"
        f"<b>الحذف</b> بيمسح الملفات نهائياً."
        f"</blockquote>"
    )

    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(
        create_emoji_btn("إيقاف مؤقت للكل", callback="set_pause_all",
                        emoji_id=E['pause'], color=get_btn_color('file_pause')),
        create_emoji_btn("استئناف الكل", callback="set_resume_all",
                        emoji_id=E['play'], color=get_btn_color('file_resume'))
    )
    m.row(
        create_emoji_btn("إيقاف الكل", callback="set_stop_all",
                        emoji_id=E['stop_all'], color=get_btn_color('file_stop')),
        create_emoji_btn("حذف الكل", callback="set_del_all",
                        emoji_id=E['trash'], color=get_btn_color('file_delete'))
    )
    m.add(create_emoji_btn("التحكم في كل ملف لوحده", callback="my_files",
                          emoji_id=E['file_ctrl'], color=get_btn_color('main_files')))
    m.add(create_emoji_btn("رجوع", callback="back_main",
                          emoji_id=E['arrow'], color=get_btn_color('back')))

    if message_id:
        edit_message(chat_id, message_id, text, reply_markup=m)
    else:
        bot.send_message(chat_id, text, reply_markup=m, parse_mode='HTML')

@bot.callback_query_handler(func=lambda c: c.data == "settings")
def cb_settings(call):
    show_file_settings(call.from_user.id, call.message.chat.id, call.message.id)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "set_pause_all")
def cb_set_pause_all(call):
    user_id = call.from_user.id
    count = 0
    for fname, _ftype in list(user_files.get(user_id, [])):
        if pause_script(user_id, fname):
            count += 1
    if count:
        log_activity(user_id, "pause_all", f"{count} files")
        bot.answer_callback_query(call.id, f"⏸ اتوقف مؤقتاً: {count} ملف", show_alert=True)
    else:
        bot.answer_callback_query(call.id, "مفيش ملفات شغّالة توقفها", show_alert=True)
    show_file_settings(user_id, call.message.chat.id, call.message.id)

@bot.callback_query_handler(func=lambda c: c.data == "set_resume_all")
def cb_set_resume_all(call):
    user_id = call.from_user.id
    count = 0
    for fname, _ftype in list(user_files.get(user_id, [])):
        if resume_script(user_id, fname):
            count += 1
    if count:
        log_activity(user_id, "resume_all", f"{count} files")
        bot.answer_callback_query(call.id, f"▶️ اتكمّل: {count} ملف", show_alert=True)
    else:
        bot.answer_callback_query(call.id, "مفيش ملفات متوقفة مؤقتاً", show_alert=True)
    show_file_settings(user_id, call.message.chat.id, call.message.id)

@bot.callback_query_handler(func=lambda c: c.data == "set_stop_all")
def cb_set_stop_all(call):
    user_id = call.from_user.id
    count = 0
    for fname, _ftype in list(user_files.get(user_id, [])):
        if is_script_running(user_id, fname) and stop_script(user_id, fname):
            count += 1
    if count:
        log_activity(user_id, "stop_all", f"{count} files")
        bot.answer_callback_query(call.id, f"🛑 اتقفل: {count} ملف", show_alert=True)
    else:
        bot.answer_callback_query(call.id, "مفيش ملفات شغّالة", show_alert=True)
    show_file_settings(user_id, call.message.chat.id, call.message.id)

@bot.callback_query_handler(func=lambda c: c.data == "set_del_all")
def cb_set_del_all(call):
    user_id = call.from_user.id
    total = len(user_files.get(user_id, []))
    if total == 0:
        bot.answer_callback_query(call.id, "مفيش ملفات تتمسح", show_alert=True)
        return

    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(
        create_emoji_btn("أيوه، امسح الكل", callback="set_del_all_confirm",
                        emoji_id=E['trash'], color='danger'),
        create_emoji_btn("إلغاء", callback="settings",
                        emoji_id=E['cross'], color='primary')
    )
    edit_message(call.message.chat.id, call.message.id,
                f"<blockquote>{e('warning','⚠️')} <b>متأكد؟</b></blockquote>\n\n"
                f"<blockquote>هتتمسح كل ملفاتك ({total}) وتتقفل نهائياً، "
                f"والعملية دي مينفعش ترجع فيها.</blockquote>",
                reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "set_del_all_confirm")
def cb_set_del_all_confirm(call):
    user_id = call.from_user.id
    names = [f[0] for f in list(user_files.get(user_id, []))]
    for fname in names:
        delete_user_file(user_id, fname)
    log_activity(user_id, "delete_all", f"{len(names)} files")
    bot.answer_callback_query(call.id, f"🗑 اتمسح: {len(names)} ملف", show_alert=True)
    show_file_settings(user_id, call.message.chat.id, call.message.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("fstart_"))
def cb_start_file(call):
    try:
        parts = call.data.split("_", 2)
        owner_id = int(parts[1])
        file_name = resolve_file_name(owner_id, parts[2])
        requester = call.from_user.id

        if requester != owner_id and not is_admin(requester):
            bot.answer_callback_query(call.id, "⚠️ معندكش صلاحية", show_alert=True)
            return

        if is_script_running(owner_id, file_name):
            bot.answer_callback_query(call.id, "🟢 شغال بالفعل", show_alert=True)
            return

        user_files_list = user_files.get(owner_id, [])
        ftype = next((f[1] for f in user_files_list if f[0] == file_name), None)
        if not ftype:
            bot.answer_callback_query(call.id, "❌ مش موجود", show_alert=True)
            return

        user_folder = get_user_folder(owner_id)
        file_path = os.path.join(user_folder, file_name)

        if not os.path.exists(file_path):
            bot.answer_callback_query(call.id, "❌ مش موجود", show_alert=True)
            return

        bot.answer_callback_query(call.id, "⏳ بيشتغل...")

        # نجيب النقاط المدفوعة من DB (لو موجود)
        review = db_query("""SELECT points_paid FROM review_queue
                             WHERE user_id=? AND file_name=? AND status='approved'
                             ORDER BY reviewed_at DESC LIMIT 1""",
                         (owner_id, file_name), "one")
        points_paid = review['points_paid'] if review else 0

        if ftype == 'py':
            threading.Thread(target=run_py_script,
                args=(file_path, owner_id, user_folder, file_name, call.message,
                      1, points_paid)).start()
        elif ftype == 'php':
            threading.Thread(target=run_php_script,
                args=(file_path, owner_id, user_folder, file_name, call.message,
                      1, points_paid)).start()
        else:
            threading.Thread(target=run_js_script,
                args=(file_path, owner_id, user_folder, file_name, call.message,
                      1, points_paid)).start()

        time.sleep(2)
        is_running = is_script_running(owner_id, file_name)
        status = f"{e('check','🟢')} شغال" if is_running else "🟡 بيبدأ"

        text = (
            f"<blockquote>⚙️ <b>إدارة الملف</b></blockquote>\n\n"
            f"<blockquote>"
            f"📄 <code>{file_name}</code>\n"
            f"<b>الحالة:</b> {status}"
            f"</blockquote>"
        )

        try:
            edit_message(call.message.chat.id, call.message.id, text,
                        reply_markup=create_file_control(owner_id, file_name, is_running))
        except:
            pass

    except Exception as ex:
        logger.error(f"fstart: {ex}")

@bot.callback_query_handler(func=lambda c: c.data.startswith("fstop_"))
def cb_stop_file(call):
    try:
        parts = call.data.split("_", 2)
        owner_id = int(parts[1])
        file_name = resolve_file_name(owner_id, parts[2])
        requester = call.from_user.id

        if requester != owner_id and not is_admin(requester):
            bot.answer_callback_query(call.id, "⚠️", show_alert=True)
            return

        if not is_script_running(owner_id, file_name):
            bot.answer_callback_query(call.id, "🔴 واقف", show_alert=True)
            return

        stop_script(owner_id, file_name)
        bot.answer_callback_query(call.id, "🛑", show_alert=True)
        log_activity(owner_id, "stop_script", file_name)

        text = (
            f"<blockquote>⚙️ <b>إدارة الملف</b></blockquote>\n\n"
            f"<blockquote>"
            f"📄 <code>{file_name}</code>\n"
            f"<b>الحالة:</b> 🔴 واقف"
            f"</blockquote>"
        )

        try:
            edit_message(call.message.chat.id, call.message.id, text,
                        reply_markup=create_file_control(owner_id, file_name, False))
        except:
            pass

    except Exception as ex:
        logger.error(f"fstop: {ex}")

@bot.callback_query_handler(func=lambda c: c.data.startswith("frestart_"))
def cb_restart_file(call):
    try:
        parts = call.data.split("_", 2)
        owner_id = int(parts[1])
        file_name = resolve_file_name(owner_id, parts[2])
        requester = call.from_user.id

        if requester != owner_id and not is_admin(requester):
            bot.answer_callback_query(call.id, "⚠️", show_alert=True)
            return

        if is_script_running(owner_id, file_name):
            stop_script(owner_id, file_name)
            time.sleep(1.5)

        user_files_list = user_files.get(owner_id, [])
        ftype = next((f[1] for f in user_files_list if f[0] == file_name), None)
        if not ftype:
            bot.answer_callback_query(call.id, "❌ مش موجود", show_alert=True)
            return

        user_folder = get_user_folder(owner_id)
        file_path = os.path.join(user_folder, file_name)

        bot.answer_callback_query(call.id, "🔄 بيتعاد تشغيله...")

        review = db_query("""SELECT points_paid FROM review_queue
                             WHERE user_id=? AND file_name=? AND status='approved'
                             ORDER BY reviewed_at DESC LIMIT 1""",
                         (owner_id, file_name), "one")
        points_paid = review['points_paid'] if review else 0

        if ftype == 'py':
            threading.Thread(target=run_py_script,
                args=(file_path, owner_id, user_folder, file_name, call.message,
                      1, points_paid)).start()
        elif ftype == 'php':
            threading.Thread(target=run_php_script,
                args=(file_path, owner_id, user_folder, file_name, call.message,
                      1, points_paid)).start()
        else:
            threading.Thread(target=run_js_script,
                args=(file_path, owner_id, user_folder, file_name, call.message,
                      1, points_paid)).start()

        time.sleep(2)
        is_running = is_script_running(owner_id, file_name)
        status = f"{e('check','🟢')} شغال" if is_running else "🟡 بيبدأ"

        text = (
            f"<blockquote>⚙️ <b>إدارة الملف</b></blockquote>\n\n"
            f"<blockquote>📄 <code>{file_name}</code>\n"
            f"<b>الحالة:</b> {status}</blockquote>"
        )

        try:
            edit_message(call.message.chat.id, call.message.id, text,
                        reply_markup=create_file_control(owner_id, file_name, is_running))
        except:
            pass

    except Exception as ex:
        logger.error(f"frestart: {ex}")

@bot.callback_query_handler(func=lambda c: c.data.startswith("fdelete_"))
def cb_delete_file(call):
    try:
        parts = call.data.split("_", 2)
        owner_id = int(parts[1])
        file_name = resolve_file_name(owner_id, parts[2])
        requester = call.from_user.id

        if requester != owner_id and not is_admin(requester):
            bot.answer_callback_query(call.id, "⚠️ غير مصرح لك", show_alert=True)
            return

        delete_user_file(owner_id, file_name)

        bot.answer_callback_query(call.id, "🗑️ تم حذف جميع بيانات الملف وآثاره بالكامل", show_alert=True)

        show_my_files(owner_id, call.message.chat.id, call.message.id)

    except Exception as ex:
        logger.error(f"fdelete: {ex}")

@bot.callback_query_handler(func=lambda c: c.data.startswith("flogs_"))
def cb_logs_file(call):
    try:
        parts = call.data.split("_", 2)
        owner_id = int(parts[1])
        file_name = resolve_file_name(owner_id, parts[2])
        requester = call.from_user.id

        if requester != owner_id and not is_admin(requester):
            bot.answer_callback_query(call.id, "⚠️", show_alert=True)
            return

        user_folder = get_user_folder(owner_id)
        log_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")

        if os.path.islink(log_path) or not os.path.exists(log_path):
            bot.answer_callback_query(call.id, "⚠️ مفيش سجلات", show_alert=True)
            return
        if not os.path.realpath(log_path).startswith(os.path.realpath(user_folder) + os.sep):
            bot.answer_callback_query(call.id, "⚠️ مفيش سجلات", show_alert=True)
            return

        size = os.path.getsize(log_path)
        max_bytes = MAX_LOG_SIZE_KB * 1024

        if size == 0:
            content = "(فاضي)"
        elif size > max_bytes:
            with open(log_path, 'rb') as f:
                f.seek(-max_bytes, os.SEEK_END)
                raw = f.read()
            content = f"(آخر {MAX_LOG_SIZE_KB}KB)\n...\n" + raw.decode('utf-8', errors='ignore')
        else:
            with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()

        if len(content) > 3500:
            content = content[-3500:]
            first_nl = content.find('\n')
            if first_nl != -1:
                content = "...\n" + content[first_nl+1:]

        content = content.replace('<', '&lt;').replace('>', '&gt;')

        try:
            bot.send_message(call.message.chat.id,
                f"<blockquote>📜 <b>سجلات {file_name}</b></blockquote>\n\n"
                f"<pre>{content}</pre>",
                parse_mode='HTML')
        except:
            bot.send_message(call.message.chat.id, f"📜 {file_name}:\n{content[:3500]}")

        bot.answer_callback_query(call.id)

    except Exception as ex:
        logger.error(f"flogs: {ex}")

# ═══════════════════════════════════════════════════════════════
# 🛡 لوحة الحماية
# ═══════════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda c: c.data == "protection_panel")
def cb_protection_panel(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "⛔", show_alert=True)
        return

    text = (
        f"<blockquote>{e('shield','🛡')} <b>لوحة الحماية</b></blockquote>\n\n"
        f"<blockquote>"
        f"<b>الحالة:</b> {'🟢 شغّالة' if PROTECTION_ENABLED else '🔴 واقفة'}\n"
        f"<b>المستوى:</b> {PROTECTION_LEVEL}\n"
        f"<b>الأنماط:</b> {len(get_current_patterns())}\n"
        f"<b>أقصى عدد تحذيرات:</b> {MAX_WARNINGS}"
        f"</blockquote>"
    )

    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(
        create_emoji_btn("تفعيل" if not PROTECTION_ENABLED else "تعطيل",
                        callback="prot_toggle",
                        emoji_id=E['lock'], color='success' if not PROTECTION_ENABLED else 'danger'),
        create_emoji_btn("منخفض", callback="prot_low",
                        color='success' if PROTECTION_LEVEL == 'low' else 'primary')
    )
    m.row(
        create_emoji_btn("متوسط", callback="prot_medium",
                        color='success' if PROTECTION_LEVEL == 'medium' else 'primary'),
        create_emoji_btn("عالي", callback="prot_high",
                        color='success' if PROTECTION_LEVEL == 'high' else 'primary')
    )
    m.add(create_emoji_btn("رجوع", callback="admin_panel",
                          emoji_id=E['arrow'], color='danger'))

    edit_message(call.message.chat.id, call.message.id, text, reply_markup=m)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "prot_toggle")
def cb_prot_toggle(call):
    global PROTECTION_ENABLED
    if not is_admin(call.from_user.id):
        return
    PROTECTION_ENABLED = not PROTECTION_ENABLED
    bot.answer_callback_query(call.id, f"{'🟢' if PROTECTION_ENABLED else '🔴'}", show_alert=True)
    cb_protection_panel(call)

@bot.callback_query_handler(func=lambda c: c.data in ("prot_low", "prot_medium", "prot_high"))
def cb_prot_level(call):
    global PROTECTION_LEVEL
    if not is_admin(call.from_user.id):
        return
    PROTECTION_LEVEL = call.data.replace("prot_", "")
    bot.answer_callback_query(call.id, f"✅ {PROTECTION_LEVEL}", show_alert=True)
    cb_protection_panel(call)

# ═══════════════════════════════════════════════════════════════
# 🔄 المهام الخلفية
# ═══════════════════════════════════════════════════════════════

def daily_cleanup_task():
    """تنظيف يومي"""
    while True:
        try:
            time.sleep(3600)  # كل ساعة
            # حذف السجلات القديمة
            db_execute("DELETE FROM activity_logs WHERE created_at < datetime('now', '-30 days')")
            db_execute("DELETE FROM notifications WHERE created_at < datetime('now', '-7 days')")
            # حذف المراجعات المرفوضة القديمة
            db_execute("DELETE FROM review_queue WHERE status IN ('rejected','failed') AND reviewed_at < datetime('now', '-7 days')")
            logger.info("🧹 تنظيف يومي")
        except Exception as ex:
            logger.error(f"daily_cleanup: {ex}")

def health_check_task():
    """فحص صحة النظام"""
    while True:
        try:
            time.sleep(300)  # كل 5 دقائق
            mem = psutil.virtual_memory()
            disk = psutil.disk_usage('/')

            if mem.percent > 90:
                notify_admin(f"🚨 RAM: {mem.percent}%")
            if disk.percent > 90:
                notify_admin(f"🚨 Disk: {disk.percent}%")

        except Exception as ex:
            logger.error(f"health_check: {ex}")

def cleanup_temp_task():
    """تنظيف ملفات مؤقتة"""
    while True:
        try:
            time.sleep(3600)
            if os.path.exists('workdir'):
                now = time.time()
                for f in os.listdir('workdir'):
                    fp = os.path.join('workdir', f)
                    if os.path.isfile(fp):
                        if now - os.path.getmtime(fp) > 3600:
                            try:
                                os.remove(fp)
                            except:
                                pass
        except Exception as ex:
            logger.error(f"cleanup_temp: {ex}")

# ═══════════════════════════════════════════════════════════════
# 🛑 إغلاق نظيف
# ═══════════════════════════════════════════════════════════════

def on_shutdown():
    """إغلاق نظيف"""
    global _CLOUDFLARED_PROCESS
    logger.warning("🛑 إغلاق البوت...")
    if _CLOUDFLARED_PROCESS and _CLOUDFLARED_PROCESS.poll() is None:
        _CLOUDFLARED_PROCESS.terminate()
        try:
            _CLOUDFLARED_PROCESS.wait(timeout=5)
        except subprocess.TimeoutExpired:
            _CLOUDFLARED_PROCESS.kill()
            _CLOUDFLARED_PROCESS.wait()
    _CLOUDFLARED_PROCESS = None
    for key in list(bot_scripts.keys()):
        try:
            kill_process_tree(bot_scripts[key])
        except:
            pass
    logger.info("✅ تم الإغلاق")

import atexit
atexit.register(on_shutdown)

# ═══════════════════════════════════════════════════════════════
# 🚀 التشغيل الرئيسي
# ═══════════════════════════════════════════════════════════════

def main():
    """التشغيل الرئيسي"""
    if not TOKEN:
        print("❌ ضع التوكن في TOKEN")
        return
    if not OWNER_ID:
        print("❌ ضع OWNER_ID")
        return

    logger.info("=" * 60)
    logger.info("╔══════════════════════════════════════╗")
    logger.info("║          GROUP VPS  |  v3.0.0         ║")
    logger.info("╚══════════════════════════════════════╝")
    logger.info(f"👑 Owner: {OWNER_ID}")
    logger.info(f"🛡 Admins: {len(admin_ids)}")
    logger.info(f"🐍 Python: {sys.version.split()[0]}")
    logger.info(f"📁 Upload: {UPLOAD_DIR}")
    logger.info(f"🗄 DB: {DB_PATH}")
    logger.info("=" * 60)

    # تحقق من الإيموجيات المميزة مع تيليجرام
    validate_custom_emojis()

    # Flask
    keep_alive()
    try:
        start_cloudflared_tunnel()
    except Exception as ex:
        logger.critical(f"🌐 تعذر تشغيل Cloudflare Tunnel: {ex}")
        on_shutdown()
        return

    # المهام الخلفية
    threading.Thread(target=monitor_processes, daemon=True).start()
    threading.Thread(target=daily_cleanup_task, daemon=True).start()
    threading.Thread(target=health_check_task, daemon=True).start()
    threading.Thread(target=cleanup_temp_task, daemon=True).start()
    threading.Thread(target=cleanup_docker_containers, daemon=True).start()

    # إشعار البدء
    if OWNER_ID:
        try:
            bot.send_message(OWNER_ID,
                f"<blockquote>{e('fire','🚀')} <b>GROUP VPS • النظام يعمل الآن</b></blockquote>\n\n"
                f"<blockquote>"
                f"<b>الإصدار:</b> v3.0.0\n"
                f"<b>الأدمنز:</b> {len(admin_ids)}\n"
                f"<b>المستخدمين:</b> {len(active_users)}\n"
                f"<b>الملفات:</b> {sum(len(v) for v in user_files.values())}\n"
                f"<b>الحماية:</b> {'🟢' if PROTECTION_ENABLED else '🔴'} ({PROTECTION_LEVEL})"
                f"</blockquote>",
                parse_mode='HTML')
        except:
            pass

    # Polling
    logger.info("🔄 بدء الاستقبال...")
    while True:
        try:
            bot.infinity_polling(
                logger_level=logging.INFO,
                timeout=60,
                long_polling_timeout=60,
                skip_pending=True
            )
        except requests.exceptions.ReadTimeout:
            logger.warning("⏱ ReadTimeout...")
            time.sleep(5)
        except requests.exceptions.ConnectionError as ce:
            logger.error(f"🌐 ConnectionError: {ce}")
            time.sleep(15)
        except KeyboardInterrupt:
            logger.info("🛑 User stop")
            break
        except Exception as ex:
            logger.critical(f"❌ حصل غلط: {ex}")
            time.sleep(30)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        on_shutdown()
    except Exception as ex:
        logger.critical(f"💥 {ex}", exc_info=True)
        on_shutdown()

# ═══════════════════════════════════════════════════════════════
# 🎉 نهاية الملف الموحّد v2.0
# ═══════════════════════════════════════════════════════════════