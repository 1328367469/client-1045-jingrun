# -*- coding: utf-8 -*-
"""核查：红冲/0元明细 + OrderIndex 300/301 方向与时效"""
import sys, pyodbc
sys.stdout.reconfigure(encoding='utf-8')
c = pyodbc.connect("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=MD2025;UID=sa;PWD=123;", timeout=30)
cur = c.cursor()
CATE = "(pt.ParId LIKE '00007%' OR pt.ParId LIKE '00008%' OR pt.ParId LIKE '00012%')"

print("=== 1) D3 红冲/草稿真实分布（近12月，耗材，类型11/45）===")
cur.execute("""
SELECT bi.BillType, bi.RedWord, bi.IFChecked, bi.draft, COUNT(*) 行数
FROM SaleBill sb JOIN BillIndex bi ON sb.BillID=bi.BillID JOIN ptype pt ON sb.PRec=pt.Rec
WHERE pt.deleted=0 AND %s AND bi.BillType IN (11,45)
  AND bi.BillDate>='2025-11-01' AND bi.BillDate<'2026-11-01'
GROUP BY bi.BillType, bi.RedWord, bi.IFChecked, bi.draft ORDER BY 1,2,3,4""" % CATE)
for r in cur.fetchall():
    print("   类型%-3s RedWord=%-2s 审核=%-2s 草稿=%-2s 行数=%s" % (r[0], r[1], r[2], r[3], r[4]))

print("\n=== 2) 0元明细样例（疑似赠品）===")
cur.execute("""
SELECT TOP 8 bi.BillCode, bi.BillDate, bt.FullName, pt.FullName, sb.Qty, sb.SalePrice, sb.TaxTotal
FROM SaleBill sb JOIN BillIndex bi ON sb.BillID=bi.BillID JOIN ptype pt ON sb.PRec=pt.Rec
LEFT JOIN btype bt ON bi.BRec=bt.Rec
WHERE pt.deleted=0 AND %s AND bi.BillType=11 AND bi.draft=0
  AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01' AND sb.TaxTotal<=0
ORDER BY bi.BillDate""" % CATE)
for r in cur.fetchall():
    print("   %s %s | %s | %s | 数量%s 单价%s 金额%s" % (r[0], r[1].strftime('%Y-%m-%d'), r[2], r[3][:22], r[4], r[5], r[6]))

print("\n=== 3) OrderIndex 300/301 方向 ===")
for bt_ in (300, 301):
    cur.execute("""
SELECT TOP 5 oi.billtype, oi.Billcode, oi.BillDate, ISNULL(bt.FullName,'(空)') 对方, oi.BillOver, oi.checked, COUNT(*) 明细, SUM(ob.qty) qty
FROM OrderIndex oi JOIN OrderBill ob ON oi.BillID=ob.BillID JOIN ptype pt ON ob.PRec=pt.Rec
LEFT JOIN btype bt ON oi.BRec=bt.Rec
WHERE pt.deleted=0 AND %s AND oi.billtype=?
GROUP BY oi.billtype, oi.Billcode, oi.BillDate, bt.FullName, oi.BillOver, oi.checked, oi.BillID
ORDER BY oi.BillDate DESC""" % CATE, [bt_])
    print(" --- billtype=%s 最近5单 ---" % bt_)
    for r in cur.fetchall():
        print("   %s %s 对方=%-32s 关闭=%s 审核=%s 明细%s行 数量%s" % (r[1], r[2].strftime('%Y-%m-%d'), (r[3] or '')[:30], r[4], r[5], r[6], r[7]))

print("\n=== 4) 300/301 按年月分布（耗材）===")
cur.execute("""
SELECT oi.billtype, CONVERT(varchar(7), oi.BillDate, 120) ym, COUNT(DISTINCT oi.BillID) 单数,
       SUM(CASE WHEN ob.qty>ob.ReachQty THEN ob.qty-ob.ReachQty ELSE 0 END) 在途
FROM OrderIndex oi JOIN OrderBill ob ON oi.BillID=ob.BillID JOIN ptype pt ON ob.PRec=pt.Rec
WHERE pt.deleted=0 AND %s AND oi.BillDate>='2026-01-01'
GROUP BY oi.billtype, CONVERT(varchar(7), oi.BillDate, 120)
ORDER BY 1,2""" % CATE)
for r in cur.fetchall():
    print("   类型%s %s 单数=%s 在途=%s" % (r[0], r[1], r[2], r[3]))

print("\n=== 5) 2026年 未关闭的在途订单明细 ===")
cur.execute("""
SELECT oi.billtype, oi.Billcode, oi.BillDate, oi.ReachDate, ISNULL(bt.FullName,'(空)') 对方,
       oi.BillOver, oi.checked, pt.UserCode, pt.FullName, ob.qty, ob.ReachQty, (ob.qty-ob.ReachQty) 在途
FROM OrderIndex oi JOIN OrderBill ob ON oi.BillID=ob.BillID JOIN ptype pt ON ob.PRec=pt.Rec
LEFT JOIN btype bt ON oi.BRec=bt.Rec
WHERE pt.deleted=0 AND %s AND ob.qty>ob.ReachQty
  AND oi.BillDate>='2026-01-01'
ORDER BY oi.BillDate DESC""" % CATE)
rows = cur.fetchall()
for r in rows:
    print("   %s %s 预计到货%s 对方=%-26s 关闭%s 审核%s | %s %s 订%s 到%s 在途%s" %
          (r[0], r[1], r[3], (r[4] or '')[:24], r[5], r[6], r[7], r[8][:16], r[9], r[10], r[11]))
print("   共 %d 行" % len(rows))
c.close()
