# -*- coding: utf-8 -*-
"""T1 分表与账套排查 + 表结构元数据（主键/时间戳/软删除）"""
import sys, os, re, json
import pyodbc

sys.stdout.reconfigure(encoding='utf-8')
BASE = 'Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;'
DB = 'MD2025'
OUT = os.path.join(os.path.dirname(__file__), 't1_out.txt')
f = open(OUT, 'w', encoding='utf-8')
def P(*a):
    s = ' '.join(str(x) for x in a)
    print(s); f.write(s + '\n')

conn = pyodbc.connect(BASE % DB, timeout=30)
cur = conn.cursor()

# ---------- A1 实例内所有库 ----------
P('=' * 78); P('A1 同实例账套库清单'); P('=' * 78)
cur.execute("""SELECT d.name, d.database_id, d.create_date, d.state_desc,
                      (SELECT COUNT(*) FROM sys.tables) AS dummy
               FROM sys.databases d ORDER BY d.database_id""")
dbs = cur.fetchall()
for r in dbs:
    # 每库表数
    try:
        c2 = pyodbc.connect(BASE % r[0], timeout=15); cu2 = c2.cursor()
        cu2.execute("SELECT COUNT(*) FROM sys.tables WHERE type='U'")
        tcnt = cu2.fetchone()[0]
        cu2.execute("SELECT COUNT(*) FROM sys.partitions p JOIN sys.tables t ON p.object_id=t.object_id WHERE p.index_id IN (0,1) AND p.rows>0")
        # 粗略：有数据的表数
        cu2.execute("""SELECT COUNT(DISTINCT t.object_id) FROM sys.tables t
                       JOIN sys.partitions p ON t.object_id=p.object_id AND p.index_id IN (0,1)
                       WHERE p.rows > 0""")
        alive = cu2.fetchone()[0]
        c2.close()
    except Exception as e:
        tcnt, alive = -1, -1
    P('%-12s id=%-3s 建库=%-20s 状态=%-10s 表数=%-5s 有数据表=%-5s'
      % (r[0], r[1], str(r[2])[:19], r[3], tcnt, alive))

# ---------- A2 当前库表清单（名称+行数） ----------
P(''); P('=' * 78); P('A2 %s 表清单：全部表名与行数（用于分表/归档识别）' % DB); P('=' * 78)
cur.execute("""SELECT t.name, ISNULL(SUM(p.rows),0) AS rows
               FROM sys.tables t
               LEFT JOIN sys.partitions p ON t.object_id=p.object_id AND p.index_id IN (0,1)
               GROUP BY t.name ORDER BY t.name""")
tabs = [(r[0], int(r[1])) for r in cur.fetchall()]
P('表总数:', len(tabs), ' 其中有数据(rows>0):', sum(1 for _, n in tabs if n > 0),
  ' 空表:', sum(1 for _, n in tabs if n == 0))

# ---------- A3 疑似按年/月分表 ----------
P(''); P('=' * 78); P('A3 疑似「按年/按月分表」识别（名称含 4 位年份）'); P('=' * 78)
year_tabs = [(n, c) for n, c in tabs if re.search(r'(19|20)\d{2}', n)]
# 按去掉年份后的前缀归组
groups = {}
for n, c in year_tabs:
    key = re.sub(r'(19|20)\d{2}', '####', n)
    groups.setdefault(key, []).append((n, c))
if not year_tabs:
    P('  ⚠ 未发现任何名称含 4 位年份的表')
else:
    for k, v in sorted(groups.items()):
        P('  组 %-40s 成员 %d 个' % (k, len(v)))
        for n, c in sorted(v):
            P('      %-42s 行数 %d' % (n, c))

# ---------- A4 疑似归档/历史表 ----------
P(''); P('=' * 78); P('A4 疑似「归档/历史/备份/临时」表（名称关键词）'); P('=' * 78)
KW = ['old', 'bak', 'his', 'history', 'archive', 'temp', 'tmp', 'copy', 'log',
      'backup', 'hist', 'recycle', 'trash', 'del', '_1', '_2', '2019', '2020',
      '2021', '2022', '2023', '2024', '2025']
