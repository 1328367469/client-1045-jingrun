# -*- coding: utf-8 -*-
"""T3 枚举确认 + 销售批次中间表查找 + 批号非空命中率"""
import sys, os, re
import pyodbc

sys.stdout.reconfigure(encoding='utf-8')
BASE = 'Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;'
DB = 'MD2025'
OUT = os.path.join(os.path.dirname(__file__), 't3_out.txt')
f = open(OUT, 'w', encoding='utf-8')
def P(*a):
    s = ' '.join(str(x) for x in a)
    print(s); f.write(s + '\n')

conn = pyodbc.connect(BASE % DB, timeout=30)
cur = conn.cursor()

# ---------- C1 单据类型全枚举 ----------
P('=' * 78); P('C1 单据类型全枚举（BillIndex.BillType）+ 单号前缀 + 时间跨度'); P('=' * 78)
cur.execute("""
SELECT bi.BillType, COUNT(*) 单数, MIN(bi.BillDate) 最早, MAX(bi.BillDate) 最晚,
       SUM(CASE WHEN bi.draft=1 THEN 1 ELSE 0 END) 草稿,
       SUM(CASE WHEN bi.IFChecked=1 THEN 1 ELSE 0 END) 已审,
       SUM(CASE WHEN bi.RedWord=1 THEN 1 ELSE 0 END) 红冲
FROM BillIndex bi GROUP BY bi.BillType ORDER BY bi.BillType""")
rows = cur.fetchall()
P('%-6s %-8s %-12s %-12s %-8s %-8s %-8s %s' % ('类型', '单数', '最早', '最晚', '草稿', '已审', '红冲', '单号样例'))
for r in rows:
    cur.execute("SELECT TOP 2 BillCode FROM BillIndex WHERE BillType=? ORDER BY BillDate DESC", [r[0]])
    sample = ','.join(x[0] for x in cur.fetchall())
    P('%-6s %-8d %-12s %-12s %-8d %-8d %-8d %s'
      % (r[0], r[1], str(r[2])[:10], str(r[3])[:10], r[4], r[5], r[6], sample))

# ---------- C2 单据状态字段枚举 ----------
P(''); P('=' * 78); P('C2 单据状态字段枚举'); P('=' * 78)
for col in ['IFChecked', 'RedWord', 'draft', 'BillOver', 'checked', 'BillState', 'State']:
    try:
        cur.execute("SELECT [%s], COUNT(*) FROM BillIndex GROUP BY [%s] ORDER BY 1" % (col, col))
        vals = cur.fetchall()
        P('  BillIndex.%-12s -> %s' % (col, '; '.join('%s:%d' % (v[0], v[1]) for v in vals[:8])))
    except Exception:
        pass
for col in ['BillOver', 'checked', 'State', 'Lock']:
    try:
        cur.execute("SELECT [%s], COUNT(*) FROM OrderIndex GROUP BY [%s] ORDER BY 1" % (col, col))
        vals = cur.fetchall()
        P('  OrderIndex.%-11s -> %s' % (col, '; '.join('%s:%d' % (v[0], v[1]) for v in vals[:8])))
    except Exception:
        pass

# ---------- C3 仓库 / 货主 ----------
P(''); P('=' * 78); P('C3 仓库(Stock) 与 货主 枚举'); P('=' * 78)
cur.execute("SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID('Stock') ORDER BY c.column_id")
scols = [r[0] for r in cur.fetchall()]
P('  Stock 列:', ','.join(scols))
cur.execute("SELECT * FROM Stock ORDER BY Rec")
for row in cur.fetchall():
    P('   ', ' | '.join(str(x)[:24] for x in row))
P('')
P('  --- GoodsStocks 中 KRec 实际分布（有库存的仓库）---')
cur.execute("""SELECT gs.KRec, COUNT(*) 批次数, SUM(gs.Qty) 数量
               FROM GoodsStocks gs WHERE gs.Qty<>0 GROUP BY gs.KRec ORDER BY 3 DESC""")
for r in cur.fetchall():
    P('    KRec=%-6s 批次%-5d 数量%-10s' % (r[0], r[1], r[2]))

