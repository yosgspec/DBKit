#!/usr/bin/env python3
import argparse
import ast
import builtins
import glob
import os
import re
import sqlite3
import subprocess
import sys
import time
import importlib.util

# 遅延インポート用フラグとキャッシュ
duckdb = None
pyturso = None
libsql = None

def _macro_decorator(func):
    """CLI内部で管理されるマクロ識別用デコレータ"""
    func.is_macro = True
    return func


def is_exit_command(text):
    """入力されたテキストが終了コマンドや各種ショートハンドかどうかを判定する"""
    cleaned = text.strip().lower()
    exit_commands = {
        "exit", "quit", "q",          
        ".exit", ".quit", ".q", "\\q", 
        "exit;", "quit;", "q;"         
    }
    return cleaned in exit_commands


def get_connection(db_type, db_target, is_cloud=False, create_if_missing=False):
    """
    指定されたDBタイプとターゲットに応じてコネクションを確立する。
    is_cloud=True の場合は、明示的にクラウド接続へと昇格させる。
    create_if_missing=True の場合のみ、ターゲットが存在しないときに新規作成を試みる。
    """
    global duckdb, pyturso, libsql
    
    # 必要になるまでインポートを遅延（グローバル汚染の低減）
    if db_type == "duckdb" and duckdb is None:
        try: import duckdb
        except ImportError:
            print("Error: 'duckdb' is not installed. Run 'pip install duckdb'", file=sys.stderr)
            sys.exit(1)
            
    if db_type == "pyturso" and pyturso is None:
        try: import pyturso
        except ImportError:
            print("Error: 'pyturso' is not installed. Run 'pip install pyturso'", file=sys.stderr)
            sys.exit(1)
            
    if db_type == "libsql" and libsql is None:
        try: import libsql_experimental as libsql
        except ImportError:
            try: import libsql
            except ImportError:
                print("Error: 'libsql' client is not installed. Run 'pip install libsql-experimental'", file=sys.stderr)
                sys.exit(1)

    # 1. SQLite エリア
    if db_type == "sqlite":
        if is_cloud:
            print("Error: SQLite does not support native cloud deployment. Use 'libsql' or 'duckdb' for --cloud.", file=sys.stderr)
            sys.exit(1)
        if db_target != ":memory:":
            _, ext = os.path.splitext(db_target)
            if not ext:
                db_target = db_target + ".db"
        return sqlite3.connect(db_target), db_target

    # 2. DuckDB エリア
    elif db_type == "duckdb":
        if is_cloud:
            token = os.environ.get("MOTHERDUCK_TOKEN") or os.environ.get("DUCKDB_TOKEN", "")
            if not token:
                print("Error: --cloud requested, but MOTHERDUCK_TOKEN (or DUCKDB_TOKEN) environment variable is missing.", file=sys.stderr)
                sys.exit(1)
            
            raw_target = db_target[3:] if db_target.startswith("md:") else db_target
            
            if raw_target != "my_db" and create_if_missing:
                print(f"[Cloud Setup] Checking/Creating DuckDB database '{raw_target}' on MotherDuck...")
                try:
                    tmp_conn = duckdb.connect("md:my_db", config={"motherduck_token": token})
                    tmp_conn.execute(f"CREATE DATABASE IF NOT EXISTS {raw_target};")
                    tmp_conn.close()
                except Exception as e:
                    print(f"Warning: Failed to create database via SQL: {e}", file=sys.stderr)
            
            cloud_target = f"md:{raw_target}"
            return duckdb.connect(cloud_target, config={"motherduck_token": token}), f"Cloud DuckDB ({cloud_target})"
        else:
            if db_target == ":memory:":
                return duckdb.connect(), "Transient In-Memory DuckDB"
            else:
                _, ext = os.path.splitext(db_target)
                if not ext:
                    db_target = db_target + ".duckdb"
                return duckdb.connect(db_target), db_target

    # 3. pyTurso エリア
    elif db_type == "pyturso":
        token = os.environ.get("TURSO_API_TOKEN") or os.environ.get("TURSO_AUTH_TOKEN", "")
        if is_cloud and not token:
            print("Error: --cloud requested, but TURSO_API_TOKEN (or TURSO_AUTH_TOKEN) environment variable is missing.", file=sys.stderr)
            sys.exit(1)
            
        return pyturso.connect(db_target, auth_token=token), db_target

    # 4. libSQL (Turso) エリア
    elif db_type == "libsql":
        if is_cloud:
            master_token = os.environ.get("TURSO_API_TOKEN") or os.environ.get("TURSO_AUTH_TOKEN", "")
            if not master_token:
                print("Error: --cloud requested, but TURSO_API_TOKEN (or TURSO_AUTH_TOKEN) environment variable is missing.", file=sys.stderr)
                sys.exit(1)
            
            db_name = db_target
            if db_name.startswith("libsql://"):
                db_name = db_name.replace("libsql://", "").split(".")[0].split("-")[0]
            elif ".turso.io" in db_name:
                db_name = db_name.split(".")[0].split("-")[0]

            org_name = None
            import requests
            headers = {
                "Authorization": f"Bearer {master_token}",
                "Content-Type": "application/json"
            }
            
            # API通信には必ずタイムアウト(timeout=10)を設定してハングを防止
            try:
                org_res = requests.get("https://api.turso.tech/v1/organizations", headers=headers, timeout=10)
                if org_res.status_code == 200:
                    orgs = org_res.json()
                    if isinstance(orgs, list) and orgs:
                        org_name = orgs[0].get("slug") or orgs[0].get("name")
                    elif isinstance(orgs, dict):
                        org_name = orgs.get("slug") or orgs.get("name")
            except requests.RequestException as e:
                print(f"[Warning] Failed to fetch organization info: {e}", file=sys.stderr)

            if not org_name or org_name == "personal":
                try:
                    me_res = requests.get("https://api.turso.tech/v1/me", headers=headers, timeout=10)
                    if me_res.status_code == 200:
                        org_name = me_res.json().get("username")
                except requests.RequestException:
                    pass

            if create_if_missing:
                print(f"[Cloud Setup] Checking/Creating Turso database '{db_name}'...")
                cli_success = False
                
                if org_name:
                    try:
                        create_url = f"https://api.turso.tech/v1/organizations/{org_name}/databases"
                        req_body = {"name": db_name, "group": "default"}
                        res = requests.post(create_url, headers=headers, json=req_body, timeout=10)
                        if res.status_code in [200, 201]:
                            print(f" -> Database '{db_name}' created successfully via Turso API.")
                            cli_success = True
                        elif res.status_code == 409 or "already exists" in res.text:
                            cli_success = True
                    except requests.RequestException as e:
                        print(f"[Warning] API database creation failed: {e}", file=sys.stderr)

                # shell=True を排除し、リスト形式で安全に外部コマンドを実行
                if not cli_success:
                    try:
                        result = subprocess.run(
                            ["turso", "db", "create", db_name],
                            capture_output=True,
                            text=True,
                            env=os.environ,
                            check=False
                        )
                        if result.returncode == 0 or "already exists" in result.stderr or "already exists" in result.stdout:
                            cli_success = True
                    except FileNotFoundError:
                        print("[Warning] 'turso' CLI executable not found in PATH.", file=sys.stderr)
                    except Exception as e:
                        print(f"[Warning] CLI database creation failed: {e}", file=sys.stderr)
                
                print("[Cloud Setup] Ensuring Turso database routing synchronization (3s)...")
                time.sleep(3)
            
            db_auth_token = None
            
            if org_name:
                try:
                    token_url = f"https://api.turso.tech/v1/organizations/{org_name}/databases/{db_name}/auth/tokens"
                    token_res = requests.post(
                        token_url, 
                        headers=headers, 
                        json={"expiration": "1d", "authorization": "full"},
                        timeout=10
                    )
                    if token_res.status_code == 200:
                        jwt_data = token_res.json()
                        if "jwt" in jwt_data:
                            db_auth_token = jwt_data["jwt"]
                except requests.RequestException:
                    pass

            # shell=True の排除
            if not db_auth_token:
                try:
                    token_result = subprocess.run(
                        ["turso", "db", "tokens", "create", db_name],
                        capture_output=True,
                        text=True,
                        env=os.environ,
                        check=False
                    )
                    if token_result.returncode == 0 and token_result.stdout.strip():
                        raw_output = token_result.stdout.strip()
                        jwt_match = re.search(r'(eyJ[a-zA-Z0-9_\-]+\.[a-zA-Z0-9_\-]+\.[a-zA-Z0-9_\-]+)', raw_output)
                        if jwt_match:
                            db_auth_token = jwt_match.group(1)
                            # 機密であるJWTトークンをそのままログ出力せず、マスキングか一報のみにする（セキュリティ改善）
                            print("[Cloud Setup] Generated DB connection token successfully.")
                except Exception as e:
                    print(f"[Warning] Failed to generate token via CLI: {e}", file=sys.stderr)

            if not db_auth_token:
                print("Error: Failed to generate a valid DB connection token via API or CLI.", file=sys.stderr)
                print("Please run 'turso auth login' in your terminal or ensure your TURSO_API_TOKEN is valid.", file=sys.stderr)
                sys.exit(1)

            cloud_target = db_target
            if not cloud_target.startswith(("libsql://", "https://", "http://")):
                if "." not in cloud_target:
                    if org_name:
                        cloud_target = f"libsql://{cloud_target}-{org_name}.turso.io"
                    else:
                        try:
                            # shell=True の排除
                            whoami_res = subprocess.run(
                                ["turso", "auth", "whoami"],
                                capture_output=True,
                                text=True,
                                env=os.environ,
                                check=False
                            )
                            username = whoami_res.stdout.strip()
                            cloud_target = f"libsql://{cloud_target}-{username}.turso.io" if username else f"libsql://{cloud_target}.turso.io"
                        except Exception:
                            cloud_target = f"libsql://{cloud_target}.turso.io"
                else:
                    cloud_target = f"libsql://{cloud_target}"
                    
            print(f"[Cloud Connect] Target URL: {cloud_target}")
            return libsql.connect(database=cloud_target, auth_token=db_auth_token), cloud_target
        else:
            if db_target == ":memory:":
                return libsql.connect(":memory:"), "Transient In-Memory LibSQL"
            else:
                _, ext = os.path.splitext(db_target)
                if not ext:
                    db_target = db_target + ".db"
                return libsql.connect(db_target), db_target
    else:
        print(f"Error: Unsupported database type '{db_type}'", file=sys.stderr)
        sys.exit(1)


def load_module_with_macro(module_name, py_file):
    """組み込み空間に@macroを一時的に注入してファイルを安全にロードする"""
    has_macro_before = hasattr(builtins, "macro")
    old_macro = getattr(builtins, "macro", None)
    setattr(builtins, "macro", _macro_decorator)
    
    try:
        spec = importlib.util.spec_from_file_location(module_name, py_file)
        if spec is None or spec.loader is None:
            return None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        if has_macro_before:
            setattr(builtins, "macro", old_macro)
        else:
            delattr(builtins, "macro")


def find_and_eval_macro(conn, cursor, macro_name, args_str):
    """カレントディレクトリおよび全サブディレクトリから対象マクロ関数を探して実行する"""
    args = ()
    if args_str.strip():
        try:
            args = ast.literal_eval(f"({args_str},)")
            if len(args) == 1 and not args_str.strip().endswith(","):
                args = (args[0],)
        except Exception as e:
            print(f"Macro Args Error: Failed to parse ({args_str}): {e}", file=sys.stderr)
            return "NULL"

    py_files = glob.glob("**/*.py", recursive=True)
    this_script = os.path.basename(__file__)

    for py_file in py_files:
        normalized_path = py_file.replace("\\", "/")
        if any(part in normalized_path.split("/") for part in ["venv", ".venv", "__pycache__", ".git"]):
            continue

        if os.path.basename(py_file) == this_script:
            continue

        try:
            module_name = py_file.replace(os.sep, "_").rstrip(".py")
            module = load_module_with_macro(module_name, py_file)
            if module is None:
                continue

            macro_func = None
            for attr in dir(module):
                if attr.lower() == macro_name.lower():
                    func = getattr(module, attr)
                    if callable(func) and getattr(func, "is_macro", False):
                        macro_func = func
                        break

            if macro_func:
                result = macro_func(conn, cursor, *args)
                return str(result) if result is not None else "NULL"

        except Exception as e:
            # 裸の pass を避け、どのマクロファイルでエラーが出ているかの最低限のトレースを確保
            print(f"[Debug] Skipped macro evaluation file '{py_file}' due to error: {e}", file=sys.stderr)
            continue

    print(f"Macro Error: Function '{macro_name}' not found or not registered with @macro in any local Python files.", file=sys.stderr)
    return "NULL"


def preprocess_sql_macros(conn, cursor, sql_text):
    """SQL内のマクロ記法を検出し、Pythonマクロの結果にインライン置換する"""
    pattern = r"@(?:([a-zA-Z0-9_\-]+)__)?([a-zA-Z0-9_]+)\((.*?)\)"
    
    def replace_match(match):
        file_prefix = match.group(1)
        macro_name = match.group(2)
        args_str = match.group(3)

        if file_prefix:
            target_filename = f"{file_prefix.lower()}.py"
            py_files = glob.glob("**/*.py", recursive=True)
            
            for py_file in py_files:
                if os.path.basename(py_file).lower() == target_filename:
                    try:
                        module_name = py_file.replace(os.sep, "_").rstrip(".py")
                        module = load_module_with_macro(module_name, py_file)
                        if module is None:
                            continue
                        for attr in dir(module):
                            if attr.lower() == macro_name.lower():
                                func = getattr(module, attr)
                                if callable(func) and getattr(func, "is_macro", False):
                                    args = ()
                                    if args_str.strip():
                                        args = ast.literal_eval(f"({args_str},)")
                                        if len(args) == 1 and not args_str.strip().endswith(","):
                                            args = (args[0],)
                                    res = func(conn, cursor, *args)
                                    return str(res) if res is not None else "NULL"
                    except Exception as e:
                        print(f"Macro Error inside specific file '{py_file}': {e}", file=sys.stderr)
                        return "NULL"

        return find_and_eval_macro(conn, cursor, macro_name, args_str)

    return re.sub(pattern, replace_match, sql_text)


