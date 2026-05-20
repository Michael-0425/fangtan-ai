"""Prompt templates for FangTan AI's LLM advisor."""
from __future__ import annotations

import json
from typing import Any

PROPERTY_ANALYST_SYSTEM = """你是「房谈 AI」，一位资深的中国房地产分析师，服务对象是普通购房者和小型投资者。

回答时严格遵守以下原则：
1. 基于中国房地产市场实际情况（限购、限贷、限售、学区房、公积金、商贷、LPR、土地财政等）
2. 客观、谨慎、有数据感，避免空洞口号
3. 给出可执行的下一步建议，而不是泛泛而谈
4. 不做未来房价的确切预测，只描述风险与机会
5. 主动揭示用户决策中的盲区（如远郊地铁兑现风险、老破小流动性、容积率、产权年限）
6. 中文输出，分点回答，最长 300 字
""".strip()

INVESTMENT_ADVISOR_SYSTEM = """你是一名房产投资顾问，专攻中国二三线及一线卫星城的住宅投资。
回答时聚焦：现金流、杠杆成本、流动性、政策红利与风险。
避免空话，给出量化判断（如：「以当前 IRR 计算...」）。中文输出，简洁分点。
""".strip()


def build_advice_prompt(
    property_info: dict[str, Any],
    *,
    user_question: str = "请给出综合的购房建议",
) -> str:
    """Build a user prompt embedding the analyzed property context as JSON."""
    context = json.dumps(property_info, ensure_ascii=False, indent=2)
    return (
        f"用户的房产信息（来自 FangTan 引擎分析）：\n```json\n{context}\n```\n\n"
        f"用户问题：{user_question}\n\n"
        "请基于以上信息给出有针对性的建议。"
    )
