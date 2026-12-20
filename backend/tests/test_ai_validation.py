import pytest
from pydantic import ValidationError
from app.schemas.task_schema import TaskCreate  # 如果类名不对，改成你 schemas 里实际的


def test_empty_title_rejected():
    with pytest.raises(ValidationError):
        TaskCreate(title="", description="test")


def test_valid_task_accepted():
    t = TaskCreate(title="提交报告", description="周五前", user_id=1)
    assert t.title == "提交报告"
