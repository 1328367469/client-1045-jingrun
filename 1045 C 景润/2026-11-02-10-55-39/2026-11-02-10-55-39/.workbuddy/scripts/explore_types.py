# -*- coding: utf-8 -*-
"""确认 JT/XT 单据类型、红字单、负数量情况"""
import sys
sys.path.insert(0, r"C:\Users\Administrator\WorkBuddy\2026-11-02-10-55-39\.workbuddy\scripts")
import db
sys.stdout.reconfigure(encoding='utf-8')

print("=== JT/XT 单据样例 ===")
rows = db.query("""
    SELECT TOP 10 BillCode, BillDate, BillType, RedWord, draft, IFChecked, Comment, totalmoney,
           (SELECT FullName FROM btype WHERE Rec = BillIndex.BRec) AS customer
    FROM BillIndex
    WHERE BillDate >= '2026-09-01' AND BillDate < '2026-11-01' AND BillType IN (6, 45)
    ORDER BY BillType""")
for r in rows:
    print("  %s | %s | 类型%s | 红字%s | 草稿%s | 审核%s | %s | 金额%s | 客户=%s" %
          (r.BillCode, r.BillDate, r.BillType, r.RedWord, r.draft, r.IFChecked, (r.Comment or '')[:20], r.totalmoney, (r.customer or '')[:30]))

print("\n=== 9-10月销售单：红字/草稿/负数检查 ===")
rows = db.query("""
    SELECT SUM(CASE WHEN RedWord = 1 THEN 1 ELSE 0 END) AS red_cnt,
           SUM(CASE WHEN draft = 1 THEN 1 ELSE 0 END) AS draft_cnt,
           SUM(CASE WHEN IFChecked = 1 THEN 1 ELSE 0 END) AS checked_cnt,
           COUNT(*) AS total_cnt
    FROM BillIndex WHERE BillDate >= '2026-09-01' AND BillDate < '2026-11-01' AND BillType = 11""")
r = rows[0]
print("  销售单总数=%s 红字=%s 草稿=%s 已审核=%s" % (r.total_cnt, r.red_cnt, r.draft_cnt, r.checked_cnt))

rows = db.query("""
    SELECT COUNT(*) AS neg_rows FROM SaleBill sb
    JOIN BillIndex bi ON sb.BillID = bi.BillID
    WHERE bi.BillDate >= '2026-09-01' AND bi.BillDate < '2026-11-01' AND bi.BillType = 11 AND sb.Qty < 0""")
print("  明细负数量行数 =", rows[0].neg_rows)

print("\n=== 9-10月销售出库的客户（去重）===")
rows = db.query("""
    SELECT DISTINCT bt.FullName FROM BillIndex bi
    JOIN btype bt ON bi.BRec = bt.Rec
    WHERE bi.BillDate >= '2026-09-01' AND bi.BillDate < '2026-11-01' AND bi.BillType = 11""")
for r in rows:
    print("  -", r.FullName)

print("\n=== 商品类别（区分耗材）===")
rows = db.query("""
    SELECT DISTINCT pt.Type FROM SaleBill sb
    JOIN BillIndex bi ON sb.BillID = bi.BillID
    JOIN ptype pt ON sb.PRec = pt.Rec
    WHERE bi.BillDate >= '2026-09-01' AND bi.BillDate < '2026-11-01' AND bi.BillType = 11""")
for r in rows:
    print("  -", r.Type)
