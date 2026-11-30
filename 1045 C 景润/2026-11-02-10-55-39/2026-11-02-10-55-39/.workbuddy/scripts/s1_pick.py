# -*- coding: utf-8 -*-
"""S1 小样本试取：1个耗材商品 × 1家医院 × 2026年10月，验证 商品编码+批号 关联"""
import sys, pyodbc
sys.stdout.reconfigure(encoding='utf-8')
conn = pyodbc.connect("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=MD2025;UID=sa;PWD=123;", timeout=20)
cur = conn.cursor()

# D6 采购订单类型语义
print("### D6 采购订单 billtype 与单据前缀对照")
cur.execute("""SELECT billtype, LEFT(Billcode,2) AS pfx, COUNT(*) n FROM OrderIndex
               GROUP BY billtype, LEFT(Billcode,2) ORDER BY billtype""")
for r in cur.fetchall():
    print("  billtype=%s 前缀=%s -> %d 张" % (r.billtype, r.pfx, r.n))

# 挑选样本：2026年10月有批号销售且当前有库存的耗材商品 + 该商品销量最大的医院
print("\n### 样本选择：2026年10月耗材批次销售 TOP5（商品×医院）")
cur.execute("""
SELECT TOP 5 pt.UserCode, pt.FullName, bt.UserCode AS bcode, bt.FullName AS hosp,
       SUM(sb.Qty) AS qty, COUNT(DISTINCT sb.jobnumber) AS lots
FROM SaleBill sb
JOIN BillIndex bi ON sb.BillID = bi.BillID
JOIN ptype pt ON sb.PRec = pt.Rec
JOIN btype bt ON bi.BRec = bt.Rec
WHERE pt.sonnum = 0 AND pt.deleted = 0
  AND (pt.ParId LIKE '00007%' OR pt.ParId LIKE '00008%' OR pt.ParId LIKE '00012%')
  AND bi.BillDate >= '2026-10-01' AND bi.BillDate < '2026-11-01'
  AND bi.BillType = 11 AND bi.draft = 0
GROUP BY pt.UserCode, pt.FullName, bt.UserCode, bt.FullName
ORDER BY qty DESC""")
samples = cur.fetchall()
for r in samples:
    print("  %-10s %-26s | 医院%s %-30s | 销量%s | 批次数%s" % (r.UserCode, (r.FullName or '')[:26], r.bcode, (r.hosp or '')[:30], r.qty, r.lots))
conn.close()
