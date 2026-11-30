# -*- coding: utf-8 -*-
"""T6 单据类型字典 / 出入库流水表 / 停售批次 / 期初期末 / 勾稽可行性预检"""
import sys, os
import pyodbc

sys.stdout.reconfigure(encoding='utf-8')
BASE = 'Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;'
DB = 'MD2025'
OUT = os.path.join(os.path.dirname(__file__), 't6_out.txt')
f = open(OUT, 'w', encoding='utf-8')
def P(*a):
    s = ' '.join(str(x) for x in a)
    print(s); f.write(s + '\n')

conn = pyodbc.connect(BASE % DB, timeout=30)
cur = conn.cursor()

# ---------- E1 单据类型字典 ----------
P('=' * 78); P('E1 BillType 字典表（官方单据类型中文名）'); P('=' * 78)
cur.execute("SELECT billtype, billName, TableName, parid FROM BillType ORDER BY billtype")
used = {6, 9, 11, 14, 17, 34, 45, 91, 404, 406, 501, 502, 503, 511, 512}
P('  --- 本账套实际出现的 14 种类型 ---')
for r in cur.fetchall():
    if r[0] in used:
        P('   %-5s %-22s 明细表=%-18s parid=%s' % (r[0], r[1], r[2] or '-', r[3] or '-'))

P('')
P('  --- 全部 145 种类型（供核对口径）---')
cur.execute("SELECT billtype, billName, TableName FROM BillType ORDER BY billtype")
for r in cur.fetchall():
    P('   %-5s %-22s %s' % (r[0], r[1], r[2] or ''))

# ---------- E2 出入库流水表 InOutstocktable ----------
P(''); P('=' * 78); P('E2 InOutstocktable（出入库流水）结构与口径'); P('=' * 78)
cur.execute("SELECT c.name, t.name, c.max_length FROM sys.columns c JOIN sys.types t ON c.user_type_id=t.user_type_id WHERE c.object_id=OBJECT_ID('InOutstocktable') ORDER BY c.column_id")
P('  列:', ' | '.join('%s(%s)' % (r[0], r[1]) for r in cur.fetchall()))
cur.execute("SELECT COUNT(*), MIN(BillDate), MAX(BillDate) FROM InOutstocktable")
r = cur.fetchone()
P('  行数 %d  时间 %s ~ %s' % (r[0], r[1], r[2]))
cur.execute("""SELECT BillType, COUNT(*) 行数, SUM(Qty) 数量 FROM InOutstocktable
               GROUP BY BillType ORDER BY BillType""")
P('  按单据类型分布:')
for r in cur.fetchall():
    P('    BillType=%-5s 行%-6d 数量%-12s' % (r[0], r[1], r[2]))
# 是否有方向字段
cur.execute("""SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID('InOutstocktable')
               AND (c.name LIKE '%In%' OR c.name LIKE '%Out%' OR c.name LIKE '%Flag%' OR c.name LIKE '%Dir%')""")
P('  方向类字段:', ','.join(r[0] for r in cur.fetchall()))

# ---------- E3 停售 / 冻结批次 ----------
P(''); P('=' * 78); P('E3 停售批次（StopGoodsStocks / gspz_pstopsale）'); P('=' * 78)
for tb in ['StopGoodsStocks', 'gspz_pstopsale']:
    cur.execute("SELECT COUNT(*) FROM [%s]" % tb)
    n = cur.fetchone()[0]
    cur.execute("SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID(?) ORDER BY c.column_id", [tb])
    cc = [r[0] for r in cur.fetchall()]
    P('  %s: %d 行' % (tb, n))
    P('    列:', ','.join(cc[:20]))
    if n:
        cur.execute("SELECT TOP 8 * FROM [%s]" % tb)
        for row in cur.fetchall():
            P('    ', ' | '.join(str(x)[:30] for x in row))

