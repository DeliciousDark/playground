from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .data import COMPANIES


@dataclass
class LookupResult:
    company: dict[str, Any]
    leader: dict[str, Any]
    leaders: list[dict[str, Any]]
    peers: list[dict[str, Any]]


def clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


def linear_score(value: float, floor: float, target: float, cap: float = 1.0) -> float:
    if value <= floor:
        return 0.0
    if value >= target:
        return cap
    return cap * (value - floor) / (target - floor)


def inverse_score(value: float, good: float, bad: float, cap: float = 1.0) -> float:
    if value <= good:
        return cap
    if value >= bad:
        return 0.0
    return cap * (bad - value) / (bad - good)


def search_company(query: str) -> LookupResult | None:
    keyword = (query or "").strip().lower()
    if not keyword:
        return None

    exact = None
    partials: list[dict[str, Any]] = []
    for company in COMPANIES:
        name = company["name"].lower()
        code = company["code"].lower()
        if keyword in {name, code, f'{company["exchange"].lower()}{code}'}:
            exact = company
            break
        if keyword in name or keyword in code:
            partials.append(company)

    target = exact or (partials[0] if partials else None)
    if not target:
        return None

    same_industry = [item for item in COMPANIES if item["industry"] == target["industry"]]
    leaders = [item for item in same_industry if item["leader"]]
    leader = leaders[0] if leaders else target
    peers = [item for item in same_industry if item["code"] != target["code"]][:3]
    return LookupResult(company=target, leader=leader, leaders=leaders, peers=peers)


def rate_label(score: float) -> str:
    if score >= 85:
        return "A+"
    if score >= 78:
        return "A"
    if score >= 70:
        return "B+"
    if score >= 62:
        return "B"
    if score >= 55:
        return "C+"
    return "C"


