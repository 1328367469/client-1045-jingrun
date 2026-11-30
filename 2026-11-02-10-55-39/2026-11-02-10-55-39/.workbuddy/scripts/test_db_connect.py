# -*- coding: utf-8 -*-
"""用 pyodbc + Native Client 10.0 连接千方百剂数据库"""
import pyodbc, sys
sys.stdout.reconfigure(encoding='utf-8')

ok = None
for db in ["【景润智疗】", "景润智疗"]:
    try:
        cs = ("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;"
              f"Database={db};UID=sa;PWD=123;")
        conn = pyodbc.connect(cs, timeout=15)
        ok = db
        print("CONNECTED database=%s" % db)
        break
    except Exception as e:
        print("FAIL db=%s -> %s" % (db, str(e)[:200]))

if not ok:
    print("ALL FAILED")
    sys.exit(1)

cur = conn.cursor()
cur.execute("SELECT @@VERSION")
print("版本:", cur.fetchone()[0].split("\n")[0])

cur.execute("SELECT COUNT(*) FROM sys.tables")
total = cur.fetchone()[0]
print("\n数据库【%s】共 %d 张表：" % (ok, total))
cur.execute("SELECT s.name + '.' + t.name FROM sys.tables t JOIN sys.schemas s ON t.schema_id=s.schema_id ORDER BY s.name, t.name")
for r in cur.fetchall():
    print("  -", r[0])

conn.close()
print("\nDONE")
