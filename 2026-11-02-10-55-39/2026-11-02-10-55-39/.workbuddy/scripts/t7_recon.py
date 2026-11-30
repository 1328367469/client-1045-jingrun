# -*- coding: utf-8 -*-
"""T7 勾稽验证 + 覆盖率 + 逐月流水（为《数据完整率报告》做可行性验证）"""
import sys, os, json
import pyodbc

sys.stdout.reconfigure(encoding='utf-8')
BASE = 'Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;'
DB = 'MD2025'
OUT = os.path.join(os.path.dirname(__file__), 't7_out.txt')
f = open(OUT, 'w', encoding='utf-8')
def P(*a):
    s = ' '.join(str(x) for x in a)
    print(s); f.write(s + '\n')

conn = pyodbc.connect(BASE % DB, timeout=30)
cur = conn.cursor()
CATE = "(pt.ParId LIKE '00007%' OR pt.ParId LIKE '00008%' OR pt.ParId LIKE '00012%')"

# ---------- F1 期末 = 期初 + Σ流水 ----------
P('=' * 78); P('F1 勾稽等式② 验证：期初 + Σ出入库流水 = 期末批次库存'); P('=' * 78)
cur.execute("SELECT SUM(Qty) FROM IniGoodsStocks")
ini = float(cur.fetchone()[0] or 0)
cur.execute("SELECT SUM(Qty) FROM InOutstocktable")
flow = float(cur.fetchone()[0] or 0)
cur.execute("SELECT SUM(Qty) FROM GoodsStocks")
end = float(cur.fetchone()[0] or 0)
P('  期初合计      = %14.2f' % ini)
P('  Σ流水(带符号) = %14.2f' % flow)
P('  期初+流水     = %14.2f' % (ini + flow))
P('  期末批次库存  = %14.2f' % end)
P('  差异          = %14.4f  →  %s' % (end - ini - flow, '✅ 完全一致' if abs(end - ini - flow) < 0.01 else '❌ 不平'))

P('')
P('  --- 仅耗材口径的同样验证 ---')
cur.execute("""SELECT SUM(i.Qty) FROM IniGoodsStocks i JOIN ptype pt ON i.PRec=pt.Rec
               WHERE pt.deleted=0 AND %s""" % CATE)
i2 = float(cur.fetchone()[0] or 0)
cur.execute("""SELECT SUM(o.Qty) FROM InOutstocktable o JOIN ptype pt ON o.PRec=pt.Rec
               WHERE pt.deleted=0 AND %s""" % CATE)
f2 = float(cur.fetchone()[0] or 0)
cur.execute("""SELECT SUM(g.Qty) FROM GoodsStocks g JOIN ptype pt ON g.PRec=pt.Rec
               WHERE pt.deleted=0 AND %s""" % CATE)
e2 = float(cur.fetchone()[0] or 0)
P('  耗材: 期初 %.2f + 流水 %.2f = %.2f ；期末 %.2f ；差 %.4f'
  % (i2, f2, i2 + f2, e2, e2 - i2 - f2))

# ---------- F2 逐月流水 ----------
P(''); P('=' * 78); P('F2 逐月出入库流水（耗材，按年月 × 单据类型）'); P('=' * 78)
cur.execute("""
SELECT CONVERT(varchar(7), o.BillDate, 120) 月份, o.BillType,
       COUNT(*) 行数, SUM(o.Qty) 数量
FROM InOutstocktable o JOIN ptype pt ON o.PRec=pt.Rec
WHERE pt.deleted=0 AND {c}
GROUP BY CONVERT(varchar(7), o.BillDate, 120), o.BillType
ORDER BY 1, 2""".format(c=CATE))
rows = cur.fetchall()
months = sorted(set(r[0] for r in rows))
P('  月份        类型6(采退)  9(报损)   11(销售)      14(报溢)  17(调拨)  34(采购)     45(销退)   501/502借出入  503借转销  511/512借入')
for m in months:
    d = {}
    for r in rows:
        if r[0] == m:
            d[r[1]] = (r[2], float(r[3] or 0))
    def g(t):
        v = d.get(t, (0, 0.0))
        return '%s/%s' % (v[0], round(v[1], 1))
    P('  %-10s %-12s %-9s %-12s %-9s %-8s %-12s %-9s %-13s %-10s %s'
      % (m, g(6)[:12], g(9)[:9], g(11)[:12], g(14)[:9], g(17)[:8], g(34)[:12], g(45)[:9],
         (g(501) + ' ' + g(502))[:13], g(503)[:10], g(511)))

