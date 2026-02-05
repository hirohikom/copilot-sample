# AWS Copilot デプロイガイド：初級編 (FastAPI & Streamlit使用)

このガイドでは、GitHubリポジトリのクローンから、Python仮想環境の構築、ローカルテスト、AWS Fargateへのデプロイまでの全工程を説明します。

---

## 🛠️ ステップ0：ツールのインストールとリポジトリ準備

Macのパッケージ管理ツール `Homebrew` を使い、必要な道具を揃えてコードをクローンします。

### 1. ツールのインストール
ターミナルを開き、以下のコマンドを実行してください。

```bash
# Python, AWS CLI, AWS Copilot, Git, treeのインストール
brew install python awscli copilot-cli git tree

# 各ツールが正しくインストールされたか確認
python3 --version
aws --version
copilot --version
git --version
```

### 2. リポジトリのクローンと移動
GitHubからプロジェクトを自分のMacにダウンロード（クローン）し、そのフォルダへ移動します。

```bash
# リポジトリをクローン
git clone https://github.com/super-studio/copilot-sample

# プロジェクトフォルダへ移動
cd copilot-sample
```

### 3. ツリー構造の確認
以下のコマンドで、プロジェクトが正しい構造になっているか確認します。

```bash
# 構造を表示
tree -I "venv|__pycache__"
```

**期待される出力:**
```text
.
├── backend/
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── Dockerfile
│   ├── app.py
│   └── requirements.txt
└── docker-compose.yml (作成前ならまだありません)
└── README.md
```

アプリの内容は、main.pyとapp.pyに詳細なコメントをつけていますので、そちらをご覧ください。

---

## 🐍 ステップ1：Python仮想環境（venv）の作成

Mac本体の環境を汚さず、このプロジェクト専用のライブラリ実行環境を作ります。

```bash
# 1. 仮想環境を作成
python3 -m venv venv

# 2. 仮想環境を有効化（プロンプトに (venv) と出れば成功）
source venv/bin/activate

# 3. 必要なライブラリをインストール
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt
```

---

## 💻 ステップ2：ローカル動作確認（Docker Compose）

AWSに送る前に、手元のDockerで「アプリ同士が正しく通信できるか」を確認します。
※ Docker Desktopが起動していることを確認してください。

### 1. docker-compose.yml の作成
ルートディレクトリ（copilot-sample/）に以下の内容で docker-compose.yml を作成します。

```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
  frontend:
    build: ./frontend
    ports:
      - "8501:8501"
    environment:
      - API_URL=http://backend:8000
    depends_on:
      - backend
```
### 2. ローカルでの起動
```bash
# 実行場所: copilot-sample/
# 最新のDockerでは「docker-compose」ではなく「docker compose」を使います
docker compose up --build
```
* **画面確認**: ブラウザで [http://localhost:8501](http://localhost:8501) を開きます。
* **停止**: ターミナルで `Ctrl + C` を押します。
* **削除**: ローカル環境を削除したい場合は、次のコマンドを実行します。
```bash
# 実行場所: copilot-sample/
docker compose down
```

### 3. Dockerビルドの高速化設定
ビルドエラーを回避し、処理を高速化するために BuildKit を有効化します。
```bash
echo 'export DOCKER_BUILDKIT=1' >> ~/.zshrc
source ~/.zshrc
```

---

## 🚀 ステップ3：AWSへのデプロイ（AWS Copilot）

ここが本題です。
AWSの認証（Okta等）が通っている状態で、以下の順にコマンドを実行します。

### 1. アプリとサービスの初期化

```bash
# 1. アプリの初期設定
copilot app init copilot-sample

# 2. バックエンド(API)の登録：ポート8000を指定 (内部通信用サービス)
copilot svc init --name backend --svc-type "Backend Service" --dockerfile ./backend/Dockerfile --port 8000

# 3. フロントエンド(UI)の登録：ポート8501を指定 (公開用ロードバランサー付サービス)
copilot svc init --name frontend --svc-type "Load Balanced Web Service" --dockerfile ./frontend/Dockerfile --port 8501
```
### 2. マニフェストファイルの修正

デプロイ前に、生成された copilot/(サービス名)/manifest.yml をエディタで開き、以下の2点を修正してください。これを行わないと Apple Silicon Macからのデプロイ失敗 や バックエンドへの接続エラー が発生します。
すでに同じ内容の記述がある場合は、重複しての追記は不要です。

#### 1. backend/manifest.yml の修正

```yaml
platform: linux/arm64  # Apple Silicon Macの場合修正
network:
  connect: true        # サービス間通信(Service Connect)を有効化
```

#### 2. frontend/manifest.yml の修正

```yaml
platform: linux/arm64  # Apple Silicon Macの場合修正
network:
  connect: true        # サービス間通信(Service Connect)を有効化
variables:
  API_URL: http://backend:8000  # 接続先を内部DNS名に指定
```

### 3. AWS環境へのデプロイ

土台となる環境（Environment）をデプロイしてから、各サービスを流し込みます。（それぞれ3〜10分くらいかかります）

```bash
# 最初にインフラの土台をデプロイ
copilot env init --name test
copilot env deploy --name test

# 次にバックエンドをデプロイ
copilot svc deploy --name backend --env test

# 最後にフロントエンドをデプロイ
copilot svc deploy --name frontend --env test
```

正常に完了すると、コマンドラインにURLが表示されるので、そのURLにアクセスして、正常に動作すれば完了です。

---

## 🔍 便利なコマンド集
* **URL確認**: `copilot svc show -n frontend`
* **ログ監視**: `copilot svc logs -n frontend --follow`
* **全削除**: `copilot app delete` (課金停止のため、10分くらいかかりますが、作業終了後は必ず実行してください)