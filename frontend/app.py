import streamlit as st  # 画面を作るライブラリ
import requests         # APIと通信するライブラリ
import os               # 設定（環境変数）を読み込むライブラリ

# ---------------------------------------------------------
# 設定: バックエンドの場所を決める
# ---------------------------------------------------------
# ここが一番重要です！
# 自分のPCで動かす時は "http://localhost:8000" を使い、
# AWS上で動かす時は、Copilotが設定した環境変数 "API_URL" を使います。
# これにより、コードを書き換えずにどこでも動くようになります。
API_URL = os.getenv("API_URL", "http://localhost:8000")

# 画面のタイトルを表示
st.title("🔢 初心者向け 計算アプリ")
st.write("バックエンドのAPIと通信して、計算結果を表示します。")

# ---------------------------------------------------------
# 1. 入力フォームの作成
# ---------------------------------------------------------
st.header("数字を入力してください")

# 数字を入力するテキストボックス (小数が扱える number_input)
# value=2.0 は初期値です
num_1 = st.number_input("数字1 (基数)", value=2.0, step=0.1)

# 数字を選ぶプルダウン (selectbox)
# options=[...] の中身が選択肢になります
num2 = st.selectbox(
    "数字2 (指数: 何乗しますか？)",
    options=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    index=1  # index=1 なので、リストの2番目「2」が初期選択になります
)

# ---------------------------------------------------------
# 2. 送信ボタンと通信処理
# ---------------------------------------------------------
# ボタンが押された時だけ、以下のブロックを実行します
if st.button("計算を実行する 🚀"):
    
    # ユーザーには「計算中...」と表示して待ってもらいます
    with st.spinner("APIに問い合わせています..."):
        
        # バックエンドに送る荷物（データ）を作ります
        # キー名（num1, num2）は、バックエンドの定義と合わせる必要があります
        payload = {"num1": num_1, "num2": num2}
        
        try:
            # requests.post でデータを送信します
            # timeout=5 は「5秒返事がなかったら諦める」という設定です
            response = requests.post(f"{API_URL}/calculate", json=payload, timeout=5)
            
            # ステータスコード 200 は「成功」の意味です
            if response.status_code == 200:
                # 返ってきたデータ（JSON）を取り出します
                data = response.json()
                
                # 結果を緑色のボックスで表示します
                st.success(f"計算結果: {data['calc_result']}")
                
                # 詳細情報を小さく表示します
                st.info(f"APIからの返答詳細: {data}")
                
            else:
                # 200以外（エラー）が返ってきた場合
                st.error(f"エラーが発生しました。ステータスコード: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            # そもそもサーバーが見つからない場合
            st.error(f"バックエンドに接続できませんでした。\n接続先: {API_URL}")
            
        except Exception as e:
            # その他の予期せぬエラー
            st.error(f"予期せぬエラーが発生しました: {e}")