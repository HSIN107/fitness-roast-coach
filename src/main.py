import json
import os
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

load_dotenv()


class NutritionReview(BaseModel):
    estimated_calories: int = Field(description="預估攝取的總熱量 (kcal)")
    protein_level: Literal["充足", "勉強合格", "嚴重缺乏"] = Field(
        description="蛋白質評級，只能選擇：充足、勉強合格、嚴重缺乏"
    )
    roast_comment: str = Field(
        min_length=1,
        max_length=120,
        description="使用繁體中文撰寫的毒舌、反向激勵教練點評，最多兩句",
    )
    action_item: str = Field(
        min_length=1,
        max_length=120,
        description="使用繁體中文撰寫的具體、可執行飲食改善建議",
    )


client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
)


def analyze_meal(meal_log: str) -> NutritionReview:
    prompt = f"""
    你是一位極度嚴格、毒舌但專業的健身健美教練。
    請分析學員今日的飲食紀錄，指出營養問題並給予毒舌評價。
    所有文字欄位都必須以繁體中文填寫，不可留白；熱量是估算值。
    點評最多兩句且不得人身攻擊；建議要具體。不可假設未提供的體重、
    腰圍變化、訓練目標或食物份量。

    學員打卡紀錄：
    {meal_log}
    """

    response = client.beta.chat.completions.parse(
        model=os.getenv("LLM_MODEL", "llama3.1"),
        messages=[
            {
                "role": "system",
                "content": "你是一位專業且講話一針見血的毒舌健身教練。",
            },
            {"role": "user", "content": prompt},
        ],
        response_format=NutritionReview,
    )

    parsed = response.choices[0].message.parsed
    if parsed is None:
        raise RuntimeError("LLM 未回傳符合 NutritionReview 的結構化結果")
    return parsed


if __name__ == "__main__":
    meal_log = input("請輸入今天吃了什麼（例如：早餐...；午餐...）：").strip()
    if not meal_log:
        raise ValueError("飲食紀錄不可為空，請至少輸入一餐。")

    print("正在由教練分析飲食紀錄...\n")
    result = analyze_meal(meal_log)

    print("=== 飲食分析結果 (結構化 JSON) ===")
    print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))
