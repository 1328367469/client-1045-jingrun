# -*- coding: utf-8 -*-
"""S0 结构探查：库级概况 + 表的字段/类型/主键/外键/注释数量"""
import sys, pyodbc
sys.stdout.reconfigure(encoding='utf-8')
CONN = "Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;"

conn = pyodbc.connect(CONN % "MD2025", timeout=20)
cur = conn.cursor()

print("### 库概况")
cur.execute("SELECT DB_NAME() AS db, @@VERSION AS ver")
r = cur.fetchone()
print("数据库:", r.db, "|", r.ver.split("\n")[0])

cur.execute("""SELECT
  (SELECT COUNT(*) FROM sys.tables) AS tables,
  (SELECT COUNT(*) FROM sys.views) AS views,
  (SELECT COUNT(*) FROM sys.procedures) AS procs,
  (SELECT COUNT(*) FROM sys.foreign_keys) AS fks,
  (SELECT COUNT(*) FROM sys.columns) AS cols,
  (SELECT COUNT(*) FROM sys.extended_properties WHERE minor_id > 0) AS col_comments""")
r = cur.fetchone()
print("表:%d 视图:%d 存储过程:%d 外键:%d 列总数:%d 列注释:%d" %
      (r.tables, r.views, r.procs, r.fks, r.cols, r.col_comments))

print("\n### 视图清单")
cur.execute("SELECT name FROM sys.views ORDER BY name")
vs = [x[0] for x in cur.fetchall()]
print(" 视图数:", len(vs), "->", ", ".join(vs[:30]) if vs else "(无)")

print("\n### 表结构（表名 列数 主键数 外键数 列注释数）")
cur.execute("""
SELECT t.name AS tbl,
  (SELECT COUNT(*) FROM sys.columns c WHERE c.object_id=t.object_id) AS ncol,
  (SELECT COUNT(*) FROM sys.index_columns ic
     JOIN sys.indexes i ON ic.object_id=i.object_id AND ic.index_id=i.index_id
     WHERE i.object_id=t.object_id AND i.is_primary_key=1) AS npk,
  (SELECT COUNT(*) FROM sys.foreign_keys f WHERE f.parent_object_id=t.object_id) AS nfk,
  (SELECT COUNT(*) FROM sys.extended_properties ep
     WHERE ep.major_id=t.object_id AND ep.minor_id>0) AS ncomment
FROM sys.tables t ORDER BY t.name""")
rows = cur.fetchall()
print("表数:", len(rows))
conn.close()

import io
buf = io.StringIO()
buf.write("%-45s %6s %5s %5s %7s\n" % ("表名", "列数", "主键", "外键", "列注释"))
for r in rows:
    buf.write("%-45s %6d %5d %5d %7d\n" % (r.tbl, r.ncol, r.npk, r.nfk, r.ncomment))
open(r"C:\Users\Administrator\WorkBuddy\2026-11-02-10-55-39\.workbuddy\scripts\s0_tables.txt", "w", encoding="utf-8").write(buf.getvalue())
print("已写出 s0_tables.txt")
