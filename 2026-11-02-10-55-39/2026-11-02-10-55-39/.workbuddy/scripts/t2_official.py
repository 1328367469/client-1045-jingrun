# -*- coding: utf-8 -*-
"""T2 系统官方口径提取：近效期预警 / 决策支持-智能补货 相关视图、配置表、存储过程"""
import sys, os, re
import pyodbc

sys.stdout.reconfigure(encoding='utf-8')
BASE = 'Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;'
DB = 'MD2025'
OUT = os.path.join(os.path.dirname(__file__), 't2_out.txt')
f = open(OUT, 'w', encoding='utf-8')
def P(*a):
    s = ' '.join(str(x) for x in a)
    print(s); f.write(s + '\n')

conn = pyodbc.connect(BASE % DB, timeout=30)
cur = conn.cursor()

# ---------- B1 视图清单 ----------
P('=' * 78); P('B1 全部视图（%s）' % DB); P('=' * 78)
cur.execute("""SELECT v.name FROM sys.views v ORDER BY v.name""")
views = [r[0] for r in cur.fetchall()]
P('视图总数:', len(views))
for v in views:
    P('   ', v)

# ---------- B2 存储过程清单（2467 个，只列关键词命中） ----------
P(''); P('=' * 78); P('B2 存储过程：名称命中「效期/补货/预警/库存/采购」'); P('=' * 78)
cur.execute("""SELECT p.name FROM sys.procedures p ORDER BY p.name""")
procs = [r[0] for r in cur.fetchall()]
P('存储过程总数:', len(procs))
KW = ['expire', 'valid', 'shelf', 'warn', 'alert', 'replenish', 'order', 'stock',
      'inv', 'buy', 'purchase', 'gsp', 'batch', 'lot', 'forecast', 'suggest']
phits = [p for p in procs if any(k in p.lower() for k in KW)]
P('名称命中数:', len(phits))
for p in phits:
    P('   ', p)

# ---------- B3 在定义体中搜索「近效期/补货」关键词 ----------
P(''); P('=' * 78); P('B3 定义体命中「预警/补货/效期/安全库存/采购提前期」的对象'); P('=' * 78)
# 分步：先按中文词命中，再按英文
patterns = [
    ('近效期', "N'%近效期%'"), ('效期', "N'%效期%'"), ('预警', "N'%预警%'"),
    ('补货', "N'%补货%'"), ('安全库存', "N'%安全库存%'"), ('提前期', "N'%提前期%'"),
    ('覆盖天数', "N'%覆盖天数%'"), ('最小起订', "N'%起订%'"),
]
for label, pat in patterns:
    cur.execute("""SELECT o.name, o.type_desc, LEN(m.definition)
                   FROM sys.sql_modules m JOIN sys.objects o ON m.object_id=o.object_id
                   WHERE m.definition LIKE %s""" % pat)
    rs = cur.fetchall()
    P('  关键词「%s」命中 %d 个对象' % (label, len(rs)))
    for r in rs[:25]:
        P('      %-40s %-18s 定义长度%s' % (r[0], r[1], r[2]))
    if len(rs) > 25:
        P('      ... 另 %d 个' % (len(rs) - 25))

# 英文关键词
for label, pat in [('ValidityPeriod', "'%ValidityPeriod%'"), ('SafetyStock', "'%SafetyStock%'"),
                   ('LeadTime', "'%LeadTime%'"), ('MinOrder', "'%MinOrder%'"),
                   ('Expire', "'%Expire%'"), ('Replenish', "'%Replenish%'")]:
    cur.execute("""SELECT COUNT(*) FROM sys.sql_modules m WHERE m.definition LIKE %s""" % pat)
    P('  关键词「%s」命中 %d 个对象' % (label, cur.fetchone()[0]))

# ---------- B4 配置表盘点 ----------
P(''); P('=' * 78); P('B4 疑似配置/参数表（表名 + 行数 + 列名）'); P('=' * 78)
cand = ['SysParam', 'SystemParam', 'Options', 'Option', 'Config', 'Setup', 'Parameter',
        'SysOption', 'UserOption', 'GlobalParam', 'BaseInfo', 'SysInfo', 'Setting']
