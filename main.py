import json
import streamlit as st
from google import genai
from google.genai import types

# ページの設定
st.set_page_config(page_title="文章論理破綻チェッカー", layout="centered")

# サイドバー：APIキーの入力（パスワード形式で安全に管理）
st.sidebar.title("設定")
api_key = st.sidebar.text_input(
    "Google Gemini API キーを入力してください", type="password"
)

# メイン画面のUI
st.title("🔍 文章論理破綻チェッカー")
st.write(
    "入力された文章の「感情的バイアス」と「自己矛盾」をGeminiが分析します。"
)

# テキスト入力エリア
user_text = st.text_area(
    "分析したいテキストを入力してください", height=200, placeholder="ここに文章を入力..."
)

# 鑑定ボタン
if st.button("鑑定する"):
    # バリデーションチェック
    if not api_key:
        st.error(
            "サイドバーにGemini APIキーを入力してください。", icon="🚨"
        )
    elif not user_text.strip():
        st.warning("分析する文章を入力してください。", icon="⚠️")
    else:
        with st.spinner("分析中..."):
            try:
                # Gemini クライアントの初期化 (google-genai SDK 準拠)
                client = genai.Client(api_key=api_key)

                # 分析用のプロンプト（JSON形式での出力を厳格に指示）
                prompt = f"""
                以下のテキストについて、「感情的バイアス」と「自己矛盾」の2点のみを厳密に分析し、指定されたJSONフォーマットのみで返答してください。余計な挨拶や解説は一切含めないでください。

                【分析対象のテキスト】
                {user_text}

                【出力フォーマット】
                {{
                  "emotional_bias": "感情的バイアスに関する分析結果（有無とその理由）",
                  "self_contradiction": "自己矛盾に関する分析結果（有無とその理由）"
                }}
                """

                # APIの呼び出し（JSON出力を強制する構造化出力を設定）
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.1,  # 分析のブレを抑えるために低めに設定
                    ),
                )

                # レスポンスの検証と表示
                if response.text:
                    # JSONとしてパースできるかチェック（念のため）
                    parsed_json = json.loads(response.text)
                    st.success("分析が完了しました。")
                    st.json(parsed_json)
                else:
                    st.error(
                        "APIから有効な返答が得られませんでした。", icon="❌"
                    )

            except json.JSONDecodeError:
                st.error(
                    "Geminiからの返答をJSONとして読み込めませんでした。返答内容:",
                    icon="❌",
                )
                st.code(response.text)
            except Exception as e:
                st.error(
                    f"エラーが発生しました: {str(e)}", icon="❌"
                )