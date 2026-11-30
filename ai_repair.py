"""
AI File Editing & Repair Engine
Updated with robust session initialization, correct gzip headers,
live active models (Ling 3.0 Flash, DeepSeek v4.1 Flash, MiniMax M3.1 Flash, GLM 5.3 Flash),
and multi-tier model fallbacks with intelligent code block extraction.
"""

import os
import json
import re
import uuid
import sys
import logging
import time
import requests

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

logger = logging.getLogger("ai_repair")

HOME_URL = "https://ptero.pro"
CHAT_URL = f"{HOME_URL}/wp-json/mlp/v1/chat-stream"

# Verified active models on ptero.pro
MODELS = {
    "1": {"id": "ling-3.0-flash",               "name": "Ling 3.0 Flash"},
    "2": {"id": "deepseek-v4.1-flash:free",     "name": "DeepSeek v4.1 Flash"},
    "3": {"id": "minimax-m3.1-flash:runware",   "name": "MiniMax M3.1 Flash"},
    "4": {"id": "glm-5.3-flash",                "name": "GLM 5.3 Flash"},
    "5": {"id": "qwen3.7-flash:minirouter",     "name": "Qwen 3.7 Flash"},
}

DEFAULT_MODEL_ID = "ling-3.0-flash"
FALLBACK_MODELS = [
    "deepseek-v4.1-flash:free",
    "minimax-m3.1-flash:runware",
    "glm-5.3-flash",
    "qwen3.7-flash:minirouter",
    "ling-3.0-flash:free",
]

# Support files up to 20MB
MAX_SOURCE_BYTES = 20 * 1024 * 1024
MAX_OUTPUT_BYTES = 20 * 1024 * 1024

_USER_AGENT = (
    "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
)


class RepairServiceError(RuntimeError):
    """Raised when the selected external AI service cannot process a file."""


def fetch_real_session(retries=2):
    """Fetch real session cookies, CSRF nonce, and guest token from ptero.pro."""
    for attempt in range(retries):
        session = requests.Session()
        # NOTE: Do NOT include 'br' or 'zstd' in Accept-Encoding as Python requests
        # cannot decompress Brotli without extra C-extensions, leaving response.text as binary gibberish.
        headers = {
            'User-Agent': _USER_AGENT,
            'Accept': "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            'Accept-Language': "ar-EG,ar;q=0.9,en-US;q=0.8,en;q=0.7",
            'Accept-Encoding': "gzip, deflate",
            'Connection': "keep-alive",
            'Upgrade-Insecure-Requests': "1",
        }

        try:
            response = session.get(HOME_URL, headers=headers, timeout=25)
            if response.status_code != 200:
                if attempt < retries - 1:
                    time.sleep(1)
                    continue
                return None

            html = response.text
            nonce = None
            patterns = [
                r'var\s+nonce\s*=\s*["\']([a-f0-9]{8,64})["\']',
                r'["\']nonce["\']\s*:\s*["\']([a-f0-9]{8,64})["\']',
                r'data-referral-nonce=["\']([a-f0-9]{8,64})["\']',
                r'x-wp-nonce["\']?\s*[:=]\s*["\']([a-f0-9]{8,64})["\']',
                r'wp_nonce["\']?\s*[:=]\s*["\']([a-f0-9]{8,64})["\']',
                r'mlp_nonce["\']?\s*[:=]\s*["\']([a-f0-9]{8,64})["\']',
                r'data-nonce=["\']([a-f0-9]{8,64})["\']',
            ]

            for pattern in patterns:
                match = re.search(pattern, html, re.IGNORECASE)
                if match:
                    nonce = match.group(1)
                    break

            if not nonce and BeautifulSoup:
                soup = BeautifulSoup(html, 'html.parser')
                for script in soup.find_all('script'):
                    text = script.get_text() or ''
                    if 'nonce' in text:
                        match = re.search(r'["\']([a-f0-9]{10})["\']', text)
                        if match:
                            nonce = match.group(1)
                            break

            if not nonce:
                for script in re.findall(r"<script\b[^>]*>(.*?)</script\s*>", html, re.I | re.S):
                    if "nonce" in script.lower():
                        match = re.search(r"""["']([a-f0-9]{10})["']""", script, re.I)
                        if match:
                            nonce = match.group(1)
                            break

            if not nonce:
                if attempt < retries - 1:
                    time.sleep(1)
                    continue
                return None

            guest_token = None
            for cookie in session.cookies:
                if any(k in cookie.name.lower() for k in ['mlp', 'guest', 'token']):
                    guest_token = cookie.value
                    break

            if not guest_token:
                match = re.search(r'guest[_-]?token["\']?\s*[:=]\s*["\']([a-f0-9]+)["\']', html, re.IGNORECASE)
                guest_token = match.group(1) if match else uuid.uuid4().hex

            return {
                "session": session,
                "nonce": nonce,
                "guest_token": guest_token,
                "conversation_id": str(uuid.uuid4()),
            }
        except Exception as ex:
            logger.warning(f"fetch_real_session error (attempt {attempt + 1}): {ex}")
            if attempt < retries - 1:
                time.sleep(1)

    return None


