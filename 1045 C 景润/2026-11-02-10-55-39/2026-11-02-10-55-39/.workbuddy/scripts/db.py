# -*- coding: utf-8 -*-
"""
千方百剂器械管理系统 SQL Server 查询工具（可复用模块）
用法:
    import db
    rows = db.query("SELECT TOP 10 * FROM ptype")
    df   = db.query_df("SELECT * FROM SaleBill WHERE ...)   # 需要 pandas
"""
import pyodbc

CONN_STR = ("Driver={SQL Server Native Client 10.0};"
            "Server=127.0.0.1,55180;"
            "Database=JRZL;"
            "UID=sa;PWD=123;")

def _get_conn():
    return pyodbc.connect(CONN_STR, timeout=15)

def query(sql, params=None):
    """执行查询，返回 list of pyodbc.Row（可按列名取值 row.列名）"""
    with _get_conn() as conn:
        cur = conn.cursor()
        cur.execute(sql, params or [])
        return cur.fetchall()

def query_df(sql, params=None):
    """执行查询，返回 pandas.DataFrame"""
    import pandas as pd
    with _get_conn() as conn:
        return pd.read_sql(sql, conn, params=params or [])

def execute(sql, params=None):
    """执行写操作（INSERT/UPDATE/DELETE），返回受影响行数"""
    with _get_conn() as conn:
        cur = conn.cursor()
        cur.execute(sql, params or [])
        conn.commit()
        return cur.rowcount

def tables(like=""):
    """列出表名，支持模糊匹配"""
    sql = "SELECT s.name + '.' + t.name FROM sys.tables t JOIN sys.schemas s ON t.schema_id=s.schema_id"
    if like:
        sql += " WHERE t.name LIKE ?"
    sql += " ORDER BY s.name, t.name"
    return [r[0] for r in query(sql, ['%' + like + '%'] if like else None)]

def columns(table):
    """查看某张表的列结构"""
    rows = query("SELECT c.name, t.name AS type, c.max_length, c.is_nullable "
                 "FROM sys.columns c JOIN sys.types t ON c.user_type_id=t.user_type_id "
                 "WHERE c.object_id=OBJECT_ID(?) ORDER BY c.column_id", [table])
    return [(r.name, r.type, r.max_length, r.is_nullable) for r in rows]

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    cur = query("SELECT @@VERSION")[0][0]
    print("已连接:", cur.split("\n")[0])
    print("数据库:", "JRZL（景润智疗·千方百剂）")
