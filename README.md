# 情報伝搬シミュレーション Webアプリ

ネットワーク（グラフ）上の情報伝搬をシミュレーションし、D3.jsで可視化するWebアプリケーションです。
<img width="611" height="395" alt="image" src="https://github.com/user-attachments/assets/23e9a1c8-5197-4f1c-82a3-541826248557" />


## 機能

- **隣接行列の読込**: TSV/CSV形式の隣接行列ファイルをアップロード
- **ネットワーク図の描画**: D3.jsによるインタラクティブなグラフ表示（ドラッグ・ズーム対応）
- **情報伝搬シミュレーション**: SIモデルに基づく伝搬シミュレーション
  - 開始ノード選択
  - 伝搬確率設定 (0.00〜1.00)
  - 日数設定 (1〜30日)
- **アニメーション再生**: 日ごとの伝搬過程を自動再生・ステップ送り

## 技術スタック

| コンポーネント | 技術 |
|---|---|
| バックエンド | Python (Flask) |
| グラフレイアウト | NetworkX (spring_layout) |
| フロントエンド | HTML5 / CSS3 / D3.js v7 |
| Webサーバー | Apache (リバースプロキシ) |
| WSGI | waitress (本番) / Flask dev server (開発) |

## ディレクトリ構成

```
network-sim/
├── app.py                  # Flask アプリケーション
├── wsgi.py                 # WSGI エントリーポイント
├── setup.sh                # セットアップスクリプト
├── sample_network.csv      # サンプル隣接行列
├── templates/
│   └── index.html          # フロントエンド (D3.js)
├── apache-config/
│   └── network-sim.conf    # Apache 設定ファイル
└── README.md
```

## セットアップ

### 必要環境
- Python 3.8+
- Apache 2.4+ (本番デプロイ時)

### クイックスタート（開発モード）

```bash
# 依存パッケージインストール
pip install flask networkx

# 起動
python app.py
```

→ http://localhost:5000 にアクセス

### 本番デプロイ（Apache）

```bash
# セットアップスクリプトを実行
chmod +x setup.sh
./setup.sh

# waitress でWSGIサーバー起動
pip install waitress
waitress-serve --host=127.0.0.1 --port=5000 app:app &

# Apache 再起動
sudo systemctl restart apache2
```

→ http://localhost にアクセス

## 隣接行列ファイルの形式

タブ区切り (TSV) の隣接行列:

```
Node	1	2	3
1	0	1	0
2	1	0	1
3	0	1	0
```

- 1行目: ヘッダー（`Node` + ノード名）
- 2行目以降: 各行がノードからの接続（1=接続あり, 0=接続なし）
- 無向グラフとして扱います

## 使い方

1. 「ファイルを選択」エリアをクリックして隣接行列ファイルをアップロード
2. 開始ノード・伝搬確率・日数を設定
3. 「実行」ボタンでシミュレーション開始
4. 再生コントロールで日ごとの伝搬をアニメーション確認

## ライセンス

MIT License
