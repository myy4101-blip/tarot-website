#!/bin/bash
# Railway 生产环境启动脚本
set -e

echo "=== 🚀 Railway 启动脚本 ==="
echo "DATABASE_URL: ${DATABASE_URL:+已设置 (长度=${#DATABASE_URL})}"
echo "DEBUG: ${DEBUG:-False}"

# 1. 数据库迁移（PostgreSQL / 本地 SQLite 都跑）
echo ""
echo "=== 🗄️  运行数据库迁移 ==="
python manage.py migrate --noinput

# 2. 导入塔罗牌数据（如果 tarot_card 表为空）
echo ""
echo "=== 🃏 检查塔罗牌数据 ==="
python -c "
import django; import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from apps.tarot.models import TarotCard
if TarotCard.objects.count() == 0:
    print('牌库为空，开始导入...')
    import subprocess
    subprocess.run(['python', 'manage.py', 'import_cards'], check=True)
else:
    print(f'牌库已有 {TarotCard.objects.count()} 张牌，跳过导入')
"

# 3. 收集静态文件
echo ""
echo "=== 📦 收集静态文件 ==="
python manage.py collectstatic --noinput 2>&1 | tail -5

# 4. 启动 Gunicorn
echo ""
echo "=== 🎯 启动 Gunicorn (workers=2) ==="
gunicorn config.wsgi:application \
  --bind 0.0.0.0:${PORT:-8000} \
  --workers 2 \
  --timeout 60 \
  --access-logfile - \
  --error-logfile -