for c in cand:
    cur.execute("""SELECT t.name, ISNULL(SUM(p.rows),0)
                   FROM sys.tables t LEFT JOIN sys.partitions p
                     ON t.object_id=p.object_id AND p.index_id IN (0,1)
                   WHERE t.name = ? GROUP BY t.name""", [c])
    r = cur.fetchone()
    if r:
        cur.execute("SELECT COUNT(*) FROM sys.columns WHERE object_id=OBJECT_ID(?)", [c])
        P('  %-16s 行数 %-6d 列数 %d' % (r[0], int(r[1]), cur.fetchone()[0]))

# 找出所有「表名含 param/option/config/setup」的表
cur.execute("""SELECT t.name, ISNULL(SUM(p.rows),0) n
               FROM sys.tables t LEFT JOIN sys.partitions p
                 ON t.object_id=p.object_id AND p.index_id IN (0,1)
               WHERE t.name LIKE '%aram%' OR t.name LIKE '%ption%' OR t.name LIKE '%onfig%'
                  OR t.name LIKE '%etup%' OR t.name LIKE '%etting%'
               GROUP BY t.name ORDER BY n DESC""")
P('')
P('  --- 名称含 Param/Option/Config/Setup/Setting 的全部表 ---')
for r in cur.fetchall():
    P('  %-40s 行数 %d' % (r[0], int(r[1])))

# ---------- B5 读取最可能的配置表内容 ----------
P(''); P('=' * 78); P('B5 配置表内容抽样（寻找效期/补货参数）'); P('=' * 78)
for tb in ['SysParam', 'SystemParam', 'Options', 'SysOption', 'UserOption', 'BaseInfo', 'SysInfo']:
    try:
        cur.execute("SELECT COUNT(*) FROM [%s]" % tb)
        n = cur.fetchone()[0]
        if n == 0:
            P('  %s: 空表 (%d 行)' % (tb, n)); continue
        cur.execute("SELECT TOP 40 * FROM [%s]" % tb)
        cols = [d[0] for d in cur.description]
        P('  --- %s (%d 行) 列: %s' % (tb, n, ','.join(cols)))
        for row in cur.fetchall():
            P('      ', ' | '.join(str(x)[:40] for x in row))
    except Exception as e:
        pass

# ---------- B6 ptype 内建的效期/库存参数 ----------
P(''); P('=' * 78); P('B6 ptype 内建效期/库存参数（系统原生口径）'); P('=' * 78)
cur.execute("""SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID('ptype')
               AND (c.name LIKE '%alid%' OR c.name LIKE '%Stop%' OR c.name LIKE '%Limit%'
                 OR c.name LIKE '%Rate%' OR c.name LIKE '%Days%' OR c.name LIKE '%Order%'
                 OR c.name LIKE '%Safe%' OR c.name LIKE '%Stock%') ORDER BY c.name""")
pcols = [r[0] for r in cur.fetchall()]
P('  相关列:', ','.join(pcols))
if pcols:
    sel = ','.join('[%s]' % c for c in pcols)
    cur.execute("""SELECT TOP 5 pt.UserCode, pt.FullName, %s FROM ptype pt
                   WHERE pt.deleted=0 AND pt.sonnum=0
                     AND (pt.ParId LIKE '00007%%' OR pt.ParId LIKE '00008%%' OR pt.ParId LIKE '00012%%')""" % sel)
    P('  ' + ' | '.join(['编码', '名称'] + pcols))
    for row in cur.fetchall():
        P('  ' + ' | '.join(str(x) for x in row))
    # 统计非零/非默认值
    for c in pcols:
        try:
            cur.execute("""SELECT COUNT(*), COUNT(DISTINCT [%s]) FROM ptype
                           WHERE deleted=0 AND sonnum=0
                             AND (ParId LIKE '00007%%' OR ParId LIKE '00008%%' OR ParId LIKE '00012%%')""" % c)
            tot, dis = cur.fetchone()
            cur.execute("""SELECT COUNT(*) FROM ptype WHERE deleted=0 AND sonnum=0
                           AND (ParId LIKE '00007%%' OR ParId LIKE '00008%%' OR ParId LIKE '00012%%')
                           AND [%s] IS NOT NULL AND [%s]<>0""" % (c, c))
            nz = cur.fetchone()[0]
            P('    %-24s 非空非0: %d/%d  去重值数 %d' % (c, nz, tot, dis))
        except Exception as e:
            P('    %-24s 统计失败 %s' % (c, str(e)[:40]))

conn.close(); f.close()
print('\n>>> 输出已写入', OUT)
