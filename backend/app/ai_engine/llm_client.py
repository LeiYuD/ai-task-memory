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
    """本地守门员：关键词硬规则兜底 + 0.8B 小模型判断，异常默认放行给云端"""
    text = (email_text or "").strip()
    if not text:
        return False

    lower = text.lower()

    # 1. 明确广告/无关词 -> 直接拦截，不问小模型
    ad_keywords = [
        "促销",
        "打折",
        "五折",
        "抢购",
        "优惠券",
        "退订",
        "无需回复",
        "中奖",
        "限时特卖",
        "广告",
        "推广",
        "订阅",
    ]
    if any(k in lower for k in ad_keywords):
        return False

    # 2. 明确任务词 -> 直接放行，交给云端大模型做最终确认
    task_keywords = [
        "提交",
        "截止",
        "ddl",
        "deadline",
        "周报",
        "组会",
        "开会",
        "会议",
        "发送给",
        "报名",
        "完成",
        "记得",
        "别忘了",
        "通知",
    ]
    if any(k in lower for k in task_keywords):
        return True

    # 3. 其余情况交给本地 0.8B 小模型
    url = settings.LOCAL_MODEL_URL
    prompt = (
        "你是一个严格的邮件守门员，只判断邮件是否需要收件人亲自执行待办任务。\n"
        "只输出 YES 或 NO，不要解释。\n"
        "YES：明确要求提交、发送、回复、参会、完成某事，或包含截止时间/DDL。\n"
        "NO：广告、促销、打折、抢购、退订、无需回复、系统通知、闲聊。\n"
        f"邮件内容：{text[:1000]}\n"
        "只输出 YES 或 NO："
    )
    payload = {
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
        "max_tokens": 5,
    }

    try:
        response = requests.post(url, json=payload, timeout=30)
        result = response.json()["choices"][0]["message"]["content"].strip().upper()
        return "YES" in result
    except Exception as e:
        print(f"⚠️ 本地小模型调用失败: {e}，默认放行交给大模型兜底。")
        return True