hit = [(n, c) for n, c in tabs if any(k in n.lower() for k in KW)]
if not hit:
    P('  ⚠ 未发现名称含归档类关键词的表')
else:
    for n, c in sorted(hit, key=lambda x: -x[1]):
        P('  %-44s 行数 %d' % (n, c))

# ---------- A5 业务主表时间跨度（确认历史落在哪张表） ----------
P(''); P('=' * 78); P('A5 关键表时间跨度（判断历史是否需要分表取数）'); P('=' * 78)
checks = [
    ('BillIndex', 'BillDate', 'BillType'),
    ('OrderIndex', 'BillDate', 'billtype'),
    ('SaleBill', None, None),
    ('RetailBill', None, None),
    ('BuyBill', None, None),
    ('MoveBill', None, None),
    ('GoodsStocks', 'intime', None),
]
for tb, dcol, tcol in checks:
    try:
        cur.execute("SELECT COUNT(*) FROM [%s]" % tb)
        n = cur.fetchone()[0]
        if dcol:
            cur.execute("SELECT MIN([%s]), MAX([%s]) FROM [%s]" % (dcol, dcol, tb))
            mn, mx = cur.fetchone()
            P('  %-14s 行数 %-8d 时间跨度 %s ~ %s' % (tb, n, mn, mx))
        else:
            P('  %-14s 行数 %-8d （无日期列，需经 BillID 关联）' % (tb, n))
    except Exception as e:
        P('  %-14s 读取失败: %s' % (tb, str(e)[:60]))

# 按年看单据量：确认是否有断年
P('')
P('  --- BillIndex 分年单据量（全部 BillType）---')
cur.execute("""SELECT YEAR(BillDate) y, COUNT(*) c FROM BillIndex GROUP BY YEAR(BillDate) ORDER BY y""")
for r in cur.fetchall():
    P('    %s 年: %d 张' % (r[0], r[1]))
P('  --- OrderIndex 分年订单量 ---')
cur.execute("""SELECT YEAR(BillDate) y, COUNT(*) c FROM OrderIndex GROUP BY YEAR(BillDate) ORDER BY y""")
for r in cur.fetchall():
    P('    %s 年: %d 张' % (r[0], r[1]))

# ---------- A6 核心表 主键/时间戳/软删除标志 ----------
P(''); P('=' * 78); P('A6 核心表 主键 / 时间戳 / 软删除标志'); P('=' * 78)
core = ['ptype', 'btype', 'GoodsStocks', 'BillIndex', 'SaleBill', 'BuyBill',
        'OrderIndex', 'OrderBill', 'Stock', 'IniGoodsStocks', 'RetailBill',
        'MoveBill', 'SendBill', 'SNList']
for tb in core:
    cur.execute("""SELECT c.name, ty.name, c.max_length, c.is_nullable
                   FROM sys.columns c JOIN sys.types ty ON c.user_type_id=ty.user_type_id
                   WHERE c.object_id=OBJECT_ID(?) ORDER BY c.column_id""", [tb])
    cols = cur.fetchall()
    if not cols:
        P('  %-14s ❌ 表不存在' % tb); continue
    cur.execute("""SELECT i.name, c.name FROM sys.indexes i
                   JOIN sys.index_columns ic ON i.object_id=ic.object_id AND i.index_id=ic.index_id
                   JOIN sys.columns c ON ic.object_id=c.object_id AND ic.column_id=c.column_id
                   WHERE i.object_id=OBJECT_ID(?) AND i.is_primary_key=1""", [tb])
    pk = [r[1] for r in cur.fetchall()]
    dt = [c[0] for c in cols if re.search(r'date|time|Date|Time', c[0])]
    soft = [c[0] for c in cols if re.search(r'deleted|Delete|isDel|Status|state|Stop|Freeze|flag|Flag', c[0])]
    P('  %-14s 列%-3d 主键=%-14s 时间列=%s' % (tb, len(cols), ','.join(pk) or '无', ','.join(dt[:6]) or '无'))
    P('  %-14s 状态类列= %s' % ('', ','.join(soft[:10]) or '无'))

conn.close(); f.close()
print('\n>>> 输出已写入', OUT)
