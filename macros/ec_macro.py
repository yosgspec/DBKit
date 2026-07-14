import sys

# 本プロジェクト専用の @macro デコレータが builtins に注入されていない場合のフォールバック
if not hasattr(sys.modules['builtins'], 'macro'):
    def macro(func):
        func.is_macro = True
        return func
    sys.modules['builtins'].macro = macro

@macro
def APPLY_DISCOUNT(conn, cursor):
    """
    プレミアム会員に対して20%の割引を適用するCASE文を生成するマクロ
    """
    return "CASE u.premium_member WHEN 1 THEN CAST(p.price * 0.8 AS INTEGER) ELSE p.price END"

@macro
def TAX_CHART(conn, cursor):
    """
    各商品に対する税率と税区分をマッピングしたインラインテーブルを生成するマクロ。
    UNION ALL を用いることで、SQLite/libSQL/DuckDB のすべてで列名と型を完全保証します。
    """
    data = [
        (101, 0.10, "'標準税率'"),
        (102, 0.10, "'標準税率'"),
        (103, 0.08, "'軽減税率'")
    ]
    
    # 各エンジンが解釈可能な静的SELECTクエリの結合体をビルド
    selects = [
        f"SELECT {pid} AS product_id, {rate} AS tax_rate, {ttype} AS tax_type" if i == 0
        else f"SELECT {pid}, {rate}, {ttype}"
        for i, (pid, rate, ttype) in enumerate(data)
    ]
    
    return " (" + " UNION ALL ".join(selects) + ") "