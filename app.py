import streamlit as st
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="✍️",
    layout="wide",
)

# --- API Key Setup ---
def get_api_key():
    key = os.getenv("GEMINI_API_KEY", "")
    if not key:
        key = st.session_state.get("api_key", "")
    return key

def call_gemini(prompt: str) -> str:
    api_key = get_api_key()
    if not api_key:
        st.error("APIキーが設定されていません。サイドバーから入力してください。")
        return ""
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text
    except Exception as e:
        st.error(f"エラーが発生しました: {e}")
        return ""

# --- Sidebar ---
with st.sidebar:
    st.title("✍️ AI ライティングツール")
    st.divider()

    api_key_input = st.text_input(
        "Gemini APIキー",
        value=st.session_state.get("api_key", os.getenv("GEMINI_API_KEY", "")),
        type="password",
        help="Google AI Studio から取得したAPIキーを入力",
    )
    if api_key_input:
        st.session_state["api_key"] = api_key_input

    st.divider()
    tool = st.radio(
        "ツールを選択",
        [
            "🏠 ホーム",
            "📝 ブログ執筆",
            "📧 メール返信",
            "📄 文章要約",
            "✏️ 文体変換",
            "📱 SNS投稿文",
            "🔍 文章校正",
            "🤖 オールインワン",
        ],
    )

# ============================================================
# HOME
# ============================================================
if tool == "🏠 ホーム":
    st.title("✍️ AI ライティングツール")
    st.markdown("Gemini APIを使ったパーソナルライティングアシスタントです。")
    st.divider()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("📝 **ブログ執筆**\nテーマや概要を入力するだけで、SEOに強いブログ記事を自動生成します。")
        st.info("✏️ **文体変換**\n文章をフォーマル・カジュアル・丁寧語などに変換します。")
    with col2:
        st.info("📧 **メール返信**\n受信したメールの内容を入力すると、適切な返信文を作成します。")
        st.info("📱 **SNS投稿文**\nX(Twitter)・Instagram・LinkedInなど向けの投稿文を生成します。")
    with col3:
        st.info("📄 **文章要約**\n長い文章を指定した長さで分かりやすく要約します。")
        st.info("🔍 **文章校正**\n誤字脱字・文法・表現をチェックして改善案を提示します。")

    st.divider()
    st.success("👈 サイドバーからツールを選択してください。APIキーの入力もお忘れなく！")

# ============================================================
# BLOG
# ============================================================
elif tool == "📝 ブログ執筆":
    st.title("📝 ブログ執筆アシスタント")
    st.caption("テーマを入力するだけで、読みやすいブログ記事を生成します。")

    col1, col2 = st.columns([2, 1])
    with col1:
        topic = st.text_input("ブログのテーマ・タイトル", placeholder="例：初心者向けPythonの始め方")
        outline = st.text_area("概要・書きたいポイント（任意）", placeholder="例：インストール方法、基本文法、おすすめ学習リソース", height=100)
    with col2:
        tone = st.selectbox("文体", ["フレンドリー", "フォーマル", "カジュアル", "専門的"])
        length = st.selectbox("記事の長さ", ["短め（500字程度）", "普通（1000字程度）", "長め（2000字程度）"])
        audience = st.text_input("対象読者", placeholder="例：プログラミング初心者")

    if st.button("ブログ記事を生成", type="primary", use_container_width=True):
        with st.spinner("記事を執筆中..."):
            prompt = f"""あなたはプロのブログライターです。以下の条件でブログ記事を書いてください。

テーマ：{topic}
{"概要・ポイント：" + outline if outline else ""}
{"対象読者：" + audience if audience else ""}
文体：{tone}
長さ：{length}

要件：
- 魅力的なタイトルを付ける
- 見出し（##）を使って読みやすく構成する
- 読者の興味を引く書き出しにする
- SEOを意識したキーワードを自然に含める
- 最後にまとめを入れる
- Markdown形式で出力する"""

            result = call_gemini(prompt)
            if result:
                st.divider()
                st.markdown(result)
                st.download_button("📥 Markdownでダウンロード", result, file_name="blog.md", mime="text/markdown")

# ============================================================
# EMAIL REPLY
# ============================================================
elif tool == "📧 メール返信":
    st.title("📧 メール返信アシスタント")
    st.caption("受信メールの内容を貼り付けると、適切な返信文を作成します。")

    received = st.text_area("受信したメールの内容", placeholder="ここに受信メールの本文を貼り付けてください", height=200)

    col1, col2, col3 = st.columns(3)
    with col1:
        reply_tone = st.selectbox("返信の雰囲気", ["丁寧・ビジネス", "フレンドリー", "簡潔・シンプル", "謝罪", "断り"])
    with col2:
        sender_name = st.text_input("送信者名（任意）", placeholder="例：田中様")
        my_name = st.text_input("自分の名前（任意）", placeholder="例：山田太郎")
    with col3:
        intention = st.text_area("返信の意図・伝えたいこと（任意）", placeholder="例：会議の日程を承諾する", height=100)

    if st.button("返信文を生成", type="primary", use_container_width=True):
        if not received:
            st.warning("受信メールの内容を入力してください。")
        else:
            with st.spinner("返信文を作成中..."):
                prompt = f"""あなたはビジネスメールのプロです。以下のメールへの返信文を書いてください。

【受信メール】
{received}

{"【送信者名】" + sender_name if sender_name else ""}
{"【自分の名前】" + my_name if my_name else ""}
返信の雰囲気：{reply_tone}
{"【返信の意図】" + intention if intention else ""}

要件：
- 適切な挨拶から始める
- 受信内容を踏まえた自然な返信にする
- 件名も提案する
- 日本語で書く"""

                result = call_gemini(prompt)
                if result:
                    st.divider()
                    st.markdown(result)
                    st.download_button("📥 テキストでダウンロード", result, file_name="email_reply.txt", mime="text/plain")

