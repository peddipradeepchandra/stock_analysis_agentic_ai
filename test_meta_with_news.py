from app.judges.meta_judge import run_meta_judge

technical = {
    "technical_score": 65,
}

fundamental = {
    "fundamental_score": 40,
}

forensic = {
    "forensic_score": 20,
}

news = {
    "news_score": 40,
    "news_risk_level": "medium"
}

meta = run_meta_judge(
    technical=technical,
    fundamental=fundamental,
    forensic=forensic,
    news=news
)

print(meta)