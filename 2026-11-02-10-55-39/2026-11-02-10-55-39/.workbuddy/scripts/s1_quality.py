# -*- coding: utf-8 -*-
"""S1 补充：单位语义、仓库名称空值、过期批次范围"""
import sys, pyodbc
sys.stdout.reconfigure(encoding='utf-8')
conn = pyodbc.connect("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=MD2025;UID=sa;PWD=123;", timeout=20)
cur = conn.cursor()

print("### Stock 仓库档案")
cur.execute("SELECT Rec, UserCode, Name FROM Stock ORDER BY Rec")
for r in cur.fetchall():
    print("  Rec=%-4s %-8s %r" % (r.Rec, r.UserCode, r.Name))

print("\n### 单位语义：ptype 单位字段 vs 明细 unit/UnitRate")
cur.execute("""SELECT pt.UserCode, pt.FullName, pt.Unit1, pt.Unit2, pt.TinyUnit, pt.UnitRate1, pt.TinyRate, pt.if_tiny
               FROM ptype pt WHERE pt.UserCode = '01010001'""")
r = cur.fetchone()
print("  %s %s | Unit1=%r Unit2=%r TinyUnit=%r UnitRate1=%s TinyRate=%s if_tiny=%s" %
      (r.UserCode, r.FullName, r.Unit1, r.Unit2, r.TinyUnit, r.UnitRate1, r.TinyRate, r.if_tiny))

cur.execute("""SELECT TOP 5 sb.unit, sb.UnitRate, sb.Qty, sb.AssQty, sb.SalePrice, sb.TaxPrice, sb.TaxTotal
               FROM SaleBill sb JOIN ptype pt ON sb.PRec=pt.Rec WHERE pt.UserCode='01010001'""")
for r in cur.fetchall():
    print("  明细: unit=%s UnitRate=%s Qty=%s AssQty=%s 售价=%s 含税价=%s 含税额=%s" % tuple(r))

print("\n### 耗材批次中已过期/无效期批次的规模（相对 2026-10-31 基准）")
cur.execute("""
SELECT
  SUM(CASE WHEN gs.Qty = 0 THEN 1 ELSE 0 END) AS zero_qty,
  SUM(CASE WHEN gs.Qty <> 0 AND gs.ValidityPeriod IS NULL THEN 1 ELSE 0 END) AS null_val,
  SUM(CASE WHEN gs.Qty <> 0 AND gs.ValidityPeriod < '2026-10-31' THEN 1 ELSE 0 END) AS expired,
  SUM(CASE WHEN gs.Qty <> 0 AND gs.ValidityPeriod >= '2026-10-31' THEN 1 ELSE 0 END) AS valid,
  COUNT(*) AS total
FROM GoodsStocks gs JOIN ptype pt ON gs.PRec = pt.Rec
WHERE pt.sonnum=0 AND pt.deleted=0
  AND (pt.ParId LIKE '00007%' OR pt.ParId LIKE '00008%' OR pt.ParId LIKE '00012%')""")
r = cur.fetchone()
print("  总批次记录=%s | 零库存=%s | 无效期(有库存)=%s | 已过期(有库存)=%s | 有效=%s" %
      (r.total, r.zero_qty, r.null_val, r.expired, r.valid))

print("\n### 耗材分类层级树（1-2级）")
cur.execute("""SELECT typeId, FullName, leveal, sonnum FROM ptype
               WHERE leveal <= 2 AND deleted=0
                 AND (typeId LIKE '00007%' OR typeId LIKE '00008%' OR typeId LIKE '00012%')
               ORDER BY typeId""")
for r in cur.fetchall():
    print("  %-12s L%s %s (子项%s)" % (r.typeId, r.leveal, r.FullName, r.sonnum))
conn.close()
