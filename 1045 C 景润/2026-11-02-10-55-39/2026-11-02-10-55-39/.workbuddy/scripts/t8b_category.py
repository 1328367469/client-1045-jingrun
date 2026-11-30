# -*- coding: utf-8 -*-
"""T8b 分类口径排查（修正版）"""
import sys, os
import pyodbc

sys.stdout.reconfigure(encoding='utf-8')
BASE = 'Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;'
DB = 'MD2025'
OUT = os.path.join(os.path.dirname(__file__), 't8_out.txt')
f = open(OUT, 'w', encoding='utf-8')
def P(*a):
    s = ' '.join(str(x) for x in a)
    print(s); f.write(s + '\n')

conn = pyodbc.connect(BASE % DB, timeout=30)
cur = conn.cursor()
SALE_FROM = ("FROM SaleBill sb JOIN BillIndex bi ON sb.BillID=bi.BillID JOIN ptype pt ON sb.PRec=pt.Rec "
             "WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0 "
             "AND pt.deleted=0 AND pt.sonnum=0 ")

P('=' * 78); P('G1 ptype 结构：分类节点 vs 商品节点'); P('=' * 78)
cur.execute("SELECT COUNT(*) FROM ptype WHERE deleted=0 AND sonnum>0")
P('  分类节点（sonnum>0，未删除）: %d' % cur.fetchone()[0])
cur.execute("SELECT COUNT(*) FROM ptype WHERE deleted=0 AND sonnum=0")
P('  商品节点（sonnum=0，未删除）: %d' % cur.fetchone()[0])
cur.execute("SELECT COUNT(*) FROM ptype WHERE deleted=0 AND sonnum=0 AND ParId='00000'")
P('  其中直接挂在根节点 00000（无分类归属）: %d' % cur.fetchone()[0])

P(''); P('=' * 78); P('G2 真正的分类节点（sonnum>0）× 商品数 × 2026-10 销量'); P('=' * 78)
cur.execute("SELECT typeId, FullName, leveal, sonnum FROM ptype WHERE deleted=0 AND sonnum>0 ORDER BY leveal, typeId")
cats = cur.fetchall()
P(' %-16s %-34s %-4s %-8s %-12s' % ('分类ID', '分类名称', '层级', '商品数', '十月销量'))
for tid, nm, lv, sn in cats:
    cur.execute("SELECT COUNT(*) FROM ptype WHERE deleted=0 AND sonnum=0 AND (ParId=? OR ParId LIKE ?)", [tid, tid + '%'])
    pc = cur.fetchone()[0]
    cur.execute("SELECT ISNULL(SUM(sb.Qty),0) " + SALE_FROM + "AND bi.BillDate>='2026-10-01' AND bi.BillDate<'2026-11-01' AND (pt.ParId=? OR pt.ParId LIKE ?)",
                [tid, tid + '%'])
    q = float(cur.fetchone()[0] or 0)
    P(' %-16s %-34s %-4s %-8d %-12.0f' % (tid, str(nm)[:32], lv, pc, q))

P(''); P('=' * 78); P('G3 四种口径 9/10 月销量对照（关键结论）'); P('=' * 78)
conds = [
    ('A 全部分类（不限）', '1=1'),
    ('B 耗材三节点 00007/8/12', "(pt.ParId LIKE '00007%' OR pt.ParId LIKE '00008%' OR pt.ParId LIKE '00012%')"),
    ('C 根节点 00000（无分类）', "pt.ParId='00000'"),
    ('D 耗材三节点 + 根节点', "(pt.ParId LIKE '00007%' OR pt.ParId LIKE '00008%' OR pt.ParId LIKE '00012%' OR pt.ParId='00000')"),
]
P(' %-30s %-24s %-24s' % ('口径', '2026-09', '2026-10'))
res = {}
for lbl, cond in conds:
    cur.execute("SELECT CONVERT(varchar(7),bi.BillDate,120) m, SUM(sb.Qty) q, COUNT(*) n " + SALE_FROM +
                " AND bi.BillDate>='2026-09-01' AND bi.BillDate<'2026-11-01' AND " + cond + " GROUP BY CONVERT(varchar(7),bi.BillDate,120)")
    d = {r[0]: (float(r[1] or 0), r[2]) for r in cur.fetchall()}
    a = d.get('2026-09', (0, 0)); b = d.get('2026-10', (0, 0))
    res[lbl] = (a, b)
    P(' %-30s %-24s %-24s' % (lbl, '%.0f 件 / %d 行' % a, '%.0f 件 / %d 行' % b))
