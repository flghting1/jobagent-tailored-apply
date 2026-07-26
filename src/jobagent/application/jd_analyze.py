from __future__ import annotations

from typing import Any

from jobagent.domain.models import Job


def _collect_profile_keywords(profile: dict[str, Any]) -> set[str]:
    keywords: set[str] = set()

    basic = profile.get("basic", {})
    education = basic.get("education", {})
    major = str(education.get("major", "")).strip()
    degree = str(education.get("degree", "")).strip()
    current_city = str(basic.get("currentCity", "")).strip()

    for value in (major, degree, current_city):
        if value:
            keywords.add(value.lower())

    hard_skills = profile.get("hardSkills", {}).get("skills", [])
    for item in hard_skills:
        name = str(item.get("name", "")).strip()
        if name:
            keywords.add(name.lower())

    return keywords


def _collect_job_keywords(job: Job) -> list[str]:
    raw = " ".join(
        [
            job.name or "",
            job.skills or "",
            job.experience or "",
            job.degree or "",
            job.company or "",
            job.area or "",
        ]
    ).lower()

    seeds = [
        "ai", "产品", "product", "数据", "excel", "sql",
        "需求", "分析", "原型", "运营", "助理", "marketing",
        "金融", "python", "沟通", "文档", "策划", "电商", "旅游", "ota"
    ]
    result = [kw for kw in seeds if kw in raw]
    return list(dict.fromkeys(result))


def analyze_job_against_profile(
    job: Job,
    profile: dict[str, Any],
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    context = context or {}

    profile_keywords = _collect_profile_keywords(profile)
    job_keywords = _collect_job_keywords(job)

    reason = str(context.get("reason", "") or "")
    risk = str(context.get("risk", "") or "")
    recommendation = str(context.get("recommendation", "") or "")
    score_hint = context.get("score")

    reason_lower = reason.lower()
    risk_lower = risk.lower()

    score = 35
    strengths: list[str] = []
    gaps: list[str] = []

    job_name = (job.name or "").lower()

    if "产品" in job_name:
        score += 15
        strengths.append("岗位方向与产品类目标相关")
    if "助理" in job_name:
        score += 10
        strengths.append("岗位对初级候选人更友好")
    if "ai" in job_name:
        score += 10
        strengths.append("岗位含AI方向关键词")
    if "运营" in job_name:
        score += 8
        strengths.append("岗位与运营方向相关")

    for kw in job_keywords:
        if kw in profile_keywords:
            score += 8
            strengths.append(f"简历画像命中岗位关键词：{kw}")

    exp = (job.experience or "").lower()
    if "1年" in exp or "经验不限" in exp or "应届" in exp:
        score += 10
        strengths.append("经验要求对初级候选人较友好")
    elif "3年" in exp or "5年" in exp:
        score -= 15
        gaps.append("岗位经验要求偏高")

    degree = (job.degree or "").lower()
    my_degree = str(profile.get("basic", {}).get("education", {}).get("degree", "")).lower()
    if degree and my_degree and degree in my_degree:
        score += 5
        strengths.append("学历要求基本匹配")

    if reason:
        strengths.append(reason)
        if "匹配" in reason or "相关" in reason:
            score += 10
        if "经验不限" in reason or "学历不限" in reason:
            score += 5
        if "电商" in reason_lower or "运营" in reason_lower or "销售" in reason_lower:
            score += 5

    if recommendation:
        strengths.append(f"平台建议：{recommendation}")

    if risk:
        gaps.append(risk)
        if "无直接经验" in risk or "经验不足" in risk:
            score -= 12
        if "薪资范围较宽" in risk or "需确认期望" in risk:
            score -= 4
        if "不匹配" in risk_lower:
            score -= 8

    if isinstance(score_hint, (int, float)):
        score = round(score * 0.7 + float(score_hint) * 0.3)

    score = max(0, min(100, int(score)))

    if not strengths:
        strengths.append("基础信息与岗位存在部分相关性")
    if not gaps:
        gaps.append("需结合项目经历进一步强化匹配表达")

    return {
        "match_score": score,
        "jd_keywords": job_keywords,
        "strengths": strengths[:6],
        "gaps": gaps[:6],
        "tailor_reason": f"岗位《{job.name}》结合平台评估信息后的匹配度约为 {score} 分。",
    }
