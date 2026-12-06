# mm_first_repo

## このリポジトリについて
このリポジトリは、GitHubとChatGPTの連携テストを起点に、クリエイティブ副業の企画・制作・販売を支援する運用基盤へ拡張したものです。

## システム概要
毎週月曜日09:00（日本時間）にGitHub Actionsが起動し、次のマルチAI定例会議を実行します。

1. **Gemini Flash-Lite（無料枠向け）**：Google検索連携（Grounding）は使わず、通常のテキスト生成だけで2〜4か月先の季節需要・商品トレンドの仮説とSNS投稿案を作成。リアルタイムの市場調査ではありません
2. **OpenAI**：調査をもとにA/B各2案の商品企画を作成
3. **Claude**：著作権・商標、在庫、工数、価格、売れにくさを監査。Claudeのキー未設定・APIエラー時はOpenAIで代替
4. **OpenAI議長**：議論を統合し、A/B各1案の推奨、Canva指示書、X/Instagram投稿案、次のタスクを作成

### 対象領域
- **A：アパレル・雑貨** — ボタニカル、日常の癒やし、セルフケア、パーソナルギフト
- **B：LINE絵文字・デジタル商品** — スマホ壁紙、デジタルメモ、KDP向け癒やし絵本・ぬりえ

## Bloom & Beam の運用方針
花・ボタニカルを中心に、上品さと鮮やかさを両立。AはSUZURIの受注生産型デザイン商品、BはLINE絵文字・壁紙・デジタルメモ・ぬりえを優先します。食品・化粧品・アロマ製造・在庫仕入れは対象外です。

毎回、直近の議事録・STATUS.md・PRODUCTS.mdを参考データとして読み込みます（各ファイル最大24,000文字、末尾優先）。同日再実行では同日の既存議事録を引き継ぎ、成功時に同日分を上書きします。実際の完了・売上・顧客反応はPRODUCTS.mdに記録してください。AIは完了を推測せず、未確認事項を区別します。これらの業務データは会議処理に必要な範囲でAI APIへ送信されるため、個人情報や秘密情報は記載しないでください。

STATUS.mdにはA/B別の優先案と前回タスクの引継ぎを表示します。議事録は外部検索なしの仮説分析であり、出典や需要の正確性は人による確認が必要です。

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

**無料プラン運用方針**：Geminiでは Google検索連携（Grounding / `google_search` ツール）を使用せず、通常テキスト生成のみを利用します。Geminiの請求先設定や有料プランへの移行は不要です。ただし無料枠の利用可否・上限やモデル提供状況はアカウント・地域・時期で異なり、上限超過時にはAPIが失敗することがあります。追加課金しないためGoogle側の請求先は設定しないでください。

**注意**：Geminiには外部検索手段を与えていないため、最新の検索数・SNSトレンド・競合データは取得できません。議事録の「調査」は仮説分析で、数値・出典・URLを捏造しない設計です。OpenAIとClaudeのAPIは別サービスで、Gemini無料枠とは別に料金が発生する場合があります。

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
- Geminiによる調査は外部検索なしの仮説分析です。最新の市場情報やSNS指標を取得・確認しているわけではありません。売上を保証しません。
- 著作権・商標・意匠・販売規約、原価・手数料・税務は販売前に必ず確認してください。
- Actionsの自動コミットにはリポジトリのActions権限設定が必要です（Workflow permissionsでRead and write permissionsを許可）。
