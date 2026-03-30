#!/bin/bash
# ============================================================
# 情報伝搬シミュレーション Webアプリ セットアップスクリプト
# ============================================================

set -e

APP_DIR="$(cd "$(dirname "$0")" && pwd)"
echo "============================================"
echo "  情報伝搬シミュレーション セットアップ"
echo "============================================"
echo ""
echo "アプリディレクトリ: $APP_DIR"
echo ""

# --- 1. Python パッケージインストール ---
echo "[1/4] Python パッケージをインストール中..."
pip install flask networkx --break-system-packages 2>/dev/null || \
pip install flask networkx

# --- 2. Apache モジュール有効化 ---
echo "[2/4] Apache モジュールを有効化中..."
if command -v a2enmod &> /dev/null; then
    sudo a2enmod proxy proxy_http rewrite headers 2>/dev/null || true
    echo "  ✓ proxy, proxy_http モジュール有効化完了"
else
    echo "  ⚠ a2enmod が見つかりません。手動でモジュールを有効化してください。"
fi

# --- 3. Apache 設定ファイル配置 ---
echo "[3/4] Apache 設定ファイルを配置中..."
APACHE_CONF="$APP_DIR/apache-config/network-sim.conf"

# パスを実際のディレクトリに置換
sed -i "s|/path/to/network-sim|$APP_DIR|g" "$APACHE_CONF" 2>/dev/null || true

if [ -d "/etc/apache2/sites-available" ]; then
    sudo cp "$APACHE_CONF" /etc/apache2/sites-available/network-sim.conf
    sudo a2ensite network-sim.conf 2>/dev/null || true
    echo "  ✓ Apache 設定ファイル配置完了"
    echo "  ⚠ デフォルトサイトを無効化する場合: sudo a2dissite 000-default.conf"
else
    echo "  ⚠ /etc/apache2/sites-available が見つかりません"
    echo "  手動で $APACHE_CONF を Apache に配置してください"
fi

# --- 4. 起動 ---
echo "[4/4] アプリケーション起動..."
echo ""
echo "============================================"
echo "  セットアップ完了!"
echo "============================================"
echo ""
echo "【開発モードで起動】"
echo "  cd $APP_DIR"
echo "  python app.py"
echo "  → http://localhost:5000 でアクセス"
echo ""
echo "【本番モード (Apache + waitress)】"
echo "  pip install waitress"
echo "  waitress-serve --host=127.0.0.1 --port=5000 app:app &"
echo "  sudo systemctl restart apache2"
echo "  → http://localhost でアクセス"
echo ""
echo "【サンプルファイル】"
echo "  $APP_DIR/sample_network.csv"
echo ""
