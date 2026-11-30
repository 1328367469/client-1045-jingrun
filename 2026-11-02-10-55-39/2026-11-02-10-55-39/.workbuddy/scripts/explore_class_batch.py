# -*- coding: utf-8 -*-
"""探查商品分类(耗材)、批次库存表结构"""
import sys, pyodbc
sys.stdout.reconfigure(encoding='utf-8')
CONN = "Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;"

def q(db, sql):
    conn = pyodbc.connect(CONN % db, timeout=15)
    cur = conn.cursor()
    cur.execute(sql)
    rows = cur.fetchall()
    conn.close()
    return rows

# 1. PTYPECLASSINFO 内容（各账套）
for db in ["MD2025", "JRZL", "JRHY", "THZH"]:
    rows = q(db, "SELECT * FROM PTYPECLASSINFO")
    print("=== %s PTYPECLASSINFO (%d行) ===" % (db, len(rows)))
    for r in rows[:20]:
        print("  ", tuple(r))

# 2. ptype 中分类字段样例（MD2025）
print("\n=== MD2025 ptype 分类字段样例 ===")
rows = q("MD2025", "SELECT TOP 10 PtypeClassid, classify, Type, UserCode, FullName FROM ptype WHERE deleted=0 ORDER BY PtypeClassid")
for r in rows:
    print("  classid=%s classify=%r type=%r %s %s" % (r.PtypeClassid, r.classify, r.Type, r.UserCode, r.FullName[:30]))

# 3. ptype 分类分布
print("\n=== MD2025 ptype PtypeClassid 分布 ===")
rows = q("MD2025", "SELECT PtypeClassid, COUNT(*) FROM ptype WHERE deleted=0 GROUP BY PtypeClassid ORDER BY PtypeClassid")
for r in rows:
    print("  classid=%s -> %d 个商品" % (r.PtypeClassid, r[1]))

# 4. GoodsStocks 字段
print("\n=== GoodsStocks 字段 ===")
rows = q("MD2025", "SELECT c.name, t.name AS typ FROM sys.columns c JOIN sys.types t ON c.user_type_id=t.user_type_id WHERE c.object_id=OBJECT_ID('dbo.GoodsStocks') ORDER BY c.column_id")
for r in rows:
    print("  %-22s %s" % (r.name, r.typ))

# 5. SNList 字段
print("\n=== SNList 字段 ===")
rows = q("MD2025", "SELECT c.name, t.name AS typ FROM sys.columns c JOIN sys.types t ON c.user_type_id=t.user_type_id WHERE c.object_id=OBJECT_ID('dbo.SNList') ORDER BY c.column_id")
for r in rows:
    print("  %-22s %s" % (r.name, r.typ))
