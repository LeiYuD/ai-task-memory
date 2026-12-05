import os
import botpy
import requests
from botpy.message import C2CMessage
from dotenv import load_dotenv

# 加载当前目录下的 .env
load_dotenv()

# 从环境变量获取后端地址
BACKEND_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000/api/v1")


class MyClient(botpy.Client):
    async def on_ready(self):
        print(f"✅ 智能助理「{self.robot.name}」已上线，等待对话...")

    async def on_c2c_message_create(self, message: C2CMessage):
        text = message.content.strip()
        print(f"📩 收到消息: {text}")

        if not text:
            return

        # 意图识别：判断用户是想查询还是添加任务
        if any(
            keyword in text for keyword in ["查询", "备忘录", "任务", "待办", "有什么"]
        ):
            await self.handle_query_task(message)
        else:
            await self.handle_add_task(message, text)

    async def handle_add_task(self, message: C2CMessage, text: str):
        """处理添加任务（调用后端对话接口）"""
        try:
            res = requests.post(
                f"{BACKEND_URL}/tasks/chat", json={"message": text}, timeout=10
            )
            if res.status_code == 200:
                data = res.json()
                reply_text = data.get("reply", "好的，已处理。")
            else:
                reply_text = "❌ 后端服务异常，请稍后再试。"
        except Exception as e:
            reply_text = f"❌ 连接后端失败: {e}"

        await message.reply(content=reply_text)

    async def handle_query_task(self, message: C2CMessage):
        """处理查询任务（获取收件箱和进行中的任务）"""
        try:
            candidates = requests.get(f"{BACKEND_URL}/tasks/candidates").json()
            in_progress = requests.get(
                f"{BACKEND_URL}/tasks/?status=IN_PROGRESS"
            ).json()

            reply_text = "📋 你的备忘录\n\n"

            reply_text += "【智能收件箱】\n"
            if candidates:
                for i, task in enumerate(candidates[:5], 1):
                    reply_text += f"{i}. {task['title']}\n"
            else:
                reply_text += "空空的~\n"

            reply_text += "\n【进行中】\n"
            if in_progress:
                for i, task in enumerate(in_progress[:5], 1):
                    reply_text += f"{i}. {task['title']}\n"
            else:
                reply_text += "暂无任务~\n"

        except Exception as e:
            reply_text = f"❌ 获取任务失败: {e}"

        await message.reply(content=reply_text)


if __name__ == "__main__":
    app_id = os.getenv("QQ_BOT_APP_ID")
    app_secret = os.getenv("QQ_BOT_APP_SECRET")

    if not app_id or not app_secret:
        print("❌ 错误: 未在 .env 中找到 QQ_BOT_APP_ID 或 QQ_BOT_APP_SECRET")
        exit(1)

    intents = botpy.Intents(public_messages=True)
    client = MyClient(intents=intents)
    print("正在启动 QQ 智能助理...")
    client.run(appid=app_id, secret=app_secret)
