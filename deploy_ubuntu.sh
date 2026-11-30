#!/usr/bin/env bash
set -Eeuo pipefail

DOMAIN="${DOMAIN:-}"
SERVER_IPV4="${SERVER_IPV4:-}"
APP_DIR="/opt/group-vps"
SERVICE_NAME="group-vps"
ENV_FILE="/etc/group-vps.env"
NGINX_SITE="/etc/nginx/sites-available/group-vps"
SOURCE_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

fail() {
  echo "خطأ: $*" >&2
  exit 1
}

[[ "${EUID}" -eq 0 ]] || fail "شغّل السكربت من root: DOMAIN=your.domain SERVER_IPV4=your.server.ip bash deploy_ubuntu.sh"
[[ -n "$DOMAIN" && -n "$SERVER_IPV4" ]] || fail "مرّر DOMAIN وSERVER_IPV4 كمتغيرات بيئة للنطاق والخادم اللذين تملكهما."

for file in app.py pasted_script.py editor.html ai_repair.py requirements-vps.txt; do
  [[ -f "$SOURCE_DIR/$file" ]] || fail "الملف المطلوب غير موجود: $SOURCE_DIR/$file"
done

if [[ -e "/etc/systemd/system/${SERVICE_NAME}.service" ]] &&
   ! grep -q "Managed by group-vps deploy script" "/etc/systemd/system/${SERVICE_NAME}.service"; then
  fail "توجد خدمة ${SERVICE_NAME}.service غير مُدارة بهذا السكربت؛ لم أستبدلها."
fi
if [[ -e "$NGINX_SITE" ]] &&
   ! grep -q "Managed by group-vps deploy script" "$NGINX_SITE"; then
  fail "يوجد إعداد Nginx باسم group-vps؛ لم أستبدله."
fi

read -r -s -p "أدخل توكن Telegram Bot (لن يظهر أثناء الكتابة): " BOT_TOKEN
echo
[[ "$BOT_TOKEN" =~ ^[0-9]+:[A-Za-z0-9_-]+$ ]] || fail "صيغة توكن تيليجرام غير صحيحة."
read -r -p "معرّف Telegram الرقمي للمالك (OWNER_ID): " OWNER_ID
[[ "$OWNER_ID" =~ ^[0-9]+$ ]] || fail "OWNER_ID يجب أن يكون رقمًا صحيحًا."
read -r -p "معرّفات الأدمن الإضافيين مفصولة بفواصل (اتركه فارغًا إن لم يوجد): " ADMIN_IDS
read -r -p "بريد إلكتروني لإشعارات تجديد شهادة HTTPS: " CERT_EMAIL
[[ "$CERT_EMAIL" =~ ^[^[:space:]@]+@[^[:space:]@]+\.[^[:space:]@]+$ ]] || fail "البريد الإلكتروني غير صالح."

if ! command -v apt-get >/dev/null 2>&1; then
  fail "هذا السكربت مخصص لـUbuntu/Debian باستخدام apt."
fi
RESOLVED_IPV4="$(getent ahostsv4 "$DOMAIN" | awk 'NR == 1 {print $1}')"
[[ "$RESOLVED_IPV4" == "$SERVER_IPV4" ]] ||
  fail "$DOMAIN لا يوجّه حاليًا إلى $SERVER_IPV4؛ لم أبدأ التثبيت."

echo "==> تثبيت Nginx وCertbot وأدوات Python الأساسية"
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y \
  ca-certificates curl nginx certbot python3-certbot-nginx docker.io

if ! command -v uv >/dev/null 2>&1; then
  echo "==> تثبيت uv لتوفير Python 3.13 المطلوب للمشروع"
  install -d -m 0755 /opt/uv/bin
  curl -fsSL https://astral.sh/uv/install.sh -o /tmp/uv-install.sh
  env UV_INSTALL_DIR=/opt/uv/bin UV_NO_MODIFY_PATH=1 sh /tmp/uv-install.sh
  rm -f /tmp/uv-install.sh
  ln -sf /opt/uv/bin/uv /usr/local/bin/uv
fi

echo "==> تجهيز Python 3.13 والاعتماديات"
install -d -m 0755 /opt/uv/python
UV_PYTHON_INSTALL_DIR=/opt/uv/python uv python install 3.13

if ! getent group groupvps >/dev/null 2>&1; then
  groupadd --system groupvps
fi
if ! id groupvps >/dev/null 2>&1; then
  useradd --system --gid groupvps --home-dir "$APP_DIR" \
    --shell /usr/sbin/nologin groupvps
fi

install -d -o groupvps -g groupvps -m 0750 "$APP_DIR"
install -d -o groupvps -g groupvps -m 0750 \
  "$APP_DIR/data" "$APP_DIR/upload_bots" "$APP_DIR/backups" \
  "$APP_DIR/suspicious_files" "$APP_DIR/workdir" "$APP_DIR/_sandbox_guard" "$APP_DIR/docker"
