def private_func():
    return "これは隠し関数"

@macro
def pricing(conn, cursor, base_id):
    cursor.execute("UPDATE products SET price = price + 100 WHERE id = ?;", (base_id,))
    conn.commit()
    return "100"