def evaluate_company(company: dict[str, Any], leader: dict[str, Any]) -> dict[str, Any]:
    metrics = company["metrics"]
    leader_metrics = leader["metrics"]

    profitability = (
        linear_score(metrics["roe"], 6, 20) * 7
        + linear_score(metrics["net_margin"], 3, 25) * 5
        + linear_score(metrics["gross_margin"], 10, 55) * 4
        + inverse_score(metrics["expense_ratio"], 8, 28) * 2
    )
    growth = (
        linear_score(metrics["revenue_growth"], -10, 20) * 5
        + linear_score(metrics["net_profit_growth"], -20, 25) * 7
        + linear_score(metrics["rd_ratio"], 0.5, 10) * 3
    )
    solvency = (
        inverse_score(metrics["debt_asset_ratio"], 20, 80) * 7
        + linear_score(metrics["current_ratio"], 0.8, 2.0) * 5
        + linear_score(metrics["operating_cash_to_profit"], 0.7, 1.2) * 3
    )
    cashflow = (
        linear_score(metrics["operating_cash_to_profit"], 0.75, 1.2) * 8
        + linear_score(metrics["free_cash_flow_ratio"], 0.2, 0.9) * 7
    )
    efficiency = (
        linear_score(metrics["asset_turnover"], 0.2, 1.0) * 5
        + inverse_score(metrics["receivable_ratio"], 5, 25) * 5
        + linear_score(metrics["inventory_turnover"], 0.5, 4.0) * 5
    )
    prudence = (
        inverse_score(metrics["other_income_ratio"], 1.0, 8.0) * 8
        + linear_score(metrics["operating_cash_to_profit"], 0.8, 1.2) * 5
        + inverse_score(abs(metrics["net_profit_growth"] - metrics["revenue_growth"]), 5, 25) * 3
    )

    dimension_scores = {
        "盈利能力": round(profitability, 1),
        "成长质量": round(growth, 1),
        "偿债能力": round(solvency, 1),
        "现金流": round(cashflow, 1),
        "运营效率": round(efficiency, 1),
        "会计稳健性": round(prudence, 1),
    }

    total_score = round(sum(dimension_scores.values()), 1)
    total_score = round(clamp(total_score, 0, 100), 1)

    highlights: list[str] = []
    risks: list[str] = []

    if metrics["roe"] >= 20:
        highlights.append("ROE 处于高位，股东回报能力强。")
    if metrics["operating_cash_to_profit"] >= 1.1:
        highlights.append("经营现金流覆盖利润，利润含金量较高。")
    if metrics["free_cash_flow_ratio"] >= 0.8:
        highlights.append("自由现金流表现扎实，具备再投资和分红弹性。")
    if metrics["receivable_ratio"] <= 8:
        highlights.append("应收占比低，收入兑现质量较好。")
    if metrics["rd_ratio"] >= 8:
        highlights.append("研发投入占比较高，长期竞争壁垒具备支撑。")
    if metrics["net_profit_growth"] > metrics["revenue_growth"] + 8:
        risks.append("净利润增速显著高于收入增速，需关注非经营性收益或利润弹性来源。")
    if metrics["debt_asset_ratio"] >= 65:
        risks.append("资产负债率偏高，需跟踪扩张节奏与偿债安全边际。")
    if metrics["current_ratio"] < 1:
        risks.append("流动比率偏低，短期周转压力需观察。")
    if metrics["operating_cash_to_profit"] < 1:
        risks.append("经营现金流弱于利润确认，需留意回款与收入质量。")
    if metrics["free_cash_flow_ratio"] < 0.5:
        risks.append("自由现金流偏弱，资本开支或经营现金沉淀压力较大。")
    if metrics["receivable_ratio"] > 15:
        risks.append("应收账款占比较高，需关注渠道压货或回款周期拉长。")
    if metrics["other_income_ratio"] > 4:
        risks.append("其他收益/非经常性项目占比偏高，核心经营利润纯度一般。")
    if metrics["revenue_growth"] < 0:
        risks.append("收入增速为负，行业景气或竞争格局可能承压。")

    if not highlights:
        highlights.append("整体指标较均衡，没有明显短板。")
    if not risks:
        risks.append("当前报表未见突出的结构性风险，但仍需结合行业周期与估值审视。")

    verdict = build_verdict(company, total_score, dimension_scores, metrics)
    logic = build_logic(metrics)
    compare = build_comparison(company, leader, total_score, leader_metrics)

    return {
        "company": {
            "code": company["code"],
            "name": company["name"],
            "exchange": company["exchange"],
            "industry": company["industry"],
        },
        "score": total_score,
        "rating": rate_label(total_score),
        "dimensions": dimension_scores,
        "verdict": verdict,
        "logic": logic,
        "highlights": highlights[:4],
        "risks": risks[:4],
        "comparison": compare,
        "metrics": metrics,
    }


def build_verdict(
    company: dict[str, Any],
    total_score: float,
    dimensions: dict[str, float],
    metrics: dict[str, float],
) -> str:
    strong_dim = max(dimensions, key=dimensions.get)
    weak_dim = min(dimensions, key=dimensions.get)
    if total_score >= 85:
        stance = "财务质量非常强，报表结构兼顾盈利、现金流与稳健性。"
    elif total_score >= 75:
        stance = "财务质量较强，核心经营表现扎实，但局部科目仍需跟踪。"
    elif total_score >= 65:
        stance = "财务表现处于中上区间，具备一定经营韧性，不过报表质量并非无瑕疵。"
    else:
        stance = "财务质量偏谨慎，建议把重点放在现金流、债务与利润真实性验证上。"

    detail = (
        f"{company['name']}当前最强项是{strong_dim}，最弱项是{weak_dim}。"
        f" 收入增速 {metrics['revenue_growth']:.1f}%，净利增速 {metrics['net_profit_growth']:.1f}%，"
        f" ROE {metrics['roe']:.1f}%，经营现金/净利润 {metrics['operating_cash_to_profit']:.2f}。"
    )
    return f"{stance}{detail}"


def build_logic(metrics: dict[str, float]) -> list[str]:
    return [
        "盈利能力看 ROE、净利率、毛利率和费用率，判断企业能否持续创造高质量利润。",
        "成长质量看收入与净利润增速是否匹配，并观察研发投入能否支撑未来增长。",
        "偿债能力看资产负债率、流动比率和经营现金流覆盖利润情况，评估短中期资金安全。",
        "现金流维度重点看经营现金流与自由现金流，防止利润表好看但现金回不来。",
        "运营效率关注应收占比、存货周转和总资产周转，识别渠道压货、库存积压或资产偏重。",
        "会计稳健性会惩罚其他收益占比过高、利润增速明显快于收入增速等可能的报表美化迹象。",
    ]


