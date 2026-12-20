from sqlalchemy.orm import Session
from app.models.message import Message
from app.models.task import Task
from app.ai_engine import extract_task_from_text
from app.ai_engine.llm_client import check_is_task_by_local_model
from app.core.config import settings
from datetime import datetime
import requests


def get_unprocessed_messages(db: Session, limit: int = 10):
    return db.query(Message).filter(Message.is_processed == 0).limit(limit).all()


def send_qq_notification(title: str, sender: str):
    """通过 QQ 官方 API 发送主动通知"""
    openid = settings.MY_QQ_OPENID
    if not openid:
        print("⚠️ 未配置 MY_QQ_OPENID，跳过 QQ 推送。")
        return

    try:
        # 1. 获取 AccessToken
        token_url = "https://bots.qq.com/app/getAppAccessToken"
        token_payload = {
            "appId": settings.QQ_BOT_APP_ID,
            "clientSecret": settings.QQ_BOT_APP_SECRET,
        }
        token_res = requests.post(token_url, json=token_payload, timeout=5).json()
        access_token = token_res.get("access_token")

        if not access_token:
            print(f"❌ 获取 QQ AccessToken 失败: {token_res}")
            return

        # 2. 发送消息
        headers = {
            "Authorization": f"QQBot {access_token}",
            "Content-Type": "application/json",
        }
        payload = {
            "content": f"📬 抓到新任务啦！\n【任务】{title}\n【来源】{sender}",
            "msg_type": 0,
        }

        push_url = f"https://api.sgroup.qq.com/v2/users/{openid}/messages"
        res = requests.post(push_url, headers=headers, json=payload, timeout=5)

        if res.status_code == 200:
            print("✅ QQ 通知发送成功！")
        else:
            print(f"❌ QQ 通知发送失败: {res.text}")

    except Exception as e:
        print(f"❌ 发送 QQ 通知异常: {e}")


def process_message_with_ai(db: Session, message: Message, user_threshold: float = 0.7):
    """处理单封邮件：有附件直通；无附件走小模型过滤 -> 大模型提取 -> 存库 -> QQ 推送"""
    time_str = (
        message.msg_time.strftime("%Y-%m-%d %H:%M:%S") if message.msg_time else "未知"
    )
    email_context = (
        f"邮件接收时间: {time_str}\n"
        f"发件人: {message.sender_name}\n"
        f"主题: {message.subject}\n"
        f"正文: {message.content}"
    )

    # 1. 有附件直接放行，避免正文为空时被本地小模型误拦
    if getattr(message, "has_attachment", 0) == 1:
        print(
            f"✅ [附件直通] 邮件包含附件，跳过本地小模型，直接交给 DeepSeek：{message.subject}"
        )
    else:
        # 2. 无附件走小模型过滤
        if not check_is_task_by_local_model(email_context):
            print(f"❌ [小模型拦截] 无关邮件，跳过：{message.subject}")
            message.is_processed = 2
            db.commit()
            return

        print(f"✅ [小模型放行] 发现任务迹象，调用 DeepSeek 提取：{message.subject}")

    # 3. 大模型提取
    ai_result = extract_task_from_text(email_context)

    if ai_result.get("has_task") and ai_result.get("confidence", 0) >= user_threshold:
        task_data = ai_result.get("task_data", {})
        deadline_str = task_data.get("deadline")
        deadline = None
        if deadline_str:
            try:
                deadline = datetime.strptime(deadline_str, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                pass

        # 4. 写入数据库
        new_task = Task(
            user_id=message.user_id,
            source_msg_id=message.id,
            title=task_data.get("title", "未命名任务"),
            description=task_data.get("description", ""),
            deadline=deadline,
            status="CANDIDATE",
            confidence=ai_result.get("confidence", 1.0),
        )
        db.add(new_task)
        db.commit()

        # 5. 触发 QQ 推送
        send_qq_notification(title=new_task.title, sender=message.sender_name)

    message.is_processed = 1
    db.commit()
