# -*- coding: utf-8 -*-
"""T8 商品分类口径排查：分类树 × 销量，识别「耗材」分类是否覆盖销量主体"""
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

SALE = """
FROM SaleBill sb JOIN BillIndex bi ON sb.BillID=bi.BillID JOIN ptype pt ON sb.PRec=pt.Rec
WHERE bi.BillType=11 AND bi.IFChecked=1 AND bi.RedWord=0 AND bi.draft=0
  AND bi.BillDate>=? AND bi.BillDate<? AND pt.deleted=0 AND pt.sonnum=0
"""

P('=' * 78); P('G1 一级分类节点 × 商品数 × 2026-10 销量'); P('=' * 78)
cur.execute("SELECT typeId, FullName, sonnum FROM ptype WHERE leveal=1 AND deleted=0 ORDER BY typeId")
l1 = cur.fetchall()
P(' %-12s %-30s %-8s %-10s %-12s %-8s' % ('分类ID', '分类名称', '商品数', '有销商品', '十月销量', '销量占比'))
total = 0
detail = []
for tid, nm, son in l1:
    cur.execute("SELECT COUNT(*) FROM ptype WHERE deleted=0 AND sonnum=0 AND (ParId=? OR ParId LIKE ?)", [tid, tid + '%'])
    pc = cur.fetchone()[0]
    cur.execute("SELECT ISNULL(SUM(sb.Qty),0), COUNT(DISTINCT pt.Rec) " + SALE + " AND (pt.ParId=? OR pt.ParId LIKE ?)",
                ['2026-10-01', '2026-11-01', tid, tid + '%'])
    q, n = cur.fetchone()
    q = float(q or 0); total += q
    detail.append((tid, nm, pc, n, q))
for tid, nm, pc, n, q in detail:
    P(' %-12s %-30s %-8d %-10d %-12.0f' % (tid, str(nm)[:28], pc, n, q))
P(' %-12s %-30s %-8s %-10s %-12.0f' % ('合计', '', '', '', total))

P(''); P('  占比:')
for tid, nm, pc, n, q in detail:
    if total:
        P('    %-12s %-28s %6.2f%%' % (tid, str(nm)[:26], 100.0 * q / total))

P(''); P('=' * 78); P('G2 三种口径的 9 月 / 10 月销量对照'); P('=' * 78)
conds = [
    ('全部分类（不限）', '1=1'),
    ('耗材3节点 00007/8/12', "(pt.ParId LIKE '00007%' OR pt.ParId LIKE '00008%' OR pt.ParId LIKE '00012%')"),
    ('根节点 00000（未分类）', "pt.ParId='00000'"),
    ('耗材3节点 + 根节点', "(pt.ParId LIKE '00007%' OR pt.ParId LIKE '00008%' OR pt.ParId LIKE '00012%' OR pt.ParId='00000')"),
]
P(' %-26s %-22s %-22s' % ('口径', '2026-09', '2026-10'))
for lbl, cond in conds:
    cur.execute("SELECT CONVERT(varchar(7),bi.BillDate,120) m, SUM(sb.Qty), COUNT(*) " + SALE + " AND " + cond,
                ['2026-09-01', '2026-11-01'])
    d = {r[0]: (float(r[1] or 0), r[2]) for r in cur.fetchall()}
    a = d.get('2026-09', (0, 0)); b = d.get('2026-10', (0, 0))
    P(' %-26s %-22s %-22s' % (lbl, '%.0f 件 / %d 行' % a, '%.0f 件 / %d 行' % b))

P(''); P('=' * 78); P('G3 根节点 00000（未分类）下商品，按 2026-10 销量'); P('=' * 78)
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
ORDER BY 5 DESC""")
P(' %-12s %-36s %-3s %10s %10s' % ('编码', '名称', '单位', '九月', '十月'))
for r in cur.fetchall():
    P(' %-12s %-36s %-3s %10.0f %10.0f' % (r[0], str(r[1])[:34], r[2], float(r[3] or 0), float(r[4] or 0)))

P(''); P('=' * 78); P('G4 「耗材」三节点下的 45 个商品是否有同名商品挂在别处（重复档案风险）'); P('=' * 78)
cur.execute("""
SELECT a.UserCode, a.FullName, a.ParId 原分类, b.UserCode 另一编码, b.ParId 另一分类, b.deleted
FROM ptype a JOIN ptype b ON LTRIM(RTRIM(a.FullName))=LTRIM(RTRIM(b.FullName)) AND a.Rec<>b.Rec
WHERE a.deleted=0 AND a.sonnum=0
  AND (a.ParId LIKE '00007%' OR a.ParId LIKE '00008%' OR a.ParId LIKE '00012%')
ORDER BY a.UserCode""")
rows = cur.fetchall()
P('  同名但不同编码的记录 %d 条:' % len(rows))
for r in rows:
    P('    %-12s %-30s 分类%-12s ⟷ %-12s 分类%-10s deleted=%s' % (r[0], str(r[1])[:28], r[2], r[3], r[4], r[5]))

P(''); P('=' * 78); P('G5 全部商品数（未删除末级）与分类分布'); P('=' * 78)
cur.execute("SELECT COUNT(*) FROM ptype WHERE deleted=0 AND sonnum=0")
P('  未删除末级商品总数: %d' % cur.fetchone()[0])
cur.execute("""SELECT CASE WHEN ParId='00000' THEN '00000 未分类'
                          WHEN ParId LIKE '00007%' OR ParId LIKE '00008%' OR ParId LIKE '00012%' THEN '耗材(00007/8/12)'
                          ELSE '其他分类 '+LEFT(ParId,5) END g, COUNT(*)
              FROM ptype WHERE deleted=0 AND sonnum=0 GROUP BY CASE WHEN ParId='00000' THEN '00000 未分类'
                          WHEN ParId LIKE '00007%' OR ParId LIKE '00008%' OR ParId LIKE '00012%' THEN '耗材(00007/8/12)'
                          ELSE '其他分类 '+LEFT(ParId,5) END ORDER BY 2 DESC""")
for r in cur.fetchall():
    P('    %-26s %d' % (r[0], r[1]))

conn.close(); f.close()
print('\n>>> 输出已写入', OUT)
