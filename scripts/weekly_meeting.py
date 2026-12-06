#!/usr/bin/env python3
"""Weekly Gemini research + OpenAI creative proposals/chair + Claude risk audit."""
from __future__ import annotations
import logging
import os
import re
import sys
from datetime import date
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
STATUS = ROOT / "STATUS.md"
load_dotenv(ROOT / ".env")
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO").upper(),
                    format="%(asctime)s [%(levelname)s] %(message)s",
                    handlers=[logging.StreamHandler(sys.stdout)])
log = logging.getLogger("weekly-meeting")
GEMINI_MODEL = os.getenv("GEMINI_MODEL") or "gemini-2.5-flash"
OPENAI_MODEL = os.getenv("OPENAI_MODEL") or "gpt-4o-mini"
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL") or "claude-3-5-haiku-latest"


def required_key(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"環境変数 {name} が未設定です。GitHub Secretsを確認してください。")
    return value


def gemini_research(today: date) -> str:
    client = genai.Client(api_key=required_key("GEMINI_API_KEY"))
    prompt = f"""
調査基準日：{today.isoformat()}。日本市場について、現在から2〜4か月先の季節需要を調査。
A：アパレル・雑貨（ボタニカル、日常の小さな癒やし、セルフケア、パーソナルギフト）。
B：LINE絵文字、スマホ壁紙、デジタルメモ、KDP癒やし絵本・ぬりえ。
各領域で季節イベント、検索需要の兆候、SNSで伸びる投稿の切り口、色・モチーフ、
想定顧客、競合との差別化、低コスト検証案を整理。
可能な限り公開情報のURL・媒体名・確認日を付記し、事実と仮説を分ける。
閲覧数等が公開されていない場合はその旨を明記し、バズを断定しない。
最後にA/B各領域の有望な切り口を優先順位付きで3つずつ提示。
"""
    log.info("Gemini調査開始 model=%s", GEMINI_MODEL)
    response = client.models.generate_content(
        model=GEMINI_MODEL, contents=prompt,
        config=types.GenerateContentConfig(
            tools=[types.Tool(google_search=types.GoogleSearch())], temperature=0.4))
    result = (response.text or "").strip()
    if not result:
        raise RuntimeError("Geminiから空の調査結果が返されました。")
    return result


def openai_text(system: str, prompt: str) -> str:
    client = OpenAI(api_key=required_key("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model=OPENAI_MODEL, temperature=0.5,
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": prompt}])
    result = response.choices[0].message.content or ""
    if not result.strip():
        raise RuntimeError("OpenAIから空の応答が返されました。")
    return result.strip()


def creative_proposals(research: str, today: date) -> str:
    log.info("OpenAI企画担当開始")
    return openai_text(
        "あなたは小規模クリエイティブブランドの企画責任者です。低予算・少人数・在庫リスク最小化を優先。",
        f"""調査基準日：{today.isoformat()}
調査結果：
{research}

A（アパレル・雑貨）2案、B（LINE絵文字・デジタル商品）2案の計4案を提案。
4案を横展開できる共通ブランド世界観、色、モチーフ、短いコンセプトも設計。
各案に商品概要、顧客、差別化、制作工数、仮の価格帯、最小検証方法、販売チャネルを記載。
価格は仮説であり原価・手数料確認が必要と明記。既存作品・キャラクター・ブランドを模倣しない。
Markdownで出力。""")


def risk_audit(research: str, proposals: str) -> tuple[str, str]:
    prompt = f"""市場調査：
{research}

企画案：
{proposals}

各案を採用候補／要修正／見送りで評価し、以下を厳しく監査：
著作権・商標・意匠・既存キャラクター類似リスク、在庫・SKU・制作工数・外注費、
原価・手数料・送料を踏まえた価格設定、顧客の購入動機・競合・売れにくさ、
先に検証すべき仮説と撤退基準。法的判断は断定せず確認事項を示す。"""
    key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if key:
        try:
            import anthropic
            log.info("Claude監査開始 model=%s", ANTHROPIC_MODEL)
            client = anthropic.Anthropic(api_key=key)
            response = client.messages.create(
                model=ANTHROPIC_MODEL, max_tokens=5000, temperature=0.2,
                system="あなたは辛口の事業監査担当です。楽観論を排し、実行コストを厳しく検証します。",
                messages=[{"role": "user", "content": prompt}])
            result = "\n".join(block.text for block in response.content
                               if getattr(block, "type", "") == "text").strip()
            if result:
                return result, "Claude"
            raise RuntimeError("Claudeから空の監査結果が返されました。")
        except Exception as exc:
            log.warning("Claude監査失敗。OpenAIで代替します: %s", exc)
    else:
        log.info("ANTHROPIC_API_KEY未設定。OpenAI監査に切り替えます。")
    return openai_text(
        "あなたは辛口の事業監査担当です。楽観論を排し、法的判断は断定せず確認事項を示します。",
        prompt), "OpenAI（Claude代替）"


def chair_report(today: date, research: str, proposals: str, audit: str, auditor: str) -> str:
    log.info("OpenAI議長開始")
    return openai_text(
        "あなたは定例会議のファシリテーター議長です。結論と次の一週間の実行事項を明確にします。",
        f"""会議日：{today.isoformat()}
Gemini調査：
{research}

企画担当：
{proposals}

監査担当（{auditor}）：
{audit}

日本語Markdownで次の構成の議事録を作成：
1. 今週の結論・要点
2. A：アパレル・雑貨の最優先企画1案（理由・修正条件）
3. B：LINE絵文字・デジタル商品の最優先企画1案（理由・修正条件）
4. Canva用デザイン指示書（共通世界観、配色、モチーフ、構成、文字組み、媒体別展開）
5. X投稿文（本文120字以内。商品URLはリプライ用の[商品URL]枠として別記）
6. Instagramキャプション＋ハッシュタグちょうど10個
7. 今週の実行タスク（優先順位、成果物、完了条件）
8. リスク・要確認事項
9. 参考情報・出典（URLを維持。確認できない情報は未確認と明記）
小さく検証できる順にし、売上やSNS反応を保証しない。""")


def section(text: str, pattern: str, fallback: str) -> str:
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines)
                  if re.search(pattern, line, re.IGNORECASE)), None)
    if start is None:
        return fallback
    out = []
    for line in lines[start + 1:]:
        if re.match(r"^#{1,2}\\s", line):
            break
        out.append(line)
    return ("\n".join(out).strip() or fallback)[:1800]


