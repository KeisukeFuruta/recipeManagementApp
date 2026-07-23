# レシピ管理アプリ

自分一人で使うレシピ管理アプリです。レシピのCRUD・カテゴリ分類・お気に入り機能に加えて、
X(旧Twitter)やInstagramなどSNSで見つけたレシピをURLで保存しておける機能を持ちます。

AIコース（スクール）の課題として、要件定義・設計・実装の各フェーズをAI支援ツール
（Claude Code）とともに進めながら開発しています。

## 機能

- レシピのCRUD（タイトル・説明・材料・分量・作り方手順・調理時間・人数分）
- カテゴリ分類（固定カテゴリから1つ選択）
- お気に入り機能（ON/OFF切り替え・一覧表示・並べ替え〔登録日順〕）
- 検索・フィルタ機能（キーワード・カテゴリ）
- 画像アップロード（1レシピにつき1枚。`USE_S3`設定でAWS S3とローカルファイルシステムを切り替え可能）
- SNS等で見つけたレシピのURL保存機能（材料・手順は任意入力）

詳細は[要件定義](docs/requirements.md)を参照。

## デモ

### レシピ新規作成（自作）

![新規レシピ作成のデモ](docs/media/recipe-create-demo.gif)

### お気に入り登録・一覧表示

![お気に入りのデモ](docs/media/favorite-demo.gif)

### 検索・カテゴリ絞り込み・並べ替え

![検索・フィルタのデモ](docs/media/search-filter-demo.gif)

### SNS等で見つけたレシピのURL保存

![URL保存のデモ](docs/media/url-save-demo.gif)

### レシピ編集（画像追加）・削除

![編集・削除のデモ](docs/media/edit-delete-demo.gif)

## 技術スタック

| レイヤー | 技術 |
|---|---|
| フロントエンド | Vue 3 + Vite + Vuetify |
| バックエンド | Python + Django + Django REST Framework |
| データベース | MySQL（v1のAWS構成ではEC2内のDockerコンテナで運用） |
| 画像保存 | EC2ローカルディスク |

バックエンドにDjangoを採用しているのは、現在参画中の案件で実際に使用している
フレームワークであり、課題を通じて実務に直結するスキルを深めたいためです。
フロントエンドはスマホでのレスポンシブ対応がしやすいVue 3 + Vuetifyを選定しました。

詳細・選定理由は[技術スタック](docs/tech-stack.md)を参照。

## 現在の進捗

1. ~~レシピのデータ構造（テーブル定義）を決める（MySQL / RDS想定）~~ → [ER図](docs/er-diagram.md)として完了
2. ~~画面のワイヤーフレームを作る~~ → [ワイヤーフレーム](docs/wireframes.md)として完了
3. ~~技術スタック（フロントエンド・バックエンドのフレームワーク）を選定する~~ → [技術スタック](docs/tech-stack.md)として完了
4. ~~フロントエンドの実装（ダミーデータで画面イメージを確認。バックエンド未接続）~~ → 完了
5. ~~バックエンド設計ドキュメント（画面遷移図・API設計等）の作成~~ → 完了
6. ~~バックエンドのプロジェクトセットアップ・API実装（Django + DRF）~~ → 完了（`backend/`）
7. ~~フロントエンドとバックエンドの接続（ダミーデータを実データに置き換え）~~ → 完了
8. ~~AWSインフラ構成の設計（無料枠に収まる1台構成）~~ → [AWSインフラ構成](docs/aws-infra-design.md)として完了
9. ~~AWSへの接続・デプロイ（サーバー構築・起動）~~ → 完了

## セットアップ（バックエンド）

フロントエンドは実データをAPI経由で取得するため、先にバックエンドを起動しておく。手順の詳細は[バックエンド環境構築手順](docs/backend-setup.md)を参照。

```
cd backend
docker compose up -d          # ローカルMySQL起動
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata categories_seed
python manage.py runserver 0.0.0.0:8000
```

`http://localhost:8000/api/` でAPIが起動する。

## セットアップ（フロントエンド）

```
cd frontend
npm install
npm run dev
```

`http://localhost:5173` で起動する（ポートは[技術スタック](docs/tech-stack.md)参照）。APIの接続先は`frontend/.env`の`VITE_API_BASE_URL`（デフォルト`http://localhost:8000/api`）で設定する。

## ドキュメント

| ドキュメント | 内容 |
|---|---|
| [要件定義](docs/requirements.md) | 対象ユーザー・機能一覧・システム構成 |
| [技術スタック](docs/tech-stack.md) | 使用技術・選定理由・ポート定義 |
| [ER図](docs/er-diagram.md) | データ構造・テーブル定義 |
| [ワイヤーフレーム](docs/wireframes.md) | 画面構成・レイアウト |
| [画面遷移図](docs/screen-transition.md) | 画面間の遷移 |
| [API設計](docs/api-design.md) | エンドポイント・リクエスト/レスポンス仕様 |
| [バックエンド環境構築手順](docs/backend-setup.md) | ローカル開発環境のセットアップ |
| [AWSインフラ構成](docs/aws-infra-design.md) | AWSデプロイ用のインフラ構成・無料枠の見積もり |

## 将来拡張（今回のスコープ外）

- 複数ユーザー対応（ユーザー登録・ログイン・認証）
- 画像の複数枚登録
- コメント・共有機能
- URLからのサムネイル・タイトル自動取得
- レシピ一覧のドラッグ＆ドロップによる手動並び替え
