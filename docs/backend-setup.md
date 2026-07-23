# バックエンド環境構築手順（v1）

[技術スタック](tech-stack.md)・[API設計](api-design.md)を元にしたバックエンド（Django）のローカル開発環境構築手順。質問形式で以下の方針を決定した上で作成している。

## 設計方針

- Pythonの仮想環境・パッケージ管理は`venv` + `pip` + `requirements.txt`（標準ライブラリのみでシンプルに構成）
- ローカル開発用MySQLは`docker-compose`で起動する（[技術スタック](tech-stack.md)に記載の方針通り）
- 環境変数は`django-environ` + `.env`ファイルで管理する（DB接続情報・S3切り替えフラグ等）
- Djangoアプリ構成は単一アプリ（`recipes`）に`Recipe`・`Category`・`Ingredient`の全モデルをまとめる（[ER図](er-diagram.md)の3テーブルが相互に密接に関連しており、分割するメリットが薄いため）
- プロジェクト名は`config`とする（Djangoでよく使われる慣例。設定ファイル置き場であることを示す名前で、アプリ名の`recipes`と混同しない）

## ディレクトリ構成

```
recipeManagementApp/
├── frontend/          （既存）
├── backend/
│   ├── manage.py
│   ├── config/         # プロジェクト設定（settings.py, urls.py等）
│   ├── recipes/        # 唯一のアプリ（Recipe/Category/Ingredientモデル、APIビュー）
│   ├── requirements.txt
│   ├── .env             # 各自のローカル環境変数（gitignore対象）
│   ├── .env.example     # .envのひな形（値はダミー、git管理する）
│   └── docker-compose.yml  # ローカルMySQL用
└── docs/
```

## 前提

| 項目 | バージョン |
|---|---|
| Python | 3.12（[技術スタック](tech-stack.md)参照） |
| Docker / Docker Compose | ローカルMySQL起動用 |

## 手順

### 1. MySQLの起動（Docker）

`backend/docker-compose.yml`:

```yaml
services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_DATABASE: recipe_app
      MYSQL_USER: recipe_app
      MYSQL_PASSWORD: recipe_app
      MYSQL_ROOT_PASSWORD: root
    ports:
      - "3307:3306"
    volumes:
      - mysql_data:/var/lib/mysql

volumes:
  mysql_data:
```

```bash
cd backend
docker compose up -d
```

### 2. Python仮想環境・パッケージインストール

```bash
cd backend
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

`requirements.txt`（主要パッケージ。バージョンは実装時にpip installした結果を固定する）:

```
Django>=5.0,<6.0
djangorestframework
django-environ
django-cors-headers
django-storages
boto3
mysqlclient
Pillow
```

`mysqlclient`はビルドにMySQLのクライアントライブラリを要求する。Macでは以下が必要（実際に発生したエラーを踏まえた手順）:

```bash
brew install mysql-client pkg-config
export PKG_CONFIG_PATH="/opt/homebrew/opt/mysql-client/lib/pkgconfig"
pip install mysqlclient
```

`Pillow`は`ImageField`（画像アップロード用モデルフィールド）を使うために必須。

### 3. 環境変数（.env）

`backend/.env.example`（git管理し、実際の値は各自`.env`にコピーして設定する）:

```
SECRET_KEY=changeme
DEBUG=True

DB_NAME=recipe_app
DB_USER=recipe_app
DB_PASSWORD=recipe_app
DB_HOST=127.0.0.1
DB_PORT=3307

# true: S3(django-storages)を使用 / false: ローカルmedia/フォルダ(FileSystemStorage)を使用
USE_S3=False
AWS_STORAGE_BUCKET_NAME=
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_S3_REGION_NAME=
```

[技術スタック](tech-stack.md)に記載の通り、`USE_S3`フラグで`DEFAULT_FILE_STORAGE`をローカル（`media/`フォルダ）とS3で切り替える。AWS接続前のローカル開発では`USE_S3=False`のまま進める。

### 4. マイグレーション・カテゴリ初期データ投入

```bash
python manage.py migrate
python manage.py loaddata categories_seed  # 和食・洋食・中華・麺類・デザートの5件（ER図参照）
```

### 5. 開発サーバー起動

```bash
python manage.py runserver 0.0.0.0:8000
```

`http://localhost:8000/api/` でAPIが起動する（ポートは[技術スタック](tech-stack.md)参照）。

### 6. フロントエンドとのCORS設定

フロントエンド（`http://localhost:5173`）からのAPI呼び出しを許可するため、`settings.py`で以下を設定する。

```python
INSTALLED_APPS += ["corsheaders"]
MIDDLEWARE.insert(0, "corsheaders.middleware.CorsMiddleware")

CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
]
```

### 7. テストの実行

```bash
cd backend
source venv/bin/activate
python manage.py test recipes
```

Djangoのテストランナーはテスト用に`test_recipe_app`という別DBを作成する。`docker-compose.yml`のMySQLコンテナはデフォルトで`MYSQL_DATABASE`（`recipe_app`）にしか権限を付与しないため、初回のみ以下でテストDBに対する権限を付与する必要がある（コンテナを作り直した場合も再実行が必要）。

```bash
docker exec <mysqlコンテナ名> mysql -uroot -proot -e \
  "GRANT ALL PRIVILEGES ON \`test_recipe_app\`.* TO 'recipe_app'@'%'; FLUSH PRIVILEGES;"
```

## 未確定・今後の検討事項

- 本番（AWS RDS）向けの環境変数値・シークレット管理方法（AWS Secrets Manager等）は、[要件定義](requirements.md)の方針通り「AWS構成は意図的に最後に着手する」ため、AWS接続フェーズで別途検討する

## 実装時の変更点（v1実装時に確定した内容）

- `mysqlclient`のビルドには`brew install mysql-client pkg-config`＋`PKG_CONFIG_PATH`設定が必要だった（上記手順に反映済み）。`PyMySQL`への切り替えは不要だった
- ローカルに別のMySQL（Homebrew等）が既に3306番ポートで稼働している場合に備え、Docker側のホストポートは3307にマッピングしている（コンテナ内部は3306のまま）。[技術スタック](tech-stack.md)参照
- `ImageField`使用のため`Pillow`を追加（上記`requirements.txt`に反映済み）
- カテゴリのseedデータはdata migrationではなく`recipes/fixtures/categories_seed.json`のfixtureとして実装し、`loaddata`で投入する方式にした
- 404エラーのレスポンスをAPI設計書の例（`{"detail": "見つかりませんでした。"}`）に合わせるため、DRFのデフォルト例外ハンドラを`recipes/exceptions.py`でラップしている
- テストコードは`recipes/tests/`配下に`test_models.py`（モデルの制約・挙動）・`test_serializers.py`（バリデーション・作成更新ロジック）・`test_views.py`（APIエンドポイントのHTTP結合テスト）の3ファイルに分割した。実コードの構成（`models.py`/`serializers.py`/`views.py`）にそのまま対応させている
- Djangoのテスト実行にはMySQLテスト用DBへの追加権限付与が必要だった（上記「7. テストの実行」参照）
