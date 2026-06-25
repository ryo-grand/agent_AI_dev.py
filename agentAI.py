import requests
import json
import os
import sys
from typing import Optional

# APIキーは環境変数 OPENAI_API_KEY から取得する（安全のためハードコードしない）
API_KEY = os.getenv("OPENAI_API_KEY")

# 初期の system メッセージ
chat_history = [
    {"role": "system", "content": "あなたは親切で有能な開発パートナーです。"}
]

# 設定: chat_history の最大長（過度に大きくならないようにする）
MAX_HISTORY_MESSAGES = 40  # 必要に応じて調整

def trim_history(history, max_messages=MAX_HISTORY_MESSAGES):
    # system メッセージは先頭に残し、その他を末尾から切り詰める
    if len(history) <= max_messages:
        return history
    # 常に先頭の system を残す想定
    system_msgs = [m for m in history if m["role"] == "system"]
    others = [m for m in history if m["role"] != "system"]
    trimmed = system_msgs + others[-(max_messages - len(system_msgs)):]
    return trimmed

def ask_gpt(prompt: str, timeout: int = 15) -> Optional[str]:
    if not API_KEY:
        print("ERROR: 環境変数 OPENAI_API_KEY が設定されていません。", file=sys.stderr)
        return None

    chat_history.append({"role": "user", "content": prompt})
    # 必要に応じて履歴をトリム
    global chat_history
    chat_history = trim_history(chat_history)

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    body = {
        "model": "gpt-4o",
        "messages": chat_history,
        "max_tokens": 1000,
        "temperature": 0.4
    }

    try:
        res = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            data=json.dumps(body),
            timeout=timeout
        )
        res.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"HTTP request failed: {e}", file=sys.stderr)
        return None

    try:
        data = res.json()
    except ValueError:
        print("ERROR: レスポンスが JSON ではありません。", file=sys.stderr)
        return None

    # 安全にレスポンスを取り出す
    choices = data.get("choices")
    if not choices or len(choices) == 0:
        print(f"ERROR: API レスポンスに choices がありません: {data}", file=sys.stderr)
        return None

    # chat completions の標準形を想定
    message = choices[0].get("message") or {}
    reply = message.get("content")
    if reply is None:
        # 互換性のため text フィールドもチェック（古いAPI形）
        reply = choices[0].get("text")

    if reply is None:
        print(f"ERROR: 応答が見つかりません: {data}", file=sys.stderr)
        return None

    chat_history.append({"role": "assistant", "content": reply})
    return reply

def run_interactive():
    user_input = input("💬 作りたいアプリを教えてください:")
    requirements_prompt = f"""
あなたはプロダクトマネージャーです。
以下の指令をもとに、アプリの要件を箇条書きで整理してください。

ユーザーの指令: {user_input}
"""
    requirements = ask_gpt(requirements_prompt)
    if requirements is None:
        print("要件の取得に失敗しました。")
        return
    print("\n🧠 要件:\n", requirements)

    design_prompt = f"""
あなたはソフトウェア設計者です。
以下の要件をもとに、設計をしてください:

- UIの構成
- データ構造
- ファイル構成案(例: main.py など)

要件: {requirements}
"""
    design = ask_gpt(design_prompt)
    if design is None:
        print("設計の取得に失敗しました。")
        return
    print("\n📐 設計:\n", design)

    code_prompt = f"""
あなたはPythonの開発者です。
以下の設計に基づいて、main.py のコードを作成してください。

設計: {design}
"""
    code = ask_gpt(code_prompt)
    if code is None:
        print("コード生成に失敗しました。")
        return
    print("\n💻 生成されたコード:\n", code)

    os.makedirs("outputs", exist_ok=True)
    outpath = os.path.join("outputs", "generated_app.py")
    try:
        with open(outpath, "w", encoding="utf-8") as f:
            f.write(code)
        print(f"\n✅ コードを {outpath} に保存しました!")
    except OSError as e:
        print(f"ファイル書き込みに失敗しました: {e}", file=sys.stderr)

if __name__ == "__main__":
    run_interactive()