# ---------- F3 覆盖率 ----------
P(''); P('=' * 78); P('F3 覆盖率（2026-10 销售，耗材口径）'); P('=' * 78)
cur.execute("""
SELECT COUNT(*) 行数,
       SUM(CASE WHEN LTRIM(RTRIM(ISNULL(sb.jobnumber,'')))<>'' THEN 1 ELSE 0 END) 批号非空,
       COUNT(DISTINCT pt.UserCode) 商品数,
       COUNT(DISTINCT bt.UserCode) 医院数,
       SUM(sb.Qty) 数量, SUM(ISNULL(sb.TaxTotal,0)) 金额
FROM SaleBill sb
JOIN BillIndex bi ON sb.BillID=bi.BillID
JOIN ptype pt ON sb.PRec=pt.Rec
JOIN btype bt ON bi.BRec=bt.Rec
WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0
  AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01'
  AND pt.deleted=0 AND %s""" % CATE)
r = cur.fetchone()
P('  行数 %d，批号非空 %d（%.2f%%），商品 %d，医院 %d，数量 %.0f，含税金额 %.2f'
  % (r[0], r[1], 100.0 * r[1] / max(r[0], 1), r[2], r[3], float(r[4] or 0), float(r[5] or 0)))

# 全量对照（不限耗材）
cur.execute("""
SELECT COUNT(*) 行数, COUNT(DISTINCT pt.UserCode) 商品数, COUNT(DISTINCT bt.UserCode) 医院数
FROM SaleBill sb JOIN BillIndex bi ON sb.BillID=bi.BillID
JOIN ptype pt ON sb.PRec=pt.Rec JOIN btype bt ON bi.BRec=bt.Rec
WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0
  AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01'""")
r2 = cur.fetchone()
P('  全量（含非耗材）: 行数 %d，商品 %d，医院 %d → 耗材覆盖率 行 %.1f%% / 商品 %.1f%%'
  % (r2[0], r2[1], r2[2], 100.0 * r[0] / max(r2[0], 1), 100.0 * r[2] / max(r2[1], 1)))

# ---------- F4 批号命中率（商品级 vs 批次级）----------
P(''); P('=' * 78); P('F4 批号命中率：商品级 / 批次级'); P('=' * 78)
cur.execute("""
WITH s AS (
  SELECT pt.UserCode 编码, LTRIM(RTRIM(sb.jobnumber)) 批号, SUM(sb.Qty) 销量
  FROM SaleBill sb JOIN BillIndex bi ON sb.BillID=bi.BillID JOIN ptype pt ON sb.PRec=pt.Rec
  WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0
    AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01'
    AND pt.deleted=0 AND {c}
    AND LTRIM(RTRIM(ISNULL(sb.jobnumber,'')))<>''
  GROUP BY pt.UserCode, LTRIM(RTRIM(sb.jobnumber))
), k AS (
  SELECT pt.UserCode 编码, LTRIM(RTRIM(gs.JobNumber)) 批号, SUM(gs.Qty) 库存
  FROM GoodsStocks gs JOIN ptype pt ON gs.PRec=pt.Rec
  WHERE pt.deleted=0 AND {c} AND LTRIM(RTRIM(ISNULL(gs.JobNumber,'')))<>''
  GROUP BY pt.UserCode, LTRIM(RTRIM(gs.JobNumber))
)
SELECT COUNT(*) 销售批次, SUM(CASE WHEN k.批号 IS NOT NULL THEN 1 ELSE 0 END) 库存中可命中,
       COUNT(DISTINCT s.编码) 商品数,
       COUNT(DISTINCT CASE WHEN k.批号 IS NOT NULL THEN s.编码 END) 有命中商品数,
       SUM(s.销量) 总销量, SUM(CASE WHEN k.批号 IS NOT NULL THEN s.销量 ELSE 0 END) 命中批号销量
FROM s LEFT JOIN k ON s.编码=k.编码 AND s.批号=k.批号""".format(c=CATE))
r = cur.fetchone()
P('  销售批次组合 %d，当前库存可命中 %d → 批次级命中率 %.2f%%'
  % (r[0], r[1], 100.0 * r[1] / max(r[0], 1)))
P('  商品数 %d，其中至少一批可命中 %d → 商品级覆盖率 %.2f%%'
  % (r[2], r[3], 100.0 * r[3] / max(r[2], 1)))
P('  销量口径：总 %s，命中批号对应销量 %s（%.2f%%）'
  % (r[4], r[5], 100.0 * float(r[5] or 0) / max(float(r[4] or 1), 1)))

