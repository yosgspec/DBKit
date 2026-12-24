# Project Handover: DBKit Samples

## プロジェクト概要
Python を使用して、SQLite およびその派生・進化形データベース、ならびに分析用データベースの挙動を比較・検証するためのサンプルプロジェクトです。

## 技術的スタックと背景（重要）
本プロジェクトでは、以下のデータベースを明確に区別して実装しています。

1. **SQLite (Original)**:
	- **実装**: C言語によるオリジナルの SQLite。
	- **サンプル**: `sqliteSample.py` (`sqlite3` 標準ライブラリ使用)。
2. **libSQL (Fork)**:
	- **実装**: SQLite のオープンソース・フォーク。
	- **サンプル**: 
		- `libsqlLocalSample.py` (ローカルファイル接続)
		- `libsqlCloudSample.py` (リモート/クラウド接続)
3. **Turso Database (Rust Re-implementation)**:
	- **実装**: Rust で再実装された `sqld` (Hrana プロトコル) を核とするデータベース。
	- **サンプル**: 
		- `tursoLocalSample.py` (ローカル `sqld` インスタンス接続)
		- `tursoCloudSample.py` (Turso クラウド接続)
4. **DuckDB**:
	- **実装**: 分析クエリに特化したインプロセス OLAP データベース。
	- **サンプル**: `duckdbSample.py`。
5. **MotherDuck**:
	- **実装**: DuckDB のクラウドプラットフォーム。
	- **サンプル**: `motherduckSample.py`。

## 現在のファイル構成
- `main.py`: 統合エントリポイント（メニュー形式で各サンプルを実行可能）。
- `sqliteSample.py`: 本家 SQLite サンプル。
- `libsqlLocalSample.py`: libSQL (Fork) ローカルサンプル。
- `libsqlCloudSample.py`: libSQL (Fork) クラウドサンプル。
- `tursoLocalSample.py`: Turso (Rust実装) ローカルサンプル。
- `tursoCloudSample.py`: Turso (Rust実装) クラウドサンプル。
- `duckdbSample.py`: DuckDB サンプル（SQL内のクォート問題を修正済み）。
- `motherduckSample.py`: MotherDuck サンプル。
- `pyproject.toml`: 依存関係管理 (`duckdb`, `libsql`)。
- `README.md`: ユーザー向けセットアップガイド。
- `HANDOVER.md`: 本ドキュメント（AI/開発者用引き継ぎ資料）。

## コーディング規則
以下の規則がすべてのコードに適用されています。
- **インデント**: タブ。
- **命名規則**: キャメルケース (`runSqliteSample` 等)。
- **文字列**: ダブルクォート (`"`) に統一（SQL構文内のリテラルを除く）。
- **不等号**: `<` を優先して使用。
- **最終行**: 必ず改行を挿入。

## 現在の状態
- 全サンプルの基本実装が完了。
- DuckDB の SQL 文におけるダブルクォート解釈問題を修正済み（リテラルにはシングルクォートを使用）。
- Turso 0.6.0 で導入された「名前付きパラメータ」によるバインドを `tursoSample.py` および `libsqlSample.py` に反映済み。
- `.venv` による仮想環境での動作を確認済み。
