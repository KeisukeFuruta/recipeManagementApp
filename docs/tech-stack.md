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
| 画像アップロード連携 | django-storages + boto3（`USE_S3=True`でS3保存に切り替え可能。v1では未使用、下記参照） |

## データベース・ストレージ

| 項目 | 技術 |
|---|---|
| DB | MySQL（v1のAWS構成ではEC2内のDockerコンテナで運用。詳細は[AWSインフラ構成](aws-infra-design.md)参照） |
| 画像保存 | EC2ローカルディスク（`FileSystemStorage`のまま本番運用。詳細は[AWSインフラ構成](aws-infra-design.md)参照） |

- ローカル開発・v1の本番環境ともにDjango標準の`FileSystemStorage`で`media/`フォルダに保存する。`django-storages`＋S3への切り替えは`USE_S3`環境変数で対応できるように実装済みだが、v1では無料枠を優先しRDS・S3は使わない方針とした（経緯は[AWSインフラ構成](aws-infra-design.md)参照）。DB側の`image_url`カラムはどちらの場合も保存先パスを保持するだけで、テーブル構造は変わらない。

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
