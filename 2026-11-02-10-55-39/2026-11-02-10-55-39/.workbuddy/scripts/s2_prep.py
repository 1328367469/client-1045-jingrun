# -*- coding: utf-8 -*-
"""S2 前置：确认赠品/停用/供应商字段 + 医院清单 + 采购在途结构"""
import sys, pyodbc
sys.stdout.reconfigure(encoding='utf-8')
conn = pyodbc.connect("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=MD2025;UID=sa;PWD=123;", timeout=20)
cur = conn.cursor()

print("=== 1) SaleBill 疑似赠品/费用相关列 ===")
cur.execute("""SELECT COLUMN_NAME, DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME='SaleBill' AND (COLUMN_NAME LIKE '%resent%' OR COLUMN_NAME LIKE '%ift%'
 OR COLUMN_NAME LIKE '%Gift%' OR COLUMN_NAME LIKE '%Fee%' OR COLUMN_NAME LIKE '%Type%'
 OR COLUMN_NAME LIKE '%Price%' OR COLUMN_NAME LIKE '%Total%' OR COLUMN_NAME LIKE '%Rate%')""")
for r in cur.fetchall():
    print("  ", r[0], r[1])

print("\n=== 2) GoodsStocks StopUse 分布 ===")
cur.execute("SELECT StopUse, COUNT(*) FROM GoodsStocks GROUP BY StopUse")
for r in cur.fetchall():
    print("   StopUse=%s : %s 条" % (r[0], r[1]))

print("\n=== 3) 美渡账套 10月及前3月有销售出库的客户（医院） ===")
cur.execute("""
SELECT bt.UserCode, bt.FullName, bt.deleted, bt.StopSale,
       SUM(CASE WHEN bi.BillDate>='2026-07-01' AND bi.BillDate<'2026-10-01' THEN 1 ELSE 0 END) AS 前3月单数,
       SUM(CASE WHEN bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01' THEN 1 ELSE 0 END) AS 十月单数
FROM BillIndex bi JOIN btype bt ON bi.BRec=bt.Rec
WHERE bi.BillType=11 AND bi.draft=0
  AND bi.BillDate>='2026-07-01' AND bi.BillDate<'2026-11-01'
GROUP BY bt.UserCode, bt.FullName, bt.deleted, bt.StopSale
ORDER BY 前3月单数 DESC""")
rows = cur.fetchall()
for r in rows:
    print("   %-8s %-40s del=%s stop=%s 前3月%-4s 10月%s" % (r[0], (r[1] or '')[:38], r[2], r[3], r[4], r[5]))
print("   合计客户数:", len(rows))

print("\n=== 4) OrderIndex / OrderBill 结构与在途 ===")
cur.execute("""SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='OrderIndex'
ORDER BY ORDINAL_POSITION""")
print("   OrderIndex列:", ", ".join(r[0] for r in cur.fetchall())[:600])
cur.execute("""SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='OrderBill'
ORDER BY ORDINAL_POSITION""")
print("   OrderBill列:", ", ".join(r[0] for r in cur.fetchall())[:600])

print("\n=== 5) 在途订单（耗材）===")
cur.execute("""
SELECT oi.billtype, COUNT(DISTINCT oi.BillID) AS 单数, SUM(CASE WHEN ob.qty>ob.ReachQty THEN ob.qty-ob.ReachQty ELSE 0 END) AS 在途量
FROM OrderIndex oi JOIN OrderBill ob ON oi.BillID=ob.BillID
JOIN ptype pt ON ob.PRec=pt.Rec
WHERE pt.sonnum=0 AND pt.deleted=0
  AND (pt.ParId LIKE '00007%' OR pt.ParId LIKE '00008%' OR pt.ParId LIKE '00012%')
GROUP BY oi.billtype""")
for r in cur.fetchall():
    print("   billtype=%s 单数=%s 在途量=%s" % (r[0], r[1], r[2]))

print("\n=== 6) 耗材商品数量 & 是否有库存/销售 ===")
cur.execute("""
SELECT COUNT(*) FROM ptype
WHERE sonnum=0 AND deleted=0 AND (ParId LIKE '00007%' OR ParId LIKE '00008%' OR ParId LIKE '00012%')""")
print("   耗材末级商品数:", cur.fetchone()[0])
conn.close()
