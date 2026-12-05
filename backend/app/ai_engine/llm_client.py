import os
import requests
from openai import OpenAI
from dotenv import load_dotenv
from app.core.config import settings

load_dotenv()

# 初始化 DeepSeek 客户端
client = OpenAI(api_key=settings.DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")


def call_deepseek(prompt: str) -> str:
    """调用 DeepSeek 模型，返回纯 JSON 文本"""
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是一个只输出纯 JSON 格式的智能助手。"},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.1,
            max_tokens=500,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"调用 DeepSeek API 失败: {e}")
        return ""


def check_is_task_by_local_model(email_text: str) -> bool:
    """调用本地 0.8B 小模型，快速判断是否包含任务"""
    # 从 settings 动态读取小模型端口 (9931)
    url = settings.LOCAL_MODEL_URL
    payload = {
        "messages": [
            {
                "role": "user",
                "content": f"判断下面这段话是否包含需要执行的任务，只回答 YES 或 NO。内容：{email_text[:1000]}",
            }
        ],
        "temperature": 0.1,
    }

    try:
        response = requests.post(url, json=payload, timeout=5)
        result = response.json()["choices"][0]["message"]["content"].strip().upper()
        return "YES" in result
    except Exception as e:
        print(f"⚠️ 本地小模型调用失败: {e}，默认放行交给大模型兜底。")
        return True
