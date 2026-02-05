# 1. ベースイメージ
FROM python:3.11-slim

# 2. 作業ディレクトリ
WORKDIR /app

# 3. ファイルコピー
COPY . .

# 4. ライブラリインストール
RUN pip install --no-cache-dir -r requirements.txt

# 5. ポートの公開（ドキュメント用）
# Streamlitはデフォルトで 8501番ポートを使います
EXPOSE 8501

# 6. 起動コマンド
# --server.address=0.0.0.0 : 外部公開用
# --server.port=8501       : ポート指定
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]