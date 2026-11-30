# -*- coding: utf-8 -*-
"""连接 JRZL（景润智疗）并列出所有表"""
import pyodbc, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = pyodbc.connect("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=JRZL;UID=sa;PWD=123;", timeout=15)
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM sys.tables")
total = cur.fetchone()[0]
print("数据库 JRZL 共 %d 张表：" % total)
cur.execute("SELECT s.name + '.' + t.name, (SELECT COUNT(*) FROM sys.columns c WHERE c.object_id = t.object_id) "
            "FROM sys.tables t JOIN sys.schemas s ON t.schema_id=s.schema_id ORDER BY s.name, t.name")
rows = cur.fetchall()
for r in rows:
    print("  - %-50s (%d列)" % (r[0], r[1]))
conn.close()
print("\nDONE")