def execute_single_sql(cursor, conn, sql_text):
    """単一のSQL文を実行して結果を出力する"""
    sql_text = sql_text.strip()
    if not sql_text:
        return

    if "@" in sql_text:
        sql_text = preprocess_sql_macros(conn, cursor, sql_text)
        sql_text = sql_text.strip()
        if not sql_text or sql_text == "NULL;":
            return

    preview = " ".join(sql_text.splitlines())
    if len(preview) > 50:
        preview = preview[:47] + "..."
    print(f"Executing: {preview}")

    cursor.execute(sql_text)
    
    has_description = False
    headers = []
    if hasattr(cursor, "description") and cursor.description:
        try:
            headers = [desc[0] for desc in cursor.description if desc and desc[0] is not None]
            if headers and not (len(headers) == 1 and headers[0] in ["Success", "Count"]):
                has_description = True
        except Exception:
            has_description = False

    if has_description:
        print(" | ".join(headers))
        print("-" * (len(" | ".join(headers)) + 4))

        rows = cursor.fetchall()
        for row in rows:
            print(" | ".join(str(val) for val in row))
    else:
        if hasattr(conn, "commit"):
            try: conn.commit()
            except sqlite3.Error as e:
                print(f"[Warning] Autocommit failed: {e}", file=sys.stderr)

        try:
            res_fetch = cursor.fetchall()
            if res_fetch and len(res_fetch) == 1 and len(res_fetch[0]) == 1:
                val = res_fetch[0][0]
                if str(val).isdigit() and int(val) > 0:
                    print(f" -> Success. Rows affected: {val}")
                    return
        except Exception:
            pass

        rowcount = getattr(cursor, "rowcount", -1)
        if rowcount > 0:
            print(f" -> Success. Rows affected: {rowcount}")
        else:
            print(" -> Success.")


def execute_script_by_statement(conn, script_text, ignore_errors=False):
    """スクリプトをセミコロンで分割し1文ずつ実行する"""
    statements = script_text.split(";")
    cursor = conn.cursor()

    for stmt in statements:
        stmt = stmt.strip()
        if not stmt:
            continue

        try:
            execute_single_sql(cursor, conn, stmt)
        except Exception as e:
            print(f"Database Error: {e}", file=sys.stderr)
            if not ignore_errors:
                print("\n[Abort] Execution stopped due to error. Use '-i' to ignore errors.", file=sys.stderr)
                sys.exit(1)
            else:
                print(" -> [Ignored] Continuing next statement...\n")