# ---------- E4 期初 / 期末 ----------
P(''); P('=' * 78); P('E4 期初库存 IniGoodsStocks / 库存月表 GoodsStocksMonth'); P('=' * 78)
for tb in ['IniGoodsStocks', 'GoodsStocksMonth', 'ReplGoodsStocks']:
    cur.execute("SELECT COUNT(*) FROM [%s]" % tb)
    n = cur.fetchone()[0]
    cur.execute("SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID(?) ORDER BY c.column_id", [tb])
    cc = [r[0] for r in cur.fetchall()]
    P('  %-18s %d 行  列: %s' % (tb, n, ','.join(cc[:18])))
    if n:
        try:
            cur.execute("SELECT SUM(Qty) FROM [%s]" % tb)
            P('      ΣQty = %s' % cur.fetchone()[0])
        except Exception:
            pass

# ---------- E5 勾稽可行性预检 ----------
P(''); P('=' * 78); P('E5 三项勾稽等式 可行性预检（当前时点，仅验证可算性）'); P('=' * 78)

# 等式1: Σ批次库存 = 现存量
cur.execute("SELECT SUM(Qty) FROM GoodsStocks WHERE Qty<>0")
gs = cur.fetchone()[0] or 0
P('  ① Σ GoodsStocks.Qty (Qty<>0) = %.2f' % gs)
try:
    cur.execute("SELECT SUM(Qty) FROM vstock")
    P('     vstock 视图 ΣQty = %s' % (cur.fetchone()[0],))
except Exception as e:
    P('     vstock 读取失败: %s' % str(e)[:60])
# 与 ptype 库存字段比
cur.execute("""SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID('ptype')
               AND (c.name LIKE '%Stock%' OR c.name LIKE '%Qty%')""")
pq = [r[0] for r in cur.fetchall()]
P('     ptype 库存类字段: %s' % (','.join(pq) or '无'))

# 等式2: 期初 + 入 - 出 ± 调整 = 期末
cur.execute("SELECT SUM(Qty) FROM IniGoodsStocks")
ini = cur.fetchone()[0] or 0
P('  ② Σ IniGoodsStocks.Qty (期初) = %.2f' % ini)
cur.execute("""SELECT
  SUM(CASE WHEN BillType IN (34) THEN Qty ELSE 0 END) 入库,
  SUM(CASE WHEN BillType IN (11,45,6,501,502,511,512,17) THEN Qty ELSE 0 END) 出库类
  FROM InOutstocktable""")
r = cur.fetchone()
P('     InOutstocktable 累计: 入库类 %s / 出库类 %s' % (r[0], r[1]))
P('     → 期初+入−出 = %.2f，与当前 ΣQty %.2f 的差 = %.2f'
  % (ini + (r[0] or 0) - (r[1] or 0), gs, gs - (ini + (r[0] or 0) - (r[1] or 0))))

# 等式3: Σ批次销量 ≤ 期间出库总量
cur.execute("""SELECT SUM(sb.Qty) FROM SaleBill sb JOIN BillIndex bi ON sb.BillID=bi.BillID
               WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0
                 AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01'""")
s1 = cur.fetchone()[0] or 0
cur.execute("""SELECT SUM(Qty) FROM InOutstocktable WHERE BillType=11
               AND BillDate>='2026-10-01' AND BillDate<'2026-11-01'""")
s2 = cur.fetchone()[0] or 0
P('  ③ 2026-10 销售明细 ΣQty = %.2f ；出入库流水(BillType=11) ΣQty = %.2f ；差 %.2f' % (s1, s2, s1 - s2))

# ---------- E6 负库存 ----------
P(''); P('=' * 78); P('E6 负库存检查（sysdata.AllowNegativeStock=0 但需核实实际）'); P('=' * 78)
cur.execute("SELECT COUNT(*), SUM(Qty) FROM GoodsStocks WHERE Qty<0")
r = cur.fetchone()
P('  负库存批次 %d 个，合计 %.2f' % (r[0], r[1] or 0))
cur.execute("""SELECT TOP 10 pt.UserCode, pt.FullName, gs.JobNumber, gs.Qty, gs.ValidityPeriod
               FROM GoodsStocks gs JOIN ptype pt ON gs.PRec=pt.Rec WHERE gs.Qty<0 ORDER BY gs.Qty""")
for r in cur.fetchall():
    P('    %-11s %-24s 批号%-12s 库存%-8s 效期%s' % (r[0], str(r[1])[:22], r[2], r[3], str(r[4])[:10]))

conn.close(); f.close()
print('\n>>> 输出已写入', OUT)