# 货主字段探测
for tb in ['GoodsStocks', 'SaleBill', 'BillIndex']:
    cur.execute("""SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID(?)
                   AND (c.name LIKE '%owner%' OR c.name LIKE '%Owner%' OR c.name LIKE '%货主%'
                     OR c.name LIKE '%consign%' OR c.name LIKE '%Entrust%')""", [tb])
    r = [x[0] for x in cur.fetchall()]
    P('  %-12s 货主类字段: %s' % (tb, ','.join(r) or '无'))

# ---------- C4 计量单位 ----------
P(''); P('=' * 78); P('C4 计量单位枚举'); P('=' * 78)
cur.execute("""SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID('ptype')
               AND (c.name LIKE '%Unit%' OR c.name LIKE '%unit%') ORDER BY c.column_id""")
ucols = [r[0] for r in cur.fetchall()]
P('  ptype 单位类列:', ','.join(ucols))
for c in ucols:
    try:
        cur.execute("""SELECT [%s], COUNT(*) FROM ptype WHERE deleted=0 AND sonnum=0
                       AND (ParId LIKE '00007%%' OR ParId LIKE '00008%%' OR ParId LIKE '00012%%')
                       GROUP BY [%s] ORDER BY 2 DESC""" % (c, c))
        vals = cur.fetchall()
        if vals:
            P('    %-16s -> %s' % (c, '; '.join('%s:%d' % (v[0], v[1]) for v in vals[:10])))
    except Exception:
        pass
P('  --- SaleBill.unit 实际取值（2026-10）---')
cur.execute("""SELECT sb.unit, COUNT(*), SUM(sb.Qty) FROM SaleBill sb
               JOIN BillIndex bi ON sb.BillID=bi.BillID
               WHERE bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01'
               GROUP BY sb.unit ORDER BY 2 DESC""")
for r in cur.fetchall():
    P('    unit=%-10s 行%-6d 数量%-10s' % (r[0], r[1], r[2]))

# ---------- C5 批次状态 ----------
P(''); P('=' * 78); P('C5 批次状态字段枚举（GoodsStocks）'); P('=' * 78)
cur.execute("SELECT c.name, t.name FROM sys.columns c JOIN sys.types t ON c.user_type_id=t.user_type_id WHERE c.object_id=OBJECT_ID('GoodsStocks') ORDER BY c.column_id")
gcols = cur.fetchall()
P('  GoodsStocks 全部列:')
P('   ', ','.join(c[0] for c in gcols))
for c, ty in gcols:
    if re.search(r'Stop|State|Status|Freeze|Lock|Locked|Hold|Qty|valid|Del', c):
        try:
            cur.execute("SELECT [%s], COUNT(*) FROM GoodsStocks GROUP BY [%s] ORDER BY 2 DESC" % (c, c))
            vals = cur.fetchall()
            if len(vals) <= 15:
                P('    %-18s -> %s' % (c, '; '.join('%s:%d' % (v[0], v[1]) for v in vals)))
            else:
                P('    %-18s -> %d 个不同值 (示例 %s)' % (c, len(vals), ', '.join(str(v[0]) for v in vals[:5])))
        except Exception:
            pass

# ---------- C6 销售明细批次中间表查找 ----------
P(''); P('=' * 78); P('C6 「销售明细批次」类中间关联表查找'); P('=' * 78)
cur.execute("""SELECT DISTINCT t.name
               FROM sys.tables t JOIN sys.columns c ON t.object_id=c.object_id
               WHERE c.name LIKE '%batch%' OR c.name LIKE '%Batch%' OR c.name LIKE '%lot%'
                  OR c.name LIKE '%Lot%' OR c.name LIKE '%jobnumber%' OR c.name LIKE '%JobNumber%'
                  OR c.name LIKE '%批号%'
               ORDER BY t.name""")
bt = [r[0] for r in cur.fetchall()]
P('  含批号类字段的表共 %d 个:' % len(bt))
for n in bt:
    cur.execute("SELECT COUNT(*) FROM sys.partitions WHERE object_id=OBJECT_ID(?) AND index_id IN (0,1)", [n])
    cur.execute("""SELECT ISNULL(SUM(p.rows),0) FROM sys.partitions p
                   WHERE p.object_id=OBJECT_ID(?) AND p.index_id IN (0,1)""", [n])
    rw = cur.fetchone()[0]
    cur.execute("""SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID(?)
                   AND (c.name LIKE '%batch%' OR c.name LIKE '%lot%' OR c.name LIKE '%jobnumber%' OR c.name LIKE '%批号%')""", [n])
    bc = [x[0] for x in cur.fetchall()]
    P('    %-30s 行数 %-8d 批号列: %s' % (n, int(rw), ','.join(bc)))

