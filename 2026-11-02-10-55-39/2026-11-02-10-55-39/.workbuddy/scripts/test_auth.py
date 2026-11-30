# -*- coding: utf-8 -*-
"""隔离测试：sa 密码问题 or 数据库问题；并测试 Windows 身份验证"""
import pyodbc, sys
sys.stdout.reconfigure(encoding='utf-8')

tests = [
    ("sa + master(密码123)", "Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=master;UID=sa;PWD=123;"),
    ("Windows身份验证 + master", "Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=master;Trusted_Connection=yes;"),
    ("sa + 空密码", "Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=master;UID=sa;PWD=;"),
]
for name, cs in tests:
    try:
        conn = pyodbc.connect(cs, timeout=15)
        cur = conn.cursor()
        cur.execute("SELECT @@VERSION")
        ver = cur.fetchone()[0].split("\n")[0]
        cur.execute("SELECT name FROM sys.databases ORDER BY database_id")
        dbs = [r[0] for r in cur.fetchall()]
        print("OK [%s]" % name)
        print("  版本:", ver)
        print("  所有数据库:", ", ".join(dbs))
        conn.close()
    except Exception as e:
        print("FAIL [%s] -> %s" % (name, str(e)[:250]))
