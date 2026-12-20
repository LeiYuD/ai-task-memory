from difflib import SequenceMatcher


def is_duplicate(a: str, b: str, threshold: float = 0.85) -> bool:
    return SequenceMatcher(None, a.strip(), b.strip()).ratio() >= threshold


def test_similar_titles_duplicate():
    assert is_duplicate("周五前提交Q3预算表", "周五前提交 Q3 预算表")


def test_different_titles_not_duplicate():
    assert not is_duplicate("周五交预算", "明天开周会")
