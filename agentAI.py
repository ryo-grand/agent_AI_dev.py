import requests
import json
import os

API_KEY = "..."

chat_history = [
    {"role": "system", "content": "あなたは親切で有能な開発パートナーです。"}
]

def ask_gpt(prompt):
    chat_history.append({"role": "user", "content": prompt})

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

    res = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers=headers,
        data=json.dumps(body)
    )

    reply = res.json()['choices'][0]['message']['content']
    chat_history.append({"role": "assistant", "content": reply})
    return reply


user_input = input("💬 作りたいアプリを教えてください:")

requirements_prompt = f"""
あなたはプロダクトマネージャーです。
以下の指令をもとに、アプリの要件を箇条書きで整理してください。

ユーザーの指令: {user_input}
"""
requirements = ask_gpt(requirements_prompt)
print("\n🧠 要件:\n", requirements)

# 🔸 ステップ3: 設計エージェント
design_prompt = f"""
あなたはソフトウェア設計者です。
以下の要件をもとに、設計をしてください:

- UIの構成
- データ構造
- ファイル構成案(例: main.py など)

要件: {requirements}
"""
design = ask_gpt(design_prompt)
print("\n📐 設計:\n", design)

# 🔸 ステップ4: 開発エージェント(コード生成)
code_prompt = f"""
あなたはPythonの開発者です。
以下の設計に基づいて、main.py のコードを作成してください。

設計: {design}
"""
code = ask_gpt(code_prompt)
print("\n💻 生成されたコード:\n", code)

# 🔸 ステップ5: ファイルに保存
os.makedirs("outputs", exist_ok=True)
with open("outputs/generated_app.py", "w", encoding="utf-8") as f:
    f.write(code)

print("\n✅ コードを outputs/generated_app.py に保存しました!")
