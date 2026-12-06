# mm_first_repo

## このリポジトリについて
このリポジトリは、GitHubとChatGPTの連携テストを起点に、クリエイティブ副業の企画・制作・販売を支援する運用基盤へ拡張したものです。

## システム概要
毎週月曜日09:00（日本時間）にGitHub Actionsが起動し、次のマルチAI定例会議を実行します。

1. **Gemini Flash**：Google検索グラウンディングを利用し、2〜4か月先の日本市場トレンド・季節需要・SNS投稿切り口を調査
2. **OpenAI**：調査をもとにA/B各2案の商品企画を作成
3. **Claude**：著作権・商標、在庫、工数、価格、売れにくさを監査。Claudeのキー未設定・APIエラー時はOpenAIで代替
4. **OpenAI議長**：議論を統合し、A/B各1案の推奨、Canva指示書、X/Instagram投稿案、次のタスクを作成

### 対象領域
- **A：アパレル・雑貨** — ボタニカル、日常の癒やし、セルフケア、パーソナルギフト
- **B：LINE絵文字・デジタル商品** — スマホ壁紙、デジタルメモ、KDP向け癒やし絵本・ぬりえ

## ファイル構成
- scripts/weekly_meeting.py：週次AI会議の実行スクリプト
- .github/workflows/weekly_meeting.yml：月曜定期実行・手動実行・レポートのコミット
- reports/YYYY-MM-DD-weekly-meeting.md：日付別の会議レポート
- STATUS.md：現在のフェーズ、最新会議要点、候補企画、次のアクション
- PRODUCTS.md：企画から販売・売上までの商品台帳
- requirements.txt：Python依存ライブラリ
- .env.example：ローカル実行用環境変数の例（秘密鍵は含めない）

## 初期設定

### 1. GitHub Secretsを登録
リポジトリの **Settings → Secrets and variables → Actions → New repository secret** から登録してください。

必須：
- GEMINI_API_KEY
- OPENAI_API_KEY

任意：
- ANTHROPIC_API_KEY（未設定でもOpenAI監査で代替）

### 2. モデルの変更（任意）
Settings → Secrets and variables → Actions → Variables に以下を登録するとモデルを上書きできます。
- GEMINI_MODEL（初期値：gemini-3.5-flash-lite）
- OPENAI_MODEL（初期値：gpt-4o-mini）
- ANTHROPIC_MODEL（初期値：claude-haiku-5-5）

Gemini 3.5 Flash-Lite の Google 検索連携には有料 API プランが必要です。課金設定は利用者が確認してください。

モデル名・無料枠・料金・提供状況は変更されるため、各社の最新APIドキュメントと利用画面で確認してください。

### 3. 手動実行
GitHubの **Actions → Weekly AI Meeting → Run workflow** からいつでも実行できます。成功するとreports/に会議レポートが作成され、STATUS.mdが更新されて自動コミットされます。

## 状況報告の運用ルール
ユーザーが「今の状況報告して」と短く指示したら、必ずSTATUS.mdとreports/内の最新日付のレポートを読み、次の内容を簡潔に報告してください。

1. 現在のフェーズ
2. 直近会議の結論とA/Bの優先企画
3. 進行中アイテム
4. 次にやるべきタスク（優先順）

レポートがまだない場合は、初回会議未実施と明記してください。推測で進捗を補わないでください。

## 商品管理
企画を採用したらPRODUCTS.mdに商品IDを付けて登録し、デザイン・制作・販売開始・売上・顧客反応を更新してください。

## ローカル実行
Python 3.11以上を用意し、pip install -r requirements.txtを実行。 .env.exampleを.envにコピーしてキーを設定し、python scripts/weekly_meeting.pyで実行します。.envはGitにコミットしないでください。

## セキュリティ・注意事項
- APIキーはGitHub Secretsまたはローカルの.envで管理し、コード・レポート・ログに書かないでください。
- AIのトレンド調査は公開情報に基づく参考情報です。SNSの非公開指標や売上を保証しません。
- 著作権・商標・意匠・販売規約、原価・手数料・税務は販売前に必ず確認してください。
- Actionsの自動コミットにはリポジトリのActions権限設定が必要です（Workflow permissionsでRead and write permissionsを許可）。