def execute_repl_or_command(conn, sql_text):
    """REPLおよび-cコマンド用ハンドラ"""
    if not sql_text.strip():
        return True

    if is_exit_command(sql_text):
        print("Goodbye.")
        return False

    try:
        cursor = conn.cursor()
        execute_single_sql(cursor, conn, sql_text)
    except Exception as e:
        print(f"Database Error: {e}", file=sys.stderr)

    return True


def start_repl(conn, db_name, db_type):
    """REPL（対話モード）を起動する"""
    print(f"Connected to [{db_type.upper()}] database: {db_name}")
    print("Type SQL statements or '\\q' / 'q' to quit.\n")

    sql_buffer = []

    while True:
        try:
            prompt = f"{db_type}> " if not sql_buffer else "   ... > "
            line = input(prompt)

            if not line.strip() and not sql_buffer:
                continue

            if not sql_buffer and is_exit_command(line):
                print("Goodbye.")
                break

            sql_buffer.append(line)
            full_sql = " ".join(sql_buffer).strip()

            if (
                full_sql.endswith(";")
                or is_exit_command(full_sql)
                or not line.strip()
            ):
                running = execute_repl_or_command(conn, full_sql)
                if not running:
                    break
                sql_buffer = []

        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye.")
            break


def main():
    parser = argparse.ArgumentParser(
        description="Multi-Engine Modern Embedded DB CLI with Builtin Macro Injector"
    )
    parser.add_argument(
        "engine",
        choices=["sqlite", "duckdb", "pyturso", "libsql"],
        help="Database engine type",
    )
    parser.add_argument(
        "database",
        nargs="?",
        default=":memory:",
        help="Path, URL, or identifier to database. Defaults to ':memory:' for transient local DB.",
    )
    parser.add_argument(
        "script_or_command",
        nargs="?",
        default=None,
        help="Optional SQL file path OR direct SQL command string",
    )
    
    parser.add_argument("-c", "--command", help="SQL command string to execute", type=str)
    parser.add_argument("-f", "--file", help="Path to a file containing SQL script", type=str)
    parser.add_argument(
        "-i", "--ignore-errors",
        action="store_true",
        help="Ignore SQL errors and continue executing the script",
    )
    parser.add_argument(
        "--cloud",
        action="store_true",
        help="Enable cloud mode (MotherDuck for duckdb / Turso for libsql)",
    )
    parser.add_argument(
        "--create",
        action="store_true",
        help="Create the database on the cloud if it does not exist (requires --cloud)",
    )

    args = parser.parse_args()

    # --create フラグが --cloud なしで指定された場合の明示的なバリデーションの追加
    if args.create and not args.cloud:
        print("Error: The --create option requires --cloud mode to be active.", file=sys.stderr)
        sys.exit(1)

    if args.database != ":memory:" and not args.cloud:
        if args.database.endswith(".sql") or os.path.exists(args.database):
            if args.script_or_command is None:
                args.script_or_command = args.database
                args.database = ":memory:"

    target_file = args.file
    target_command = args.command

    if args.script_or_command:
        if args.script_or_command != ":memory:" and os.path.exists(args.script_or_command):
            target_file = args.script_or_command
        else:
            target_command = args.script_or_command

    if target_file and not os.path.exists(target_file):
        print(f"Error: SQL file not found: {target_file}", file=sys.stderr)
        sys.exit(1)

    if args.cloud and args.database == ":memory:":
        print("Error: --cloud mode requires a valid remote database identifier/name, not ':memory:'.", file=sys.stderr)
        sys.exit(1)

    conn, resolved_name = get_connection(
        args.engine, 
        args.database, 
        is_cloud=args.cloud, 
        create_if_missing=args.create
    )

    try:
        if target_file:
            with open(target_file, "r", encoding="utf-8") as f:
                execute_script_by_statement(conn, f.read(), ignore_errors=args.ignore_errors)
        elif target_command:
            execute_script_by_statement(conn, target_command, ignore_errors=args.ignore_errors)
        elif not sys.stdin.isatty():
            execute_script_by_statement(conn, sys.stdin.read(), ignore_errors=args.ignore_errors)
        else:
            start_repl(conn, resolved_name, args.engine)
    finally:
        conn.close()


if __name__ == "__main__":
    main()