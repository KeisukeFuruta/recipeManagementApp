# ER図（v1）

[要件定義](requirements.md)を元にしたデータ構造。質問形式で以下の方針を決定した上で設計している。

## 設計方針

- マルチユーザー対応は対象外のため `users` テーブルは持たない（将来拡張時に追加）
- 材料・分量は `ingredients` テーブルに正規化（レシピ:材料 = 1:多）
  - 分量は「少々」「適量」等の曖昧な表現があるため、数値+単位に分けず自由記述の1カラムとする
- 作り方手順は正規化せず、`recipes.steps` に改行区切りのプレーンテキストで保存
- カテゴリは `categories` マスタテーブルで管理（レシピ:カテゴリ = 多:1）
- お気に入りは `recipes.is_favorite` の真偽値フラグのみで管理（お気に入りに追加した日時は保持しない）
- お気に入り一覧の並べ替えは「レシピ登録日順」「タイトル（あいうえお順）」の2軸を想定し、そのために追加のカラムは不要（`created_at` / `title` で足りる）
- レシピ削除は物理削除（画像はS3側も合わせて削除する想定）

## ER図

```mermaid
erDiagram
    categories ||--o{ recipes : "分類する"
    recipes ||--o{ ingredients : "含む"

    categories {
        int id PK
        varchar name
    }

    recipes {
        int id PK
        varchar title
        text description
        text steps
        int cooking_time
        int servings
        int category_id FK
        boolean is_favorite
        varchar image_url
        varchar origin_type
        varchar source_url
        datetime created_at
        datetime updated_at
    }

    ingredients {
        int id PK
        int recipe_id FK
        varchar name
        varchar quantity
        int sort_order
    }
```

## テーブル定義

### categories

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| id | int | PK, AUTO_INCREMENT | |
| name | varchar(50) | NOT NULL, UNIQUE | カテゴリ名 |

#### 初期データ（Seed）

マイグレーションのdata migrationで以下5件を投入する。v1では画面上の追加・編集UIは設けず、[API設計](api-design.md)経由のCRUD APIまたはDjango管理画面から管理する想定（v2でユーザーが自由に追加できるUIを検討）。

| id | name |
|---|---|
| 1 | 和食 |
| 2 | 洋食 |
| 3 | 中華 |
| 4 | 麺類 |
| 5 | デザート |

### recipes

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| id | int | PK, AUTO_INCREMENT | |
| title | varchar(255) | NOT NULL | レシピタイトル |
| description | text | NULL可 | 説明文 |
| steps | text | NULL可 | 作り方手順（改行区切りのプレーンテキスト）。URL保存レシピでは空欄可 |
| cooking_time | int | NULL可 | 調理時間（分） |
| servings | int | NULL可 | 人数分 |
| category_id | int | FK → categories.id, NOT NULL | 1レシピにつき1カテゴリ |
| is_favorite | boolean | NOT NULL, DEFAULT false | お気に入りON/OFF |
| image_url | varchar(255) | NULL可 | S3上の画像パス（1レシピ1枚まで） |
| origin_type | varchar(10) | NOT NULL, DEFAULT 'own' | 由来フラグ（'own'=自作 / 'url'=URL保存） |
| source_url | varchar(2048) | NULL可 | 参照元URL（origin_type='url' の場合に使用） |
| created_at | datetime | NOT NULL | 登録日時（登録日順ソートに使用） |
| updated_at | datetime | NOT NULL | 更新日時 |

### ingredients

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| id | int | PK, AUTO_INCREMENT | |
| recipe_id | int | FK → recipes.id, NOT NULL | |
| name | varchar(100) | NOT NULL | 材料名 |
| quantity | varchar(50) | NULL可 | 分量（自由記述。例: "1個" "大さじ1" "少々"）。URL保存レシピでは空欄可 |
| sort_order | int | NOT NULL, DEFAULT 0 | 材料の表示順 |

## 未確定・今後の検討事項

- フロントエンドのダミーデータ・プレースホルダー配色（`categoryTheme.js`等）は「和食・洋食・中華・デザート」の4件のままなので、`麺類`追加に合わせて更新が必要（バックエンド接続時に対応）
- `origin_type` を文字列カラムではなくDjango側でChoicesとして持つか（実装時に決定）
- v2でレシピ一覧の手動並び替え（ドラッグ＆ドロップ）を実装する場合、`recipes`に表示順を保持する`sort_order`相当のカラムが追加で必要になる（[要件定義](requirements.md)の「含めないもの」参照）