def update_status(today: date, minutes: str, auditor: str) -> None:
    summary = section(minutes, r"今週の結論|会議サマリー", "詳細は最新レポートを確認してください。")
    picks = section(minutes, r"最優先企画|最優先おすすめ", "候補企画は最新レポートを確認してください。")
    tasks = section(minutes, r"今週の実行タスク|次のアクション", "最優先企画の小規模検証を行います。")
    STATUS.write_text(f"""# STATUS｜クリエイティブ副業プロジェクト

> 最終更新：{today.isoformat()}  
> 最新レポート：[週次AI会議レポート](reports/{today.isoformat()}-weekly-meeting.md)

## 現在のフェーズ
企画・市場検証フェーズ。対象：①アパレル・雑貨 ②LINE絵文字・デジタル商品  
監査担当：{auditor}

## 直近の定例会議サマリー
{summary}

## 現在の候補企画・優先案
{picks}

## 次にやるべきタスク
{tasks}

## 運用メモ
- 週次会議：毎週月曜日 09:00（日本時間）
- 手動実行：GitHub ActionsのWeekly AI MeetingからRun workflow
- 商品別進捗・価格・売上は [PRODUCTS.md](PRODUCTS.md) に記録
- 詳細は [最新レポート](reports/{today.isoformat()}-weekly-meeting.md) を参照
- APIキーはGitHub Secretsで管理し、ファイルやログに出力しない
""", encoding="utf-8")


def main() -> int:
    today = date.today()
    REPORTS.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS / f"{today.isoformat()}-weekly-meeting.md"
    log.info("週次AI会議開始: %s", today.isoformat())
    try:
        research = gemini_research(today)
        proposals = creative_proposals(research, today)
        audit, auditor = risk_audit(research, proposals)
        minutes = chair_report(today, research, proposals, audit, auditor)
        full = f"""# 週次マルチAI定例会議｜{today.isoformat()}

## 会議情報
- 調査：Gemini（{GEMINI_MODEL}）
- 企画：OpenAI（{OPENAI_MODEL}）
- 監査：{auditor}
- 議長：OpenAI（{OPENAI_MODEL}）

## 1. トレンド調査（Gemini）
{research}

## 2. 企画クリエイティブ担当（OpenAI）
{proposals}

## 3. 辛口リスク・収益監査担当（{auditor}）
{audit}

## 4. ファシリテーター議長による統合議事録
{minutes}

---
*AIによる調査・企画支援です。市場データ、権利関係、原価、販売条件は公開元・専門家・各販売サービスで再確認してください。*
"""
        report_path.write_text(full, encoding="utf-8")
        update_status(today, minutes, auditor)
        log.info("会議完了。レポートとSTATUS.mdを更新しました: %s", report_path)
        return 0
    except Exception:
        log.exception("週次AI会議に失敗。APIキー、モデル名、利用枠、通信状況を確認してください。")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
