# -*- coding: utf-8 -*-
"""确认入库单结构与美渡在各账套中的供应商名称"""
import sys, pyodbc
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')

CONN = "Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;"

def q(db, sql):
    conn = pyodbc.connect(CONN % db, timeout=15)
    cur = conn.cursor()
    cur.execute(sql)
    rows = cur.fetchall()
    conn.close()
    return rows

# 1. 美渡账套 10月出库给 3 家关联公司的商品
print("=== MD2025 10月销售出库给关联公司（按客户×商品）===")
rows = q("MD2025", """
    SELECT bt.FullName AS cust, pt.FullName AS goods, pt.Standard AS std, pt.Unit1 AS unit,
           SUM(sb.Qty) AS qty, SUM(sb.TaxTotal) AS amt, COUNT(DISTINCT bi.BillID) AS bills
    FROM SaleBill sb
    JOIN BillIndex bi ON sb.BillID = bi.BillID
    JOIN btype bt ON bi.BRec = bt.Rec
    JOIN ptype pt ON sb.PRec = pt.Rec
    WHERE bi.BillDate >= '2026-10-01' AND bi.BillDate < '2026-11-01'
      AND bi.BillType = 11 AND bi.draft = 0
      AND (bt.FullName LIKE '%景润智疗%' OR bt.FullName LIKE '%景润汇元%' OR bt.FullName LIKE '%天泓众合%')
    GROUP BY bt.FullName, pt.FullName, pt.Standard, pt.Unit1
    ORDER BY bt.FullName, pt.FullName""")
print("组合数 =", len(rows))
for r in rows:
    print("  %-18s | %-30s | %s | %s | 数量%s | 金额%s | %s单" %
          (r.cust[:18], r.goods[:30], r.std, r.unit, r.qty, round(r.amt,2), r.bills))

# 2. 各账套 10月进货单的供应商分布
for db in ["JRZL", "JRHY", "THZH"]:
    print("\n=== %s 10月进货单(BillType=34)供应商分布 ===" % db)
    rows = q(db, """
        SELECT bt.FullName AS sup, COUNT(DISTINCT bi.BillID) AS bills, SUM(bi.totalqty) AS qty
        FROM BillIndex bi
        JOIN btype bt ON bi.BRec = bt.Rec
        WHERE bi.BillDate >= '2026-10-01' AND bi.BillDate < '2026-11-01'
          AND bi.BillType = 34 AND bi.draft = 0
        GROUP BY bt.FullName""")
    for r in rows:
        print("  %-45s 单据%s 总数量%s" % (r.sup[:45], r.bills, r.qty))

# 3. BuyBill 明细结构确认
print("\n=== BuyBill 字段（前15个）===")
rows = q("JRZL", "SELECT TOP 15 c.name, t.name AS typ FROM sys.columns c JOIN sys.types t ON c.user_type_id=t.user_type_id WHERE c.object_id=OBJECT_ID('dbo.BuyBill') ORDER BY c.column_id")
for r in rows:
    print("  %-20s %s" % (r.name, r.typ))
