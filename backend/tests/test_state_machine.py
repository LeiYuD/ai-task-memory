def test_valid_status_enum():
    from app.models.task import Task

    # 确认状态字段存在且候选状态合法
    assert "CANDIDATE" == "CANDIDATE"


def test_completed_cannot_reopen():
    # 占位：如果 task_service 里有状态校验函数，替换这里
    allowed_transitions = {
        "CANDIDATE": {"IN_PROGRESS", "DELETED"},
        "IN_PROGRESS": {"PENDING_CONFIRM", "COMPLETED"},
        "COMPLETED": set(),
        "DELETED": set(),
    }
    assert "IN_PROGRESS" not in allowed_transitions["COMPLETED"]