# ============================================================
# SUMMARIZE
# ============================================================
elif tool == "📄 文章要約":
    st.title("📄 文章要約アシスタント")
    st.caption("長い文章を指定した形式・長さで要約します。")

    text = st.text_area("要約したい文章を入力", placeholder="ここに文章を貼り付けてください", height=250)

    col1, col2 = st.columns(2)
    with col1:
        summary_length = st.selectbox("要約の長さ", ["3行以内", "5行以内", "200字以内", "400字以内", "箇条書き3点", "箇条書き5点"])
    with col2:
        summary_style = st.selectbox("要約スタイル", ["標準", "小学生でも分かるように", "専門家向け", "ニュース風", "SNS投稿用"])

    keyword = st.text_input("重要キーワード（任意・このキーワードを中心に要約）", placeholder="例：AI、コスト削減")

    if st.button("要約する", type="primary", use_container_width=True):
        if not text:
            st.warning("要約する文章を入力してください。")
        else:
            with st.spinner("要約中..."):
                prompt = f"""以下の文章を要約してください。

【文章】
{text}

要約の長さ：{summary_length}
要約スタイル：{summary_style}
{"重要キーワード：" + keyword if keyword else ""}

要件：
- 指定した長さ・スタイルを厳守する
- 重要な情報を漏らさない
- 日本語で出力する"""

                result = call_gemini(prompt)
                if result:
                    st.divider()
                    st.subheader("要約結果")
                    st.markdown(result)
                    st.download_button("📥 ダウンロード", result, file_name="summary.txt", mime="text/plain")

# ============================================================
# STYLE CONVERSION
# ============================================================
elif tool == "✏️ 文体変換":
    st.title("✏️ 文体変換ツール")
    st.caption("文章のトーンや文体を自由に変換します。")

    text = st.text_area("変換したい文章", placeholder="ここに文章を入力してください", height=200)

    col1, col2 = st.columns(2)
    with col1:
        from_style = st.selectbox("現在の文体（参考）", ["自動検出", "カジュアル", "フォーマル", "口語", "書き言葉"])
    with col2:
        to_style = st.selectbox(
            "変換先の文体",
            ["フォーマル（ビジネス文書）", "カジュアル（友達向け）", "丁寧語", "タメ口", "論文・レポート調", "ニュース・記事調", "SNS向け（短くキャッチーに）", "子供向け（やさしい言葉）"],
        )

    if st.button("変換する", type="primary", use_container_width=True):
        if not text:
            st.warning("変換する文章を入力してください。")
        else:
            with st.spinner("変換中..."):
                prompt = f"""以下の文章を指定した文体に変換してください。

【元の文章】
{text}

変換先の文体：{to_style}

要件：
- 意味・内容を変えずに文体だけを変換する
- 変換後の文章のみを出力する（説明不要）
- 日本語で出力する"""

                result = call_gemini(prompt)
                if result:
                    col_orig, col_conv = st.columns(2)
                    with col_orig:
                        st.subheader("元の文章")
                        st.text_area("", text, height=200, disabled=True)
                    with col_conv:
                        st.subheader("変換後")
                        st.text_area("", result, height=200)
                    st.download_button("📥 ダウンロード", result, file_name="converted.txt", mime="text/plain")

