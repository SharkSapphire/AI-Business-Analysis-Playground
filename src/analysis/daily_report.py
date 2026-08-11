"""Build a rule-based daily business report from the daily KPI table."""

from pathlib import Path

import pandas as pd


CORE_METRICS = {
    "revenue": "收入",
    "order_count": "订单量",
    "conversion_rate": "转化率",
    "average_order_value": "客单价",
    "refund_rate": "退款率",
    "roi": "ROI",
}


def build_daily_report(
    daily_kpi: pd.DataFrame,
    report_date: str | pd.Timestamp,
) -> str:
    """Return a Markdown daily report comparing the date with prior periods."""

    data = daily_kpi.copy()
    data["date"] = pd.to_datetime(data["date"])
    report_date = pd.Timestamp(report_date).normalize()
    current_rows = data.loc[data["date"] == report_date]
    if current_rows.empty:
        raise ValueError(f"No KPI data found for {report_date.date()}.")

    current = current_rows.iloc[0]
    previous = _row_for_date(data, report_date - pd.Timedelta(days=1))
    prior_week = _row_for_date(data, report_date - pd.Timedelta(days=7))
    lines = [f"# 经营日报｜{report_date.date()}", "", "## 核心指标", ""]
    lines.append("| 指标 | 当日值 | 日环比 | 周同比 |")
    lines.append("| --- | ---: | ---: | ---: |")
    for column, label in CORE_METRICS.items():
        lines.append(
            f"| {label} | {_format_value(column, current[column])} | "
            f"{_format_change(_change(current[column], previous[column]))} | "
            f"{_format_change(_change(current[column], prior_week[column]))} |"
        )

    lines.extend(["", "## 自动解读", ""])
    insights = _build_insights(current, previous)
    lines.extend(f"- {insight}" for insight in insights)
    if current.get("event_names", ""):
        lines.append(f"- 当日关联业务事件：{current['event_names']}。")
    lines.extend(["", "> 当前为规则驱动的日报 MVP；后续将增加异常检测、分维度归因和 LLM 表达层。"])
    return "\n".join(lines)


def save_daily_report(report: str, output_path: str | Path) -> None:
    """Save a Markdown daily report."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")


def _row_for_date(data: pd.DataFrame, date: pd.Timestamp) -> pd.Series:
    rows = data.loc[data["date"] == date]
    if rows.empty:
        raise ValueError(f"Comparison KPI data missing for {date.date()}.")
    return rows.iloc[0]


def _change(current: float, comparison: float) -> float:
    return 0.0 if comparison == 0 else current / comparison - 1


def _format_change(value: float) -> str:
    return f"{value:+.1%}"


def _format_value(column: str, value: float) -> str:
    if column in {"conversion_rate", "refund_rate"}:
        return f"{value:.2%}"
    if column == "roi":
        return f"{value:.2f}"
    return f"{value:,.2f}"


def _build_insights(current: pd.Series, previous: pd.Series) -> list[str]:
    insights = []
    for column, label in CORE_METRICS.items():
        change = _change(current[column], previous[column])
        if abs(change) >= 0.10:
            direction = "上升" if change > 0 else "下降"
            insights.append(f"{label}较昨日{direction}{abs(change):.1%}，建议进入分维度诊断。")
    return insights or ["核心指标日环比波动均未超过 10%，经营表现整体稳定。"]
