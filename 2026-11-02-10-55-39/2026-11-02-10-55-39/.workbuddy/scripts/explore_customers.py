# -*- coding: utf-8 -*-
"""查医院客户与历史销售客户分布"""
import sys
sys.path.insert(0, r"C:\Users\Administrator\WorkBuddy\2026-11-02-10-55-39\.workbuddy\scripts")
import db
sys.stdout.reconfigure(encoding='utf-8')

print("=== btype 客户档案中含'医院'的客户 ===")
rows = db.query("SELECT Rec, FullName, deleted FROM btype WHERE FullName LIKE '%医院%' ORDER BY FullName")
for r in rows:
    print("  Rec=%-6s %s %s" % (r.Rec, r.FullName, "(已删除)" if r.deleted else ""))

print("\n=== 全部客户（末级）===")
rows = db.query("SELECT Rec, FullName FROM btype WHERE sonnum=0 AND deleted=0 ORDER BY FullName")
for r in rows:
    print("  Rec=%-6s %s" % (r.Rec, r.FullName))

print("\n=== 2026年全部销售出库客户分布 ===")
rows = db.query("""
    SELECT bt.FullName, COUNT(DISTINCT bi.BillID) AS bills, SUM(sb.Qty) AS qty, SUM(sb.TaxTotal) AS amt
    FROM SaleBill sb
    JOIN BillIndex bi ON sb.BillID = bi.BillID
    JOIN btype bt ON bi.BRec = bt.Rec
    WHERE bi.BillDate >= '2026-01-01' AND bi.BillDate < '2026-11-01' AND bi.BillType = 11 AND bi.draft = 0
    GROUP BY bt.FullName ORDER BY amt DESC""")
for r in rows:
    print("  %-45s 单据%s 数量%s 金额%s" % (r.FullName[:45], r.bills, r.qty, r.amt))

print("\n=== JRZL 中 2026 年销售单按月分布 ===")
rows = db.query("""
    SELECT CONVERT(varchar(7), BillDate, 120) AS ym, COUNT(*) AS n
    FROM BillIndex WHERE BillDate >= '2026-01-01' AND BillDate < '2026-11-01' AND BillType = 11 AND draft = 0
    GROUP BY CONVERT(varchar(7), BillDate, 120) ORDER BY ym""")
for r in rows:
    print("  %s -> %s 张" % (r.ym, r.n))
