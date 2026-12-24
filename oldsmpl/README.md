# DBKit Samples

Python を使用して、主要なモダンデータベース（SQLite, DuckDB, Turso, MotherDuck）を操作するための統合サンプルプロジェクトです。

## プロジェクト構成

- `main.py`: すべてのサンプルを統合管理するメインエントリポイント。
- `sqliteSample.py`: 標準ライブラリを使用した SQLite の基本操作。
- `duckdbSample.py`: DuckDB による高速分析と Python オブジェクトへのクエリ。
- `tursoSample.py`: libSQL を使用した Turso（エッジデータベース）の操作。
- `motherduckSample.py`: DuckDB のクラウド版である MotherDuck への接続。
- `pyproject.toml`: プロジェクト設定と依存関係の定義。

## セットアップ手順

Python がインストールされている環境で、以下の手順で仮想環境の構築とライブラリのインストールを行ってください。

```powershell
# 仮想環境の作成
python -m venv .venv

# 仮想環境の有効化 (Windows)
.venv\Scripts\Activate.ps1

# 依存ライブラリのインストール (pyproject.toml を使用)
pip install .
```

## サンプルの実行方法

`main.py` を実行すると、対話型メニューまたはコマンドライン引数で各データベースのサンプルを動かせます。

### 対話型メニューでの実行
```powershell
python main.py
```

### 引数による直接実行
```powershell
# 1: SQLite, 2: DuckDB, 3: Turso, 4: MotherDuck, 5: 全ローカルサンプルの一括実行
python main.py 1
```

## 各データベースの接続設定

- **Turso**: リモート接続を行う場合は、環境変数 `TURSO_DATABASE_URL` と `TURSO_AUTH_TOKEN` を設定してください。未設定の場合は `local.db` を使用します。
- **MotherDuck**: 環境変数 `MOTHERDUCK_TOKEN` を設定することでクラウドに接続されます。

## コーディング規則

本プロジェクトのコードは以下の規則を遵守して作成されています。

1. **タブインデント** を使用。
2. 識別子（変数名・関数名）には **キャメルケース** を使用。
3. 文字列リテラルは **ダブルクォート (`"`)** に統一。
4. 不等号条件には極力 **`<`** を優先。
5. ファイルの最終行には必ず改行を挿入。