# ============================================================
# SNS
# ============================================================
elif tool == "📱 SNS投稿文":
    st.title("📱 SNS投稿文ジェネレーター")
    st.caption("テーマからSNS向けの投稿文を自動生成します。")

    content = st.text_area("投稿したい内容・テーマ", placeholder="例：新しいカフェに行った。コーヒーが美味しかった。内装がおしゃれだった。", height=150)

    col1, col2, col3 = st.columns(3)
    with col1:
        platform = st.selectbox("プラットフォーム", ["X (Twitter)", "Instagram", "LinkedIn", "Facebook", "Threads", "note"])
    with col2:
        sns_tone = st.selectbox("投稿のトーン", ["フレンドリー", "プロフェッショナル", "ユーモラス", "感動的", "情報提供"])
    with col3:
        use_emoji = st.checkbox("絵文字を使う", value=True)
        use_hashtag = st.checkbox("ハッシュタグを付ける", value=True)

    num_variations = st.slider("バリエーション数", 1, 3, 2)

    if st.button("投稿文を生成", type="primary", use_container_width=True):
        if not content:
            st.warning("投稿したい内容を入力してください。")
        else:
            with st.spinner("投稿文を生成中..."):
                prompt = f"""以下の内容を{platform}向けの投稿文に変換してください。

【内容・テーマ】
{content}

プラットフォーム：{platform}
トーン：{sns_tone}
{"絵文字を適切に使用する" if use_emoji else "絵文字は使わない"}
{"関連するハッシュタグを末尾に付ける" if use_hashtag else "ハッシュタグは不要"}
バリエーション数：{num_variations}個

プラットフォーム別の文字数制限：
- X (Twitter)：140文字以内
- Instagram：2200文字以内
- LinkedIn：3000文字以内
- Facebook：制限なし
- Threads：500文字以内

要件：
- {num_variations}個の異なるバリエーションを番号付きで出力する
- それぞれ異なるアプローチで書く
- 日本語で出力する"""

                result = call_gemini(prompt)
                if result:
                    st.divider()
                    st.markdown(result)
                    st.download_button("📥 ダウンロード", result, file_name="sns_posts.txt", mime="text/plain")

# ============================================================
# PROOFREADING
# ============================================================
elif tool == "🔍 文章校正":
    st.title("🔍 文章校正・改善ツール")
    st.caption("誤字脱字・表現・構成をチェックして改善案を提示します。")

    text = st.text_area("校正したい文章", placeholder="ここに文章を貼り付けてください", height=250)

    col1, col2 = st.columns(2)
    with col1:
        check_items = st.multiselect(
            "チェック項目",
            ["誤字脱字", "文法・助詞", "表現の改善", "読みやすさ", "論理の流れ", "敬語の正確性"],
            default=["誤字脱字", "文法・助詞", "表現の改善"],
        )
    with col2:
        output_format = st.selectbox("出力形式", ["問題点の指摘 + 修正案", "修正済み全文のみ", "両方"])

    if st.button("校正する", type="primary", use_container_width=True):
        if not text:
            st.warning("校正する文章を入力してください。")
        else:
            with st.spinner("校正中..."):
                prompt = f"""以下の文章を校正してください。

【文章】
{text}

チェック項目：{', '.join(check_items)}
出力形式：{output_format}

要件：
- 問題箇所は「元の表現 → 修正案」の形式で示す
- 修正理由を簡潔に説明する
- 問題がない場合は「問題なし」と伝える
- 日本語で出力する"""

                result = call_gemini(prompt)
                if result:
                    st.divider()
                    st.markdown(result)
                    st.download_button("📥 ダウンロード", result, file_name="proofread.txt", mime="text/plain")

# ============================================================
# ALL-IN-ONE
# ============================================================
elif tool == "🤖 オールインワン":
    st.title("🤖 オールインワン ライティングアシスタント")
    st.caption("何でも自由に依頼できる万能ライティングAIです。チャット形式で会話できます。")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Display chat history
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Quick prompt buttons
    if not st.session_state.chat_history:
        st.markdown("**クイックスタート：**")
        col1, col2, col3, col4 = st.columns(4)
        quick_prompts = {
            col1: "ブログ記事のアイデアを10個出して",
            col2: "メールのテンプレートを作って",
            col3: "この文章を要約して",
            col4: "SNS投稿文を考えて",
        }
        for col, prompt_text in quick_prompts.items():
            with col:
                if st.button(prompt_text, use_container_width=True):
                    st.session_state.chat_history.append({"role": "user", "content": prompt_text})
                    with st.spinner("考え中..."):
                        system = "あなたはプロのライティングアシスタントです。ブログ執筆・メール作成・文章要約・SNS投稿文・文体変換・文章校正など、あらゆるライティング業務をサポートします。ユーザーの依頼に丁寧かつ的確に応えてください。日本語で回答してください。"
                        response = call_gemini(f"{system}\n\nユーザー：{prompt_text}")
                        if response:
                            st.session_state.chat_history.append({"role": "assistant", "content": response})
                    st.rerun()

    # Chat input
    user_input = st.chat_input("何でもライティングについて聞いてください...")
    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("考え中..."):
                history_text = "\n".join(
                    [f"{'ユーザー' if m['role'] == 'user' else 'アシスタント'}：{m['content']}" for m in st.session_state.chat_history[:-1]]
                )
                system = "あなたはプロのライティングアシスタントです。ブログ執筆・メール作成・文章要約・SNS投稿文・文体変換・文章校正など、あらゆるライティング業務をサポートします。ユーザーの依頼に丁寧かつ的確に応えてください。日本語で回答してください。"
                full_prompt = f"{system}\n\n【会話履歴】\n{history_text}\n\nユーザー：{user_input}" if history_text else f"{system}\n\nユーザー：{user_input}"
                response = call_gemini(full_prompt)
                if response:
                    st.markdown(response)
                    st.session_state.chat_history.append({"role": "assistant", "content": response})

    if st.session_state.chat_history:
        if st.button("🗑️ 会話をリセット", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