# ---------- F5 未命中原因拆解 ----------
P(''); P('=' * 78); P('F5 批次未命中的原因拆解（是否已售罄）'); P('=' * 78)
cur.execute("""
WITH s AS (
  SELECT pt.UserCode 编码, LTRIM(RTRIM(sb.jobnumber)) 批号, SUM(sb.Qty) 销量, MAX(bi.BillDate) 末销
  FROM SaleBill sb JOIN BillIndex bi ON sb.BillID=bi.BillID JOIN ptype pt ON sb.PRec=pt.Rec
  WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0
    AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01'
    AND pt.deleted=0 AND {c} AND LTRIM(RTRIM(ISNULL(sb.jobnumber,'')))<>''
  GROUP BY pt.UserCode, LTRIM(RTRIM(sb.jobnumber))
), k AS (
  SELECT pt.UserCode 编码, LTRIM(RTRIM(gs.JobNumber)) 批号, SUM(gs.Qty) 库存
  FROM GoodsStocks gs JOIN ptype pt ON gs.PRec=pt.Rec
  WHERE pt.deleted=0 AND {c} AND LTRIM(RTRIM(ISNULL(gs.JobNumber,'')))<>''
  GROUP BY pt.UserCode, LTRIM(RTRIM(gs.JobNumber))
)
SELECT COUNT(*) 未命中批次数, SUM(s.销量) 销量
FROM s LEFT JOIN k ON s.编码=k.编码 AND s.批号=k.批号 WHERE k.批号 IS NULL""".format(c=CATE))
r = cur.fetchone()
P('  未命中批次 %d 个，涉及销量 %s' % (r[0], r[1]))

# 这些商品现在还有没有其他批次库存（说明是售罄还是档案问题）
cur.execute("""
WITH s AS (
  SELECT pt.UserCode 编码, LTRIM(RTRIM(sb.jobnumber)) 批号
  FROM SaleBill sb JOIN BillIndex bi ON sb.BillID=bi.BillID JOIN ptype pt ON sb.PRec=pt.Rec
  WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0
    AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01'
    AND pt.deleted=0 AND {c} AND LTRIM(RTRIM(ISNULL(sb.jobnumber,'')))<>''
  GROUP BY pt.UserCode, LTRIM(RTRIM(sb.jobnumber))
), k AS (
  SELECT pt.UserCode 编码, LTRIM(RTRIM(gs.JobNumber)) 批号, SUM(gs.Qty) 库存
  FROM GoodsStocks gs JOIN ptype pt ON gs.PRec=pt.Rec
  WHERE pt.deleted=0 AND {c} AND LTRIM(RTRIM(ISNULL(gs.JobNumber,'')))<>''
  GROUP BY pt.UserCode, LTRIM(RTRIM(gs.JobNumber))
), u AS (SELECT s.编码, s.批号 FROM s LEFT JOIN k ON s.编码=k.编码 AND s.批号=k.批号 WHERE k.批号 IS NULL)
SELECT (SELECT COUNT(DISTINCT 编码) FROM u) 未命中商品数,
       (SELECT COUNT(DISTINCT u.编码) FROM u WHERE EXISTS (SELECT 1 FROM GoodsStocks g JOIN ptype p2 ON g.PRec=p2.Rec WHERE p2.UserCode=u.编码 AND g.Qty>0)) 该商品仍有库存数
""".format(c=CATE))
r = cur.fetchone()
P('  未命中涉及商品 %d 个，其中该商品当前仍有其他批次库存 %d 个 → 这部分属「批次已售罄」，非关联失败'
  % (r[0], r[1]))

# ---------- F6 期初与月表 ----------
P(''); P('=' * 78); P('F6 期初库存 / 库存月表'); P('=' * 78)
cur.execute("SELECT DISTINCT Period FROM GoodsStocksMonth ORDER BY Period")
P('  GoodsStocksMonth 期间: %s' % ', '.join(str(r[0])[:19] for r in cur.fetchall()))
cur.execute("SELECT MIN(intime), MAX(intime), COUNT(*) FROM GoodsStocks")
_a, _b, _c = cur.fetchone()
P('  GoodsStocks.intime 范围: %s ~ %s（共 %s 批）' % (str(_a)[:19], str(_b)[:19], _c))

# ---------- F7 医院维（2026-10） ----------
P(''); P('=' * 78); P('F7 2026-10 医院维（耗材，已审核非红冲销售）'); P('=' * 78)
cur.execute("""
SELECT bt.UserCode, bt.FullName, COUNT(*) 行, SUM(sb.Qty) 数量, SUM(ISNULL(sb.TaxTotal,0)) 金额
FROM SaleBill sb JOIN BillIndex bi ON sb.BillID=bi.BillID
JOIN ptype pt ON sb.PRec=pt.Rec JOIN btype bt ON bi.BRec=bt.Rec
WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0
  AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01' AND pt.deleted=0 AND %s
GROUP BY bt.UserCode, bt.FullName ORDER BY 4 DESC""" % CATE)
for r in cur.fetchall():
    P('   %-8s %-34s 行%-4d 数量%-10.0f 金额%12.2f' % (r[0], str(r[1])[:32], r[2], float(r[3] or 0), float(r[4] or 0)))

conn.close(); f.close()
print('\n>>> 输出已写入', OUT)
