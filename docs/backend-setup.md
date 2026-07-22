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
      - "3306:3306"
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
```

`mysqlclient`はビルドにMySQLのクライアントライブラリを要求する（Macは`brew install mysql-client`が必要な場合がある）。インストールで詰まる場合はピュアPython実装の`PyMySQL`への切り替えを検討する。

### 3. 環境変数（.env）

`backend/.env.example`（git管理し、実際の値は各自`.env`にコピーして設定する）:

```
SECRET_KEY=changeme
DEBUG=True

DB_NAME=recipe_app
DB_USER=recipe_app
DB_PASSWORD=recipe_app
DB_HOST=127.0.0.1
DB_PORT=3306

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

## 未確定・今後の検討事項

- `mysqlclient`のインストールで環境依存の問題が出た場合の`PyMySQL`への切り替え判断は実装時に決定
- 本番（AWS RDS）向けの環境変数値・シークレット管理方法（AWS Secrets Manager等）は、[要件定義](requirements.md)の方針通り「AWS構成は意図的に最後に着手する」ため、AWS接続フェーズで別途検討する
