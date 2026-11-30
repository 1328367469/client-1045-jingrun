# -*- coding: utf-8 -*-
"""确认单据类型与数据样式"""
import sys
sys.path.insert(0, r"C:\Users\Administrator\WorkBuddy\2026-11-02-10-55-39\.workbuddy\scripts")
import db
sys.stdout.reconfigure(encoding='utf-8')

# 1. BillType 分布（9-10月）
print("=== BillIndex 2026-09~10 各 BillType 分布 ===")
for r in db.query("""
    SELECT BillType, LEFT(BillCode, 4) AS prefix, COUNT(*) AS n
    FROM BillIndex
    WHERE BillDate >= '2026-09-01' AND BillDate < '2026-11-01'
    GROUP BY BillType, LEFT(BillCode, 4)
    ORDER BY BillType, prefix"""):
    print("  BillType=%-4s 前缀=%-6s 单据数=%s" % (r.BillType, r.prefix, r.n))

# 2. SendBill 明细样例
print("\n=== SendBill 明细样例（关联单据头/商品/客户）===")
rows = db.query("""
    SELECT TOP 5 bi.BillCode, bi.BillDate, bi.BillType, bt.FullName AS customer,
           pt.FullName AS goods, sb.Qty, sb.SalePrice, sb.TaxTotal
    FROM SendBill sb
    JOIN BillIndex bi ON sb.BillID = bi.BillID
    JOIN btype bt ON bi.BRec = bt.Rec
    JOIN ptype pt ON sb.GRec = pt.Rec
    WHERE bi.BillDate >= '2026-09-01' AND bi.BillDate < '2026-11-01'""")
for r in rows:
    print("  %s | %s | 类型%s | %s | %s | 数量%s | 价%s | 税额%s" %
          (r.BillCode, r.BillDate, r.BillType, r.customer, r.goods, r.Qty, r.SalePrice, r.TaxTotal))

# 3. SaleBill 是否也有关联数据
print("\n=== SaleBill 明细样例 ===")
try:
    rows = db.query("""
        SELECT TOP 3 bi.BillCode, bi.BillDate, bt.FullName AS customer, pt.FullName AS goods, sb.Qty
        FROM SaleBill sb
        JOIN BillIndex bi ON sb.BillID = bi.BillID
        JOIN btype bt ON bi.BRec = bt.Rec
        JOIN ptype pt ON sb.GRec = pt.Rec
        WHERE bi.BillDate >= '2026-09-01' AND bi.BillDate < '2026-11-01'""")
    for r in rows:
        print("  %s | %s | %s | %s | 数量%s" % (r.BillCode, r.BillDate, r.customer, r.goods, r.Qty))
except Exception as e:
    print("  SaleBill 查询失败:", str(e)[:150])
