# 暴躁教練：健身飲食打卡分析器

輸入一天的飲食紀錄，讓 AI 健身教練以 JSON 回傳預估熱量、蛋白質評級、飲食點評與可執行的改善建議。專案使用 OpenAI 相容 API；預設在本機透過 Ollama 執行 Llama 3.1。

## 功能

- 以自然語言輸入早餐、午餐、晚餐與點心。
- 回傳預估總熱量、蛋白質評級、教練點評及改善建議。
- 使用 Pydantic 定義輸出結構，蛋白質評級限定為「充足」、「勉強合格」或「嚴重缺乏」；點評和建議不可為空。
- 可透過環境變數切換至其他 OpenAI 相容服務。

## 使用工具與 AI 流程

| 工具 | 用途 |
| --- | --- |
| Python 3.10+ | 執行命令列程式及呼叫模型 |
| uv | 建立專案環境、安裝並鎖定 Python 依賴 |
| OpenAI Python SDK | 以 OpenAI 相容 API 傳送提示，並使用 `chat.completions.parse` 讀取結構化回覆 |
| Pydantic | 定義 `NutritionReview` 輸出模型與欄位限制，供結構化回覆解析及驗證 |
| Ollama + Llama 3.1 | 預設的本機推論服務與語言模型；也可改接其他 OpenAI 相容服務 |

程式會把飲食文字與「繁體中文、簡短點評、勿臆測未提供資訊」等指示送給模型，再依 `NutritionReview` 解析回覆。這不是微調模型，也不會自動查詢食物營養資料庫；分析內容由模型根據輸入生成。

## 安裝與執行

先安裝 [uv](https://docs.astral.sh/uv/) 和 [Ollama](https://ollama.com/)，再於專案目錄執行：

```powershell
ollama pull llama3.1
uv sync
Copy-Item .env.example .env
uv run python src/main.py
```

若 Ollama 尚未啟動，請另開終端機執行 `ollama serve`。程式預設連線至 `http://localhost:11434/v1`，使用模型 `llama3.1`。啟動後，在提示出現時輸入一日飲食，例如：

```text
早餐：蛋餅和無糖豆漿；午餐：雞腿便當；晚餐：牛肉麵
```

`.env` 可設定下列變數；使用範例中的 Ollama 預設值時，不需要 API 金鑰：

```dotenv
OPENAI_API_KEY=ollama
OPENAI_BASE_URL=http://localhost:11434/v1
LLM_MODEL=llama3.1
```

若改用其他 OpenAI 相容服務，請將 `OPENAI_BASE_URL`、`LLM_MODEL` 和 `OPENAI_API_KEY` 改為該服務提供的設定。`.env` 已加入 `.gitignore`，請勿提交 API 金鑰。

## 實際執行結果

以下是 **2026-12-02** 在本機以 Ollama `llama3.1:latest` 執行 `uv run python src/main.py` 的一次實際回應。輸入是用來測試程式的範例飲食，不代表任何人的真實飲食紀錄；模型每次生成的內容可能不同。

輸入：

```text
早餐：蛋餅和無糖豆漿；午餐：雞腿便當；晚餐：牛肉麵
```

模型輸出：

```json
{
  "estimated_calories": 1200,
  "protein_level": "勉強合格",
  "roast_comment": "蛋餅和無糖豆漿?這根本就是一杯無糖豆漿加點蛋白粉的自助餐!蛋白質量只有3克,這根本就是浪費時間!",
  "action_item": "增強蛋白質攝取,並且調整食物份量,避免過度飢餓"
}
```

這是模型原始生成結果，不是經營養資料庫或專業人士核實的紀錄；例如輸入沒有提供份量，模型仍可能產生不準確的數值或推論。熱量與營養建議僅供參考，不能取代營養師、醫師或個人化醫療建議。

## 專案結構

```text
.
├── docs/
│   └── index.html       # GitHub Pages 作品展示頁
├── src/
│   └── main.py          # CLI、提示與結構化回覆模型
├── .env.example         # 本機服務預設設定
├── pyproject.toml       # 專案資訊與依賴
└── uv.lock              # 鎖定的依賴版本
```