def chat_with_model(model_id, user_message, session_data, model_display_name="AI", stream_print=False):
    """Send a prompt to the model and stream back the reply."""
    payload = {
        "message": user_message,
        "model": model_id,
        "conversation_id": session_data["conversation_id"],
        "attachments": [],
        "history": [],
        "lang": "ar",
        "github_repo": "",
        "mode": "quick"
    }

    headers = {
        'User-Agent': _USER_AGENT,
        'Accept-Encoding': "gzip, deflate",
        'Content-Type': "application/json",
        'sec-ch-ua-platform': '"Android"',
        'sec-ch-ua': '"Chromium";v="120", "Google Chrome";v="120"',
        'sec-ch-ua-mobile': "?1",
        'x-wp-nonce': session_data["nonce"],
        'x-mlp-guest-token': session_data["guest_token"],
        'x-mlp-guest-username': f"user_{session_data['conversation_id'][:6]}",
        'origin': HOME_URL,
        'sec-fetch-site': "same-origin",
        'sec-fetch-mode': "cors",
        'sec-fetch-dest': "empty",
        'referer': f"{HOME_URL}/",
        'accept-language': "ar-EG,ar;q=0.9,en-US;q=0.8,en;q=0.7",
        'priority': "u=1, i",
    }

    try:
        response = session_data["session"].post(
            CHAT_URL, json=payload, headers=headers, stream=True, timeout=(30, 240)
        )

        if response.status_code != 200:
            return None, None

        full_reply = ""
        for line in response.iter_lines():
            if not line:
                continue
            line = line.decode("utf-8", errors="replace")
            if not line.startswith("data:"):
                continue
            data_str = line[5:].strip()
            if not data_str or data_str == "keepalive":
                continue
            try:
                data = json.loads(data_str)
            except json.JSONDecodeError:
                continue

            if "token" in data and isinstance(data["token"], str):
                full_reply += data["token"]
                if stream_print:
                    print(data["token"], end="", flush=True)
            elif data.get("done"):
                if data.get("conversation_id"):
                    session_data["conversation_id"] = data["conversation_id"]
                return full_reply, data

        return full_reply, None

    except requests.exceptions.RequestException as ex:
        logger.warning(f"chat_with_model request error ({model_id}): {ex}")
        return None, None


def extract_code_from_ai_response(raw_text):
    """
    استخراج الكود النظيف من رد الذكاء الاصطناعي مع التخلص من أي شروحات أو نصوص تمهيدية.
    """
    if not raw_text:
        return ""
    text = raw_text.strip()

    # استخراج كتل الأكواد المحددة بـ ```
    blocks = re.findall(r"```(?:[a-zA-Z0-9_\-\.\+]*\n)?(.*?)(?:```|$)", text, flags=re.DOTALL)
    if blocks:
        # اختيار الكتلة الأكبر (حيث كود الملف الكامل سيكون أكبر كتلة دائماً)
        clean_blocks = [b.strip() for b in blocks if b.strip()]
        if clean_blocks:
            best_block = max(clean_blocks, key=len)
            if len(best_block) >= 15:
                return best_block

    if text.startswith("```"):
        text = re.sub(r"^```[^\n]*\n", "", text)
        text = re.sub(r"\n```$", "", text)
        return text.strip()

    return text