install -m 0644 "$SOURCE_DIR/app.py" "$APP_DIR/app.py"
install -m 0644 "$SOURCE_DIR/pasted_script.py" "$APP_DIR/pasted_script.py"
install -m 0644 "$SOURCE_DIR/editor.html" "$APP_DIR/editor.html"
install -m 0644 "$SOURCE_DIR/ai_repair.py" "$APP_DIR/ai_repair.py"
install -m 0644 "$SOURCE_DIR/newfile.py" "$APP_DIR/newfile.py"
install -m 0644 "$SOURCE_DIR/requirements-vps.txt" "$APP_DIR/requirements-vps.txt"
if [[ -f "$SOURCE_DIR/_sandbox_guard/sitecustomize.py" ]]; then
  install -m 0644 "$SOURCE_DIR/_sandbox_guard/sitecustomize.py" "$APP_DIR/_sandbox_guard/sitecustomize.py"
fi
cp -a "$SOURCE_DIR/docker/." "$APP_DIR/docker/"
chown -R groupvps:groupvps "$APP_DIR"

systemctl enable --now docker
usermod -aG docker groupvps

UV_PYTHON_INSTALL_DIR=/opt/uv/python uv venv --python 3.13 "$APP_DIR/.venv"
uv pip install --python "$APP_DIR/.venv/bin/python" \
  -r "$APP_DIR/requirements-vps.txt"
chown -R groupvps:groupvps "$APP_DIR/.venv"

umask 077
cat > "$ENV_FILE" <<EOF
TELEGRAM_BOT_TOKEN=$BOT_TOKEN
WEBAPP_URL=https://$DOMAIN
PORT=197
FLASK_HOST=127.0.0.1
EOF
unset BOT_TOKEN
chmod 0600 "$ENV_FILE"
chown root:root "$ENV_FILE"
umask 022

# Build the Python runtime image and fetch supported Node/PHP images.
docker build -t dark-python:3.11 -f "$APP_DIR/docker/runtime/Dockerfile" "$APP_DIR"
docker pull node:20-slim
docker pull php:8.2-cli

SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"
cat > "$SERVICE_FILE" <<EOF
# Managed by group-vps deploy script
[Unit]
Description=GROUP VPS Telegram Hosting Platform
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=groupvps
Group=groupvps
WorkingDirectory=$APP_DIR
EnvironmentFile=$ENV_FILE
ExecStart=$APP_DIR/.venv/bin/python $APP_DIR/app.py
Restart=on-failure
RestartSec=5
UMask=0027
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full
ReadWritePaths=$APP_DIR

[Install]
WantedBy=multi-user.target
EOF
chmod 0644 "$SERVICE_FILE"

if [[ -e "$NGINX_SITE" ]] &&
   ! grep -q "Managed by group-vps deploy script" "$NGINX_SITE"; then
  fail "ظهر إعداد Nginx غير مُدار بهذا السكربت؛ أوقفت الإعداد قبل تعديله."
fi
NGINX_ENABLED_SITE="/etc/nginx/sites-enabled/group-vps"
if [[ -e "$NGINX_ENABLED_SITE" || -L "$NGINX_ENABLED_SITE" ]]; then
  [[ "$(readlink -f "$NGINX_ENABLED_SITE" 2>/dev/null || true)" == "$NGINX_SITE" ]] ||
    fail "يوجد رابط Nginx باسم group-vps لا يشير إلى إعداد هذا السكربت؛ لم أستبدله."
fi
cat > "$NGINX_SITE" <<EOF
# Managed by group-vps deploy script
server {
    listen 80;
    listen [::]:80;
    server_name $DOMAIN;

    location / {
        proxy_pass http://127.0.0.1:197;
        proxy_http_version 1.1;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_read_timeout 120s;
    }
}
EOF
ln -sfn "$NGINX_SITE" "$NGINX_ENABLED_SITE"

echo
echo "أوقف الآن Workflow باسم Telegram Bot في Replit لتجنب تشغيل نسختين بنفس التوكن."
read -r -p "هل أوقفت نسخة Replit؟ اكتب yes للمتابعة: " REPLIT_STOPPED
[[ "$REPLIT_STOPPED" == "yes" ]] ||
  fail "لم أشغّل خدمة الـVPS. أوقف نسخة Replit ثم أعد تشغيل هذا السكربت."

if command -v ufw >/dev/null 2>&1 && ufw status | grep -q "Status: active"; then
  echo "==> فتح 80 و443 في UFW (مطلوبان لـHTTP/HTTPS؛ لم يتم تغيير قاعدة SSH)"
  ufw allow 80/tcp
  ufw allow 443/tcp
fi

echo "==> تشغيل البوت وNginx"
systemctl daemon-reload
systemctl enable --now "$SERVICE_NAME"
nginx -t
systemctl enable --now nginx
systemctl reload nginx

echo "==> إصدار شهادة HTTPS لـ$DOMAIN"
certbot --nginx --non-interactive --agree-tos --redirect \
  --email "$CERT_EMAIL" -d "$DOMAIN"

systemctl restart "$SERVICE_NAME"
echo
echo "اكتمل الإعداد."
echo "المحرر: https://$DOMAIN/editor"
echo "البوت: systemctl status $SERVICE_NAME"
echo "السجلات: journalctl -u $SERVICE_NAME -f"
echo "تأكد أن منافذ 80 و443 مفتوحة في جدار الحماية لدى مزود السيرفر."