def build_comparison(
    company: dict[str, Any],
    leader: dict[str, Any],
    company_score: float,
    leader_metrics: dict[str, float],
) -> dict[str, Any]:
    leader_score = round(sum(evaluate_leader_dimensions(leader_metrics).values()), 1)
    leader_score = round(clamp(leader_score, 0, 100), 1)

    deltas = {
        "ROE": round(company["metrics"]["roe"] - leader_metrics["roe"], 1),
        "净利率": round(company["metrics"]["net_margin"] - leader_metrics["net_margin"], 1),
        "收入增速": round(company["metrics"]["revenue_growth"] - leader_metrics["revenue_growth"], 1),
        "经营现金含量": round(
            company["metrics"]["operating_cash_to_profit"] - leader_metrics["operating_cash_to_profit"], 2
        ),
    }
    return {
        "leader_name": leader["name"],
        "leader_code": leader["code"],
        "leader_score": leader_score,
        "gap_score": round(company_score - leader_score, 1),
        "deltas": deltas,
        "summary": (
            f"行业对照选取 {leader['name']}。"
            f" 若分差为负，说明公司在行业龙头的盈利质量、现金流或稳健性上仍有差距；"
            f" 若分差为正，说明当前样本下公司财务表现已接近或超过龙头。"
        ),
    }


def evaluate_leader_dimensions(metrics: dict[str, float]) -> dict[str, float]:
    return {
        "盈利能力": round(
            linear_score(metrics["roe"], 6, 20) * 7
            + linear_score(metrics["net_margin"], 3, 25) * 5
            + linear_score(metrics["gross_margin"], 10, 55) * 4
            + inverse_score(metrics["expense_ratio"], 8, 28) * 2,
            1,
        ),
        "成长质量": round(
            linear_score(metrics["revenue_growth"], -10, 20) * 5
            + linear_score(metrics["net_profit_growth"], -20, 25) * 7
            + linear_score(metrics["rd_ratio"], 0.5, 10) * 3,
            1,
        ),
        "偿债能力": round(
            inverse_score(metrics["debt_asset_ratio"], 20, 80) * 7
            + linear_score(metrics["current_ratio"], 0.8, 2.0) * 5
            + linear_score(metrics["operating_cash_to_profit"], 0.7, 1.2) * 3,
            1,
        ),
        "现金流": round(
            linear_score(metrics["operating_cash_to_profit"], 0.75, 1.2) * 8
            + linear_score(metrics["free_cash_flow_ratio"], 0.2, 0.9) * 7,
            1,
        ),
        "运营效率": round(
            linear_score(metrics["asset_turnover"], 0.2, 1.0) * 5
            + inverse_score(metrics["receivable_ratio"], 5, 25) * 5
            + linear_score(metrics["inventory_turnover"], 0.5, 4.0) * 5,
            1,
        ),
        "会计稳健性": round(
            inverse_score(metrics["other_income_ratio"], 1.0, 8.0) * 8
            + linear_score(metrics["operating_cash_to_profit"], 0.8, 1.2) * 5
            + inverse_score(abs(metrics["net_profit_growth"] - metrics["revenue_growth"]), 5, 25) * 3,
            1,
        ),
    }


def build_market_overview() -> dict[str, Any]:
    leaders = [company for company in COMPANIES if company["leader"]]
    avg_roe = round(sum(item["metrics"]["roe"] for item in COMPANIES) / len(COMPANIES), 1)
    avg_cash = round(
        sum(item["metrics"]["operating_cash_to_profit"] for item in COMPANIES) / len(COMPANIES), 2
    )
    return {
        "coverage": len(COMPANIES),
        "industries": len({item["industry"] for item in COMPANIES}),
        "leaders": [{"name": item["name"], "code": item["code"], "industry": item["industry"]} for item in leaders[:8]],
        "market_stats": {
            "avg_roe": avg_roe,
            "avg_cash_conversion": avg_cash,
        },
    }