def repair_source(source, instructions, file_name, model_id=None):
    """
    Return a complete revised source file using the AI model, supporting large files.
    Tries primary model and automatically falls back to secondary models if needed.
    """
    source_bytes_len = len(source.encode("utf-8"))
    if source_bytes_len > MAX_SOURCE_BYTES:
        raise RepairServiceError(
            f"الملف أكبر من الحد المسموح لإرساله للخدمة ({int(MAX_SOURCE_BYTES / (1024 * 1024))} ميجابايت)."
        )

    session_data = fetch_real_session()
    if not session_data:
        raise RepairServiceError("تعذّر الاتصال بخدمة الذكاء الاصطناعي (فشل تهيئة الجلسة مع الخادم).")

    extra_rules = ""
    _stem, ext = os.path.splitext(file_name)
    ext_lower = ext.lower()

    if ext_lower == '.js':
        extra_rules = (
            "\nتوجيهات لملفات JavaScript / Node.js:\n"
            "- إذا كان الكود يستخدم مكتبة node-telegram-bot-api بالصيغة الشائعة: const TelegramBot = require('node-telegram-bot-api'); new TelegramBot(...); فلا تقم بتغييرها ولا تضع دوال فحص تنهي البرنامج بـ process.exit.\n"
            "- حافظ على بناء الجمل البرمجية الصحيحة في Node.js وتأكد من إغلاق الأقواس.\n"
        )
    elif ext_lower == '.php':
        extra_rules = (
            "\nتوجيهات لملفات PHP:\n"
            "- حافظ على علامة البداية <?php واحرص على كتابة كود PHP سليم برمجياً وإغلاق الأقواس والفواصل المنقوطة.\n"
        )
    elif ext_lower == '.py':
        extra_rules = (
            "\nتوجيهات لملفات Python:\n"
            "- تأكد من صحة الصياغة النحوية (Syntax) والمسافات البادئة (Indentation) بدقة.\n"
            "- لا تغير أسماء الدوال أو المتغيرات الأساسية غير المرتبطة بالطلب.\n"
        )

    prompt = (
        "أنت مبرمج محترف متخصص في تصحيح وإصلاح وتعديل ملفات الأكواد البرمجية. "
        "مهمتك: إصلاح الأخطاء وتنفيذ طلب المستخدم بأعلى دقة وبأقل تغييرات ممكنة.\n"
        "شروط صارمة:\n"
        "1. أعد محتوى الملف كاملاً وجاهزاً للتشغيل داخل كتلة كود واحدة فقط: ``` ... ```\n"
        "2. لا تكتب أي شرح أو مقدمات أو كلام بشري قبل أو بعد الكود نهائياً.\n"
        "3. حافظ على التوكنات والمتغيرات الأساسية ومنطق البوت الأصلي.\n"
        "4. لا تضف أي أكواد ضارة أو برمجيات خبيثة.\n\n"
        f"اسم الملف: {file_name}\n"
        f"طلب المستخدم: {instructions}\n"
        f"{extra_rules}\n"
        "محتوى الملف الحالي:\n"
        f"```text\n{source}\n```"
    )

    candidate_models = []
    if model_id:
        candidate_models.append(model_id)
    if DEFAULT_MODEL_ID not in candidate_models:
        candidate_models.append(DEFAULT_MODEL_ID)
    for fm in FALLBACK_MODELS:
        if fm not in candidate_models:
            candidate_models.append(fm)

    import ast
    import subprocess

    for candidate in candidate_models:
        try:
            logger.info(f"جاري إرسال التعديل للنموذج: {candidate}")
            reply, meta = chat_with_model(candidate, prompt, session_data)
            if not reply or not reply.strip():
                # محاولة تجديد الجلسة وتجربة نموذج آخر
                session_data = fetch_real_session() or session_data
                continue

            extracted = extract_code_from_ai_response(reply)
            if not extracted or len(extracted.strip()) < 10:
                continue

            # تحقق أولي من الصياغة النحوية للكود المصلح
            if ext_lower == '.py':
                try:
                    ast.parse(extracted, filename=file_name)
                except SyntaxError as syn_err:
                    logger.warning(f"النموذج {candidate} أنتج كود Python به خطأ صياغة ({syn_err})؛ تجربة نموذج بديل...")
                    continue
            elif ext_lower == '.php':
                try:
                    chk = subprocess.run(['php', '-l'], input=extracted.encode('utf-8'), capture_output=True, timeout=5)
                    if chk.returncode != 0:
                        logger.warning(f"النموذج {candidate} أنتج كود PHP به خطأ صياغة؛ تجربة نموذج بديل...")
                        continue
                except Exception:
                    pass

            return extracted

        except Exception as ex:
            logger.warning(f"فشل النموذج {candidate}: {ex}")
            continue

    raise RepairServiceError("تعذّر الحصول على نسخة صالحة وخالية من الأخطاء من خدمة الذكاء الاصطناعي بعد تجربة كافة النماذج.")


def select_model():
    print("النماذج المتاحة:")
    for key, info in MODELS.items():
        print(f"  [{key}] {info['name']}")
    while True:
        choice = input("\nاختر رقم النموذج: ").strip()
        if choice in MODELS:
            return MODELS[choice]
        print("اختيار غير صحيح.")


def main():
    session_data = fetch_real_session()
    if not session_data:
        print("❌ تعذّر الاتصال بخدمة الذكاء الاصطناعي.")
        sys.exit(1)

    model_info = select_model()
    print(f"تم اختيار {model_info['name']}. يمكنك البدء بالمحادثة:\n")

    while True:
        try:
            print()
            user_msg = input("أنت: ").strip()
            if not user_msg:
                continue
            if user_msg.lower() in ['exit', 'خروج', 'quit']:
                break

            reply, meta = chat_with_model(
                model_info["id"], user_msg, session_data, model_info["name"], stream_print=True
            )
            print()

            if not reply:
                session_data = fetch_real_session()
                if not session_data:
                    break
                reply, meta = chat_with_model(
                    model_info["id"], user_msg, session_data, model_info["name"], stream_print=True
                )
                print()

        except KeyboardInterrupt:
            break
        except Exception as ex:
            print(f"خطأ: {ex}")


if __name__ == "__main__":
    main()
