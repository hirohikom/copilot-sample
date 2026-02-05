# 1. ベースイメージ: Python 3.9 が入った軽量なOSを使います
FROM python:3.11-slim

# 2. 作業ディレクトリ: コンテナ内の作業場所を /app に設定します
WORKDIR /app

# 3. ファイルのコピー: 今あるファイルをコンテナの中に入れます
COPY . .

# 4. ライブラリのインストール: requirements.txt に書かれたものを入れます
# --no-cache-dir は、インストール時の不要なキャッシュを残さない（軽くする）設定です
RUN pip install --no-cache-dir -r requirements.txt

# 5. 起動コマンド: サーバーを立ち上げます
# host 0.0.0.0 : 外からのアクセスを受け付ける設定
# port 8000    : AWS Copilotの標準ポートに合わせます
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]