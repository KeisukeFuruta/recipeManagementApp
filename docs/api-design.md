# API設計（v1）

[要件定義](requirements.md)・[ER図](er-diagram.md)・[画面遷移図](screen-transition.md)を元にしたAPI設計。質問形式で以下の方針を決定した上で設計している。

## 設計方針

- ベースURLは `/api/` のみ（バージョン番号は付けない。個人用途でクライアントは自分のみのため、必要になった時点でv2切り替え等を検討）
- 認証なし（要件定義通り。ログイン機能は対象外。AWSデプロイ後も無認証のまま運用する）
- お気に入りのON/OFF切り替えは専用エンドポイントを設けず、レシピ更新API（PATCH）の部分更新で対応する
- 画像アップロードはレシピ作成・更新APIに含める（multipart/form-data）。画像専用のアップロードエンドポイントは作らない
- レシピ一覧の検索・カテゴリ絞り込み・お気に入り絞り込み・並べ替えはすべてクエリパラメータで表現する
- ページネーションはページ番号方式、1ページ20件
- バリデーションエラーのレスポンスはDjango REST Frameworkの標準形式（フィールド名をキーにしたエラー配列）をそのまま使う
- カテゴリ削除時、使用中（紐づくレシピが1件でも存在する）の場合は削除を拒否する（400エラー）

## 共通仕様

### リクエスト

| 項目 | 内容 |
|---|---|
| Content-Type | 一覧・詳細取得は不要。作成・更新は `multipart/form-data`（画像ファイルを含むため） |
| 文字コード | UTF-8 |

`ingredients`（材料）はネストした配列のため、multipart送信時はJSON文字列にエンコードした1つのフィールドとして送信する（例: `ingredients` フィールドの値が `[{"name":"玉ねぎ","quantity":"1個"}, ...]` という文字列）。

### ページネーション（レシピ一覧のみ）

DRFの`PageNumberPagination`標準形式、`page_size=20`。

```json
{
  "count": 42,
  "next": "http://localhost:8000/api/recipes/?page=2",
  "previous": null,
  "results": [ /* レシピオブジェクトの配列 */ ]
}
```

### エラーレスポンス

| ケース | ステータス | レスポンス例 |
|---|---|---|
| バリデーションエラー | 400 | `{"title": ["この項目は必須です。"], "source_url": ["この項目は必須です。"]}` |
| 使用中カテゴリの削除 | 400 | `{"detail": "このカテゴリを使用しているレシピが存在するため削除できません。"}` |
| 存在しないID | 404 | `{"detail": "見つかりませんでした。"}` |

### ステータスコード一覧

| コード | 用途 |
|---|---|
| 200 OK | 取得・更新成功 |
| 201 Created | 作成成功 |
| 204 No Content | 削除成功 |
| 400 Bad Request | バリデーションエラー・カテゴリ削除拒否 |
| 404 Not Found | 対象データが存在しない |

## エンドポイント一覧

| メソッド | パス | 内容 |
|---|---|---|
| GET | `/api/recipes/` | レシピ一覧（検索・絞り込み・並べ替え・ページネーション） |
| POST | `/api/recipes/` | レシピ作成 |
| GET | `/api/recipes/{id}/` | レシピ詳細 |
| PUT | `/api/recipes/{id}/` | レシピ更新（全項目） |
| PATCH | `/api/recipes/{id}/` | レシピ部分更新（お気に入りON/OFF切り替えもこちら） |
| DELETE | `/api/recipes/{id}/` | レシピ削除 |
| GET | `/api/categories/` | カテゴリ一覧 |
| POST | `/api/categories/` | カテゴリ作成 |
| GET | `/api/categories/{id}/` | カテゴリ詳細 |
| PUT | `/api/categories/{id}/` | カテゴリ更新 |
| PATCH | `/api/categories/{id}/` | カテゴリ部分更新 |
| DELETE | `/api/categories/{id}/` | カテゴリ削除（使用中の場合は400） |

## レシピAPI

### GET /api/recipes/

クエリパラメータ:

| パラメータ | 例 | 内容 |
|---|---|---|
| `search` | `?search=カレー` | タイトルの部分一致検索 |
| `category` | `?category=1` | カテゴリID（`categories.id`）での絞り込み |
| `favorite` | `?favorite=true` | `true`のときお気に入り（`is_favorite=true`）のみ返す |
| `ordering` | `?ordering=-created_at` | `created_at`（登録日昇順）/ `-created_at`（登録日降順・デフォルト）/ `title`（タイトル昇順） |
| `page` | `?page=2` | ページ番号 |

複数パラメータは組み合わせ可能（例: `?favorite=true&category=1&ordering=title`）。

レスポンス（`results`の1件分。ページネーション込みの全体形式は「共通仕様」参照）:

```json
{
  "id": 1,
  "title": "肉じゃが",
  "description": "定番の家庭料理です。",
  "steps": "1. じゃがいもと人参を乱切りにする\n2. 玉ねぎを串切りにする",
  "cooking_time": 40,
  "servings": 2,
  "category": { "id": 1, "name": "和食" },
  "is_favorite": true,
  "image_url": "https://xxxx.s3.amazonaws.com/recipes/1.jpg",
  "origin_type": "own",
  "source_url": "",
  "created_at": "2026-07-01T10:00:00Z",
  "updated_at": "2026-07-01T10:00:00Z",
  "ingredients": [
    { "name": "じゃがいも", "quantity": "3個", "sort_order": 0 },
    { "name": "人参", "quantity": "1本", "sort_order": 1 }
  ]
}
```

一覧レスポンスの`ingredients`は画面上不要（一覧カードには表示しないため）だが、実装をシンプルにするため詳細と同じシリアライザを流用してよい（パフォーマンス上の問題が出た場合にv2で一覧専用の軽量シリアライザを検討）。

### POST /api/recipes/ ・ PUT/PATCH /api/recipes/{id}/

`multipart/form-data`で送信。

| フィールド | 必須 | 内容 |
|---|---|---|
| `title` | ○（常に必須） | タイトル |
| `category_id` | ○（常に必須） | カテゴリID |
| `origin_type` | ○（常に必須） | `own`（自作） / `url`（URL保存） |
| `source_url` | `origin_type=url`のときのみ必須 | 参照元URL |
| `description` | 任意 | 説明 |
| `cooking_time` | 任意 | 調理時間（分） |
| `servings` | 任意 | 人数分 |
| `image` | 任意 | 画像ファイル（未送信時は既存画像を維持。v1では画像の明示的な削除機能はなし） |
| `ingredients` | 任意 | `[{"name":"...","quantity":"..."}]`形式のJSON文字列。自作・URL保存どちらも任意（ワイヤーフレームの入力必須マークは`title`・`category`・`source_url`のみのため） |
| `steps` | 任意 | 改行区切りの作り方（自作・URL保存どちらも任意） |

お気に入りのON/OFF切り替えは、上記のPATCHで`is_favorite`のみを送信する:

```
PATCH /api/recipes/1/
Content-Type: multipart/form-data

is_favorite=false
```

### DELETE /api/recipes/{id}/

204 No Contentを返す。画像もS3から合わせて削除する（[ER図](er-diagram.md)の設計方針の通り、物理削除）。

## カテゴリAPI

### GET /api/categories/

ページネーションなし、全件配列で返す（[要件定義](requirements.md)通り個人用途でカテゴリ数は少数のため）。

```json
[
  { "id": 1, "name": "和食" },
  { "id": 2, "name": "洋食" },
  { "id": 3, "name": "中華" },
  { "id": 4, "name": "麺類" },
  { "id": 5, "name": "デザート" }
]
```

### POST /api/categories/ ・ PUT/PATCH /api/categories/{id}/

| フィールド | 必須 | 内容 |
|---|---|---|
| `name` | ○ | カテゴリ名（重複不可。`categories.name`のUNIQUE制約により重複時は400） |

### DELETE /api/categories/{id}/

対象カテゴリを使用しているレシピ（`recipes.category_id`が一致するレコード）が1件でも存在する場合は400を返し、削除を拒否する。存在しない場合のみ204で削除。

## 未確定・今後の検討事項

- v1では画像の「削除して未設定に戻す」操作は未サポート（ワイヤーフレームにも該当UIがないため）。必要になればv2でPATCHに`image_clear`のようなフラグを追加する形で対応
- カテゴリ管理用の画面（一覧・追加・編集UI）は[画面遷移図](screen-transition.md)に含まれていない。v1はDjango管理画面またはAPIを直接叩く運用とし、専用画面が必要になればv2で検討
- `ordering`に指定できる値（`created_at` / `-created_at` / `title`）はDRFの`OrderingFilter`実装時に`ordering_fields`として明示的に許可リスト化する
