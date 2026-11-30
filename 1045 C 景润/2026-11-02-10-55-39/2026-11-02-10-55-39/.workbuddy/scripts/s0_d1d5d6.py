# -*- coding: utf-8 -*-
"""S0-3：D1 停机标记语义 & D5/D6 参数落点抽样"""
import sys, pyodbc
sys.stdout.reconfigure(encoding='utf-8')
conn = pyodbc.connect("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=MD2025;UID=sa;PWD=123;", timeout=20)
cur = conn.cursor()

print("### D1 ptype 状态类字段取值分布（耗材类商品）")
cur.execute("""
SELECT Status, StopSale, deleted, Firstcheck, COUNT(*) AS n
FROM ptype
WHERE sonnum = 0 AND deleted = 0
  AND (ParId LIKE '00007%' OR ParId LIKE '00008%' OR ParId LIKE '00012%')
GROUP BY Status, StopSale, deleted, Firstcheck ORDER BY n DESC""")
for r in cur.fetchall():
    print("  Status=%s StopSale=%s deleted=%s Firstcheck=%s -> %d 个" % (r.Status, r.StopSale, r.deleted, r.Firstcheck, r.n))

print("\n### D1 有效期管理/保质期字段样例")
cur.execute("""SELECT TOP 8 UserCode, FullName, ValidityDays, UsefulLifeDay, UsefulLifeMonth,
                      if_tiny, TinyUnit, TinyRate, TypeStatus, TradeMark
               FROM ptype WHERE sonnum=0 AND deleted=0
                 AND (ParId LIKE '00007%' OR ParId LIKE '00008%' OR ParId LIKE '00012%')""")
for r in cur.fetchall():
    print("  %-10s %-28s ValidityDays=%s LifeDay=%s LifeMon=%s tiny=%s/%s/%s 合格状态=%r 商标=%r" %
          (r.UserCode, (r.FullName or '')[:28], r.ValidityDays, r.UsefulLifeDay, r.UsefulLifeMonth,
           r.if_tiny, r.TinyUnit, r.TinyRate, r.TypeStatus, r.TradeMark))

print("\n### D5 UpperLowLimit 样例（库存上下限）")
cur.execute("""SELECT TOP 8 u.Ktypeid, pt.UserCode, pt.FullName, u.UpperLimit, u.LowLimit, u.InputFlag
               FROM UpperLowLimit u JOIN ptype pt ON u.PRec = pt.Rec""")
rows = cur.fetchall()
print("  记录数:", len(rows))
for r in rows:
    print("  %-8s %-10s %-26s 上限=%s 下限=%s flag=%s" % (r.Ktypeid, r.UserCode, (r.FullName or '')[:26], r.UpperLimit, r.LowLimit, r.InputFlag))

print("\n### D6 OrderBill/OrderIndex 样例（采购订单，含在途）")
cur.execute("""SELECT TOP 5 oi.Billcode, oi.BillDate, oi.ReachDate, oi.billtype, oi.checked, oi.BillOver,
                      pt.UserCode, pt.FullName, ob.qty, ob.ReachQty
               FROM OrderBill ob
               JOIN OrderIndex oi ON ob.BillID = oi.BillID
               JOIN ptype pt ON ob.PRec = pt.Rec
               ORDER BY oi.BillDate DESC""")
for r in cur.fetchall():
    print("  %s | 单据日期%s | 预计到货%s | 类型%s | 审核%s | 完结%s | %s %s | 订购%s 已到%s" %
          (r.Billcode, r.BillDate, r.ReachDate, r.billtype, r.checked, r.BillOver,
           r.UserCode, (r.FullName or '')[:20], r.qty, r.ReachQty))

print("\n### D6 订单表总行数/状态分布")
cur.execute("SELECT billtype, checked, COUNT(*) FROM OrderIndex GROUP BY billtype, checked ORDER BY 3 DESC")
for r in cur.fetchall():
    print("  billtype=%s checked=%s -> %d" % (r.billtype, r.checked, r[2]))
conn.close()