P('')
P('  --- SaleBill 是否存在子表（按 BillID+行号 关联的批次表）---')
for t in ['SaleBillBatch', 'SaleBillSN', 'BillBatch', 'SaleBatch', 'BillDetailBatch']:
    cur.execute("SELECT OBJECT_ID(?)", [t])
    P('    %-18s %s' % (t, '存在' if cur.fetchone()[0] else '不存在'))

# ---------- C7 批号非空命中率 ----------
P(''); P('=' * 78); P('C7 批号非空率 / 批号命中率（2026-10 销售）'); P('=' * 78)
cur.execute("""
SELECT COUNT(*) 总行, SUM(CASE WHEN LTRIM(RTRIM(ISNULL(sb.jobnumber,'')))<>'' THEN 1 ELSE 0 END) 批号非空,
       COUNT(DISTINCT pt.UserCode) 商品数, COUNT(DISTINCT b.UserCode) 医院数
FROM SaleBill sb
JOIN BillIndex bi ON sb.BillID=bi.BillID
JOIN ptype pt ON sb.PRec=pt.Rec
JOIN btype b ON bi.BRec=b.Rec
WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0
  AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01'""")
r = cur.fetchone()
P('  总行 %d，批号非空 %d，非空率 %.2f%%；商品 %d 个，医院 %d 家'
  % (r[0], r[1], 100.0 * r[1] / max(r[0], 1), r[2], r[3]))

for period, s, e in [('2026-10', '2026-10-01', '2026-11-01'),
                     ('2026-07~09', '2026-07-01', '2026-10-01'),
                     ('近12月', '2025-11-01', '2026-11-01')]:
    cur.execute("""
    SELECT COUNT(*) n, SUM(CASE WHEN LTRIM(RTRIM(ISNULL(sb.jobnumber,'')))<>'' THEN 1 ELSE 0 END) nn
    FROM SaleBill sb JOIN BillIndex bi ON sb.BillID=bi.BillID
    WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0
      AND bi.BillDate>=? AND bi.BillDate<?""", [s, e])
    x = cur.fetchone()
    P('  %-12s 行%-6d 批号非空率 %.2f%%' % (period, x[0], 100.0 * (x[1] or 0) / max(x[0], 1)))

# 批次级命中率：销售批号能否在批次库存表中找到
P('')
P('  --- 批次级匹配率（2026-10 销售批号 ∩ 当前批次库存）---')
cur.execute("""
WITH s AS (
  SELECT pt.UserCode 编码, LTRIM(RTRIM(sb.jobnumber)) 批号, SUM(sb.Qty) 销量
  FROM SaleBill sb JOIN BillIndex bi ON sb.BillID=bi.BillID JOIN ptype pt ON sb.PRec=pt.Rec
  WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0
    AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01'
    AND LTRIM(RTRIM(ISNULL(sb.jobnumber,'')))<>''
  GROUP BY pt.UserCode, LTRIM(RTRIM(sb.jobnumber))
), k AS (
  SELECT pt.UserCode 编码, LTRIM(RTRIM(gs.JobNumber)) 批号, SUM(gs.Qty) 库存
  FROM GoodsStocks gs JOIN ptype pt ON gs.PRec=pt.Rec
  WHERE gs.Qty<>0 AND LTRIM(RTRIM(ISNULL(gs.JobNumber,'')))<>''
  GROUP BY pt.UserCode, LTRIM(RTRIM(gs.JobNumber))
)
SELECT COUNT(*) 销售批次数,
       SUM(CASE WHEN k.批号 IS NOT NULL THEN 1 ELSE 0 END) 命中,
       SUM(CASE WHEN k.批号 IS NULL THEN 1 ELSE 0 END) 未命中
FROM s LEFT JOIN k ON s.编码=k.编码 AND s.批号=k.批号""")
x = cur.fetchone()
P('  销售批次组合 %d，可匹配当前库存 %d，未匹配 %d，命中率 %.2f%%'
  % (x[0], x[1], x[2], 100.0 * x[1] / max(x[0], 1)))

conn.close(); f.close()
print('\n>>> 输出已写入', OUT)
