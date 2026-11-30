# -*- coding: utf-8 -*-
"""S1 试取：验证 商品编码+批号 关联命中率 + 20 行样例"""
import sys, pyodbc
sys.stdout.reconfigure(encoding='utf-8')
conn = pyodbc.connect("Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=MD2025;UID=sa;PWD=123;", timeout=20)
cur = conn.cursor()

CODE = "01010001"           # 肌钙蛋白I测试卡
HOSP = "00066"              # 陕西天泓众合医疗科技有限公司
YM = ("2026-10-01", "2026-11-01")

print("### 1) 该商品该医院 10月销售明细（逐批号）")
cur.execute("""
SELECT bi.BillCode, bi.BillDate, bi.BillType, bi.IFChecked, bi.RedWord, bi.draft,
       bt.FullName AS hosp, pt.UserCode, pt.FullName AS goods,
       sb.jobnumber, sb.Qty, sb.unit, sb.UnitRate, k.Name AS wh
FROM SaleBill sb
JOIN BillIndex bi ON sb.BillID = bi.BillID
JOIN ptype pt ON sb.PRec = pt.Rec
JOIN btype bt ON bi.BRec = bt.Rec
LEFT JOIN Stock k ON sb.KRec = k.Rec
WHERE pt.UserCode = ? AND bt.UserCode = ?
  AND bi.BillDate >= ? AND bi.BillDate < ?
  AND bi.BillType = 11 AND bi.draft = 0
ORDER BY bi.BillDate, sb.jobnumber""", [CODE, HOSP, YM[0], YM[1]])
sales = cur.fetchall()
for r in sales:
    print("  %s | %s | 类型%s 审核%s 红字%s | 批号%r | 数量%s %s | 仓库%s" %
          (r.BillCode, r.BillDate.strftime("%Y-%m-%d"), r.BillType, r.IFChecked, r.RedWord,
           r.jobnumber, r.Qty, r.unit, r.wh))

print("\n### 2) 该商品当前批次库存")
cur.execute("""
SELECT gs.JobNumber, gs.OutFactoryDate, gs.ValidityPeriod, gs.Qty, gs.TinyQty, gs.Price, gs.Total,
       gs.intime, k.Name AS wh, gs.StopUse, gs.ProviderId
FROM GoodsStocks gs
JOIN ptype pt ON gs.PRec = pt.Rec
LEFT JOIN Stock k ON gs.KRec = k.Rec
WHERE pt.UserCode = ?
ORDER BY gs.ValidityPeriod, gs.JobNumber""", [CODE])
stocks = cur.fetchall()
for r in stocks:
    print("  批号%-16s 生产%s 效期%s 库存%s 辅%s 单价%s 金额%s 入库%s 仓%s 停%s 供应商%s" %
          (r.JobNumber, r.OutFactoryDate, r.ValidityPeriod, r.Qty, r.TinyQty, r.Price, r.Total,
           r.intime, r.wh, r.StopUse, r.ProviderId))

# 关联命中率
sale_lots = {r.jobnumber.strip() if r.jobnumber else "" for r in sales}
stock_lots = {r.JobNumber.strip() if r.JobNumber else "" for r in stocks}
print("\n### 3) 关联命中率（商品编码+批号）")
print("  销售批号数: %d -> %s" % (len(sale_lots), ", ".join(sorted(sale_lots))))
print("  库存批号数: %d -> %s" % (len(stock_lots), ", ".join(sorted(stock_lots))))
hit = sale_lots & stock_lots
print("  命中(两边都有): %d 个 -> %s" % (len(hit), ", ".join(sorted(hit)) if hit else "无"))
print("  仅销售有(已售完批次): %s" % (", ".join(sorted(sale_lots - stock_lots)) or "无"))
print("  仅库存有(10月未售): %s" % (", ".join(sorted(stock_lots - sale_lots)) or "无"))
if sale_lots:
    print("  按批号命中率 = %.1f%%" % (100.0 * len(hit) / len(sale_lots)))

print("\n### 4) 关联后的批次级结果（左连库存）")
cur.execute("""
WITH s AS (
  SELECT sb.jobnumber AS lot, SUM(sb.Qty) AS sale_qty, COUNT(*) AS lines
  FROM SaleBill sb
  JOIN BillIndex bi ON sb.BillID = bi.BillID
  JOIN ptype pt ON sb.PRec = pt.Rec
  JOIN btype bt ON bi.BRec = bt.Rec
  WHERE pt.UserCode = ? AND bt.UserCode = ?
    AND bi.BillDate >= ? AND bi.BillDate < ?
    AND bi.BillType = 11 AND bi.draft = 0
  GROUP BY sb.jobnumber
), k AS (
  SELECT gs.JobNumber AS lot, SUM(gs.Qty) AS stock_qty,
         MIN(gs.ValidityPeriod) AS val, MIN(gs.OutFactoryDate) AS mfg
  FROM GoodsStocks gs JOIN ptype pt ON gs.PRec = pt.Rec
  WHERE pt.UserCode = ? GROUP BY gs.JobNumber
)
SELECT ISNULL(s.lot, k.lot) AS lot, s.sale_qty, s.lines, k.stock_qty, k.mfg, k.val,
       CASE WHEN s.lot IS NULL THEN '仅库存' WHEN k.lot IS NULL THEN '仅销售' ELSE '双向匹配' END AS rel
FROM s FULL OUTER JOIN k ON LTRIM(RTRIM(s.lot)) = LTRIM(RTRIM(k.lot))
ORDER BY rel, lot""", [CODE, HOSP, YM[0], YM[1], CODE])
for r in cur.fetchall():
    print("  批号%-16s 销售%-8s 行数%-4s 库存%-8s 生产%s 效期%s [%s]" %
          (r.lot, r.sale_qty, r.lines, r.stock_qty, r.mfg, r.val, r.rel))
conn.close()
