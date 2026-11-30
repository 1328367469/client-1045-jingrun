# -*- coding: utf-8 -*-
"""确认 SaleBill 结构与正确关联字段"""
import sys
sys.path.insert(0, r"C:\Users\Administrator\WorkBuddy\2026-11-02-10-55-39\.workbuddy\scripts")
import db
sys.stdout.reconfigure(encoding='utf-8')

print("=== SaleBill 字段 ===")
cols = db.columns("dbo.SaleBill")
for name, typ, ln, nullable in cols:
    print("  %-22s %-12s len=%s" % (name, typ, ln))

print("\n=== 试探 PRec/KRec/GRec 关联 ===")
rows = db.query("""
    SELECT TOP 3 sb.PRec, sb.KRec, sb.GRec,
           (SELECT FullName FROM ptype WHERE Rec = sb.PRec) AS p1,
           (SELECT FullName FROM ptype WHERE Rec = sb.GRec) AS p2,
           (SELECT FullName FROM Stock WHERE Rec = sb.KRec) AS stock1,
           (SELECT Name FROM ptype WHERE Rec = sb.PRec) AS name1
    FROM SaleBill sb
    WHERE sb.BillID IN (SELECT BillID FROM BillIndex WHERE BillDate >= '2026-09-01' AND BillDate < '2026-11-01' AND BillType = 11)""")
for r in rows:
    print("  PRec=%s KRec=%s GRec=%s | ptype(PRec)=%r | ptype(GRec)=%r | stock=%r | name=%r" %
          (r.PRec, r.KRec, r.GRec, r.p1, r.p2, r.stock1, r.name1))

print("\n=== 样例明细 ===")
rows = db.query("""
    SELECT TOP 5 bi.BillCode, bi.BillDate, bt.FullName AS customer,
           pt.FullName AS goods, sb.Qty, sb.SalePrice, sb.TaxTotal
    FROM SaleBill sb
    JOIN BillIndex bi ON sb.BillID = bi.BillID
    JOIN btype bt ON bi.BRec = bt.Rec
    JOIN ptype pt ON sb.PRec = pt.Rec
    WHERE bi.BillDate >= '2026-09-01' AND bi.BillDate < '2026-11-01' AND bi.BillType = 11""")
for r in rows:
    print("  %s | %s | %s | %s | 数量%s | 价%s | 税额%s" %
          (r.BillCode, r.BillDate, r.customer, (r.goods or "")[:40], r.Qty, r.SalePrice, r.TaxTotal))