ta = res['A 全部分类（不限）'][1][0]
tb = res['B 耗材三节点 00007/8/12'][1][0]
P('')
P('  → 10 月全量 %.0f 件，其中耗材三节点仅 %.0f 件（占 %.1f%%）；' % (ta, tb, 100.0 * tb / max(ta, 1)))
P('    差 %.0f 件主要来自根节点下的商品（占 %.1f%%）'
  % (ta - tb, 100.0 * res['C 根节点 00000（无分类）'][1][0] / max(ta, 1)))

P(''); P('=' * 78); P('G4 根节点下的商品（无分类归属）9/10 月销量，按 10 月降序'); P('=' * 78)
cur.execute("""
SELECT pt.UserCode, pt.FullName, pt.Unit1,
  ISNULL(SUM(CASE WHEN CONVERT(varchar(7),bi.BillDate,120)='2026-09' THEN sb.Qty END),0) 九月,
  ISNULL(SUM(CASE WHEN CONVERT(varchar(7),bi.BillDate,120)='2026-10' THEN sb.Qty END),0) 十月
FROM ptype pt
LEFT JOIN SaleBill sb ON sb.PRec=pt.Rec
LEFT JOIN BillIndex bi ON sb.BillID=bi.BillID AND bi.BillType=11 AND bi.IFChecked=1
     AND bi.RedWord=0 AND bi.draft=0 AND bi.BillDate>='2026-09-01' AND bi.BillDate<'2026-11-01'
WHERE pt.deleted=0 AND pt.sonnum=0 AND pt.ParId='00000'
GROUP BY pt.UserCode, pt.FullName, pt.Unit1
HAVING ISNULL(SUM(CASE WHEN bi.BillDate IS NOT NULL THEN sb.Qty END),0) <> 0
ORDER BY 5 DESC""")
P(' %-12s %-36s %-4s %10s %10s' % ('编码', '名称', '单位', '九月', '十月'))
for r in cur.fetchall():
    P(' %-12s %-36s %-4s %10.0f %10.0f' % (r[0], str(r[1])[:34], r[2], float(r[3] or 0), float(r[4] or 0)))

P(''); P('=' * 78); P('G5 耗材三节点下的商品与「同名但归档在别处」的重复档案'); P('=' * 78)
cur.execute("""
SELECT a.UserCode, a.FullName, a.ParId 原分类, b.UserCode 另一编码, b.ParId 另一分类, b.deleted 另一是否删除
FROM ptype a JOIN ptype b ON LTRIM(RTRIM(a.FullName))=LTRIM(RTRIM(b.FullName)) AND a.Rec<>b.Rec
WHERE a.deleted=0 AND a.sonnum=0
  AND (a.ParId LIKE '00007%' OR a.ParId LIKE '00008%' OR a.ParId LIKE '00012%')
ORDER BY a.UserCode""")
rows = cur.fetchall()
P('  同名但不同编码的记录 %d 条:' % len(rows))
for r in rows:
    P('    %-12s %-30s 分类%-12s ⟷ %-12s 分类%-10s deleted=%s' % (r[0], str(r[1])[:28], r[2], r[3], r[4], r[5]))

conn.close(); f.close()
print('\n>>> 输出已写入', OUT)
