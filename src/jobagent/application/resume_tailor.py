from __future__ import annotations

from typing import Any

from jobagent.domain.models import Job


def build_tailored_content(
    job: Job,
    profile: dict[str, Any],
    analysis: dict[str, Any],
) -> dict[str, Any]:
    basic = profile.get("basic", {})
    education = basic.get("education", {})

    name = str(basic.get("name", "")).strip()
    major = str(education.get("major", "")).strip()
    degree = str(education.get("degree", "")).strip()
    grad_year = str(education.get("graduationYear", "")).strip()
    city = str(basic.get("currentCity", "")).strip()

    keywords = analysis.get("jd_keywords", [])
    kw_text = "、".join(keywords) if keywords else "岗位要求相关能力"

    tailored_message = (
        f"您好，我关注到贵司的{job.name}岗位。"
        f"我目前是{grad_year}届{degree}毕业生，专业为{major}，"
        f"在{kw_text}方向有较强兴趣，也希望在{job.city or city}发展。"
        f"如果方便，期待进一步沟通，谢谢！"
    )

    tailored_resume_text = (
        f"{name}，{grad_year}届{degree}毕业生，专业为{major}。"
        f"当前求职方向与{job.name}相关，具备一定的数据处理与通用办公能力，"
        f"并对{kw_text}持续关注。适合投递{job.name}、产品助理、运营支持、数据分析等初级岗位。"
    )

    application_summary = (
        f"针对岗位《{job.name}》，候选人与岗位关键词“{kw_text}”具备一定匹配度，"
        f"当前评估分数为 {analysis.get('match_score', 0)} 分。"
    )

    return {
        "tailored_message": tailored_message,
        "tailored_resume_text": tailored_resume_text,
        "application_summary": application_summary,
    }
