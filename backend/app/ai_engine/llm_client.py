# app/ai_engine/llm_client.py

import os
import requests  # 【新增】用于请求本地小模型
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 初始化 DeepSeek 客户端
# DeepSeek 兼容 OpenAI SDK，只需修改 base_url
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com"
)


def call_deepseek(prompt: str) -> str:
    """
    调用 DeepSeek 模型，返回文本结果 (保留你原来的逻辑)
    """
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",  # 使用 deepseek-chat 模型
            messages=[
                {"role": "system", "content": "你是一个只输出纯 JSON 格式的智能助手。"},
                {"role": "user", "content": prompt},
            ],
            # 强制要求返回 JSON 格式（DeepSeek 支持此参数）
            response_format={"type": "json_object"},
            temperature=0.1,  # 调低温度，让输出更稳定、严谨
            max_tokens=500,
        )
        # 返回大模型的文本回复
        return response.choices[0].message.content
    except Exception as e:
        print(f"调用 DeepSeek API 失败: {e}")
        return ""


# ==========================================
# 【新增】本地小模型守门员函数
# ==========================================
def check_is_task_by_local_model(email_text: str) -> bool:
    """
    调用本地 8080 端口的 0.8B 小模型，快速判断是否包含任务。
    返回 True 表示有任务（放行），False 表示没任务（拦截，省钱）。
    """
    url = "http://127.0.0.1:8080/v1/chat/completions"
    payload = {
        "messages": [
            {"role": "user", "content": f"判断下面这段话是否包含需要执行的任务，只回答 YES 或 NO。内容：{email_text[:1000]}"}
        ],
        "temperature": 0.1
    }
    
    try:
        # 小模型在本地，速度极快，5秒超时绝对够
        response = requests.post(url, json=payload, timeout=5)
        result = response.json()['choices'][0]['message']['content'].strip().upper()
        return "YES" in result
    except Exception as e:
        print(f"⚠️ 本地小模型调用失败: {e}，默认放行交给大模型兜底。")
        return True  # 如果本地服务挂了，为了不耽误任务，默认放行