# 技術スタック

## 選定方針
- Java(Spring Boot)・React・PostgreSQLは使用しない（別プロジェクトTaskManagementで使用済みのため今回は対象外）
- フロントエンドはスマホでのレスポンシブ対応がしやすいことを優先
- バックエンドは、現在の実務で使用しているDjangoを採用し、キャリアに繋がる学習にする

## フロントエンド

| 項目 | 技術 |
|---|---|
| フレームワーク | Vue 3 |
| 言語 | JavaScript |
| ビルドツール | Vite |
| UIコンポーネント | Vuetify（スマホ向けのレスポンシブ対応コンポーネントが標準で揃っている） |

## バックエンド

| 項目 | 技術 |
|---|---|
| 言語 | Python |
| フレームワーク | Django + Django REST Framework（REST API構築用） |
| O/R マッパー | Django ORM |
| 画像アップロード連携 | django-storages + boto3（S3への保存） |

## データベース・ストレージ

| 項目 | 技術 |
|---|---|
| DB | MySQL（AWS RDS） |
| 画像保存 | AWS S3 |

- ローカル開発時（AWS未接続の間）はDjango標準の`FileSystemStorage`でPC上の`media/`フォルダに保存し、AWS接続後は`django-storages`経由でS3に切り替える想定（`DEFAULT_FILE_STORAGE`を環境変数で切り替え）。DB側の`image_url`カラムはどちらの場合も保存先パスを保持するだけで、テーブル構造は変わらない。

## ポート定義（開発環境）

| サービス | ポート |
|---|---|
| フロントエンド（Vite） | 5173 |
| バックエンド（Django） | 8000 |
| MySQL（ローカル開発用、Docker想定） | 3307（ローカルに別のMySQLが3306で稼働している場合との競合回避のため、コンテナ内部は3306のままホスト側のみ3307にマッピング） |

## ランタイム

| 項目 | バージョン目安 |
|---|---|
| Node.js | 22 LTS |
| Python | 3.12 |
| Django | 5.x |
