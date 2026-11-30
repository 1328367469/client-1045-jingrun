# -*- coding: utf-8 -*-
"""T5 读取「智能补货 / 近效期预警」官方存储过程定义与业务参数表"""
import sys, os, re
import pyodbc

sys.stdout.reconfigure(encoding='utf-8')
BASE = 'Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;'
DB = 'MD2025'
D = os.path.dirname(__file__)
OUT = os.path.join(D, 't5_out.txt')
f = open(OUT, 'w', encoding='utf-8')
def P(*a):
    s = ' '.join(str(x) for x in a)
    print(s); f.write(s + '\n')

conn = pyodbc.connect(BASE % DB, timeout=30)
cur = conn.cursor()

def dump(name, maxlen=200000, only_relevant=False):
    cur.execute("SELECT OBJECT_DEFINITION(OBJECT_ID(?))", [name])
    r = cur.fetchone()
    if not r or not r[0]:
        P('  ❌ %s 定义不可读' % name); return None
    s = r[0]
    P('  ✅ %s 定义长度 %d' % (name, len(s)))
    # 保存完整定义到单独文件，便于回看
    fn = os.path.join(D, 'def_%s.sql' % name.replace('/', '_'))
    open(fn, 'w', encoding='utf-8').write(s)
    return s

P('=' * 78); P('T5-1 智能补货 / 库存下限 相关存储过程定义'); P('=' * 78)
for n in ['Y_LowLimitBulidBill', 'GP_GETZNBH', 'Pro_CheckStockUpperLowLimit',
          'Gp_qrStockUpperLow', 'Gp_qrStockUpperLowQuery', 'UpDateStockSafeDays']:
    P(''); P('-' * 70); P('【%s】' % n)
    s = dump(n)
    if s:
        # 提取关键逻辑行：含 limit/qty/day/order 的 WHERE 与计算
        lines = [l.rstrip() for l in s.splitlines()]
        key = [l for l in lines if re.search(r'(SafeStockDays|UpperLowLimit|BeforeStopDays|ValidityPeriod|DATEDIFF|days|Days|qty|Qty|order by|ORDER BY|WHERE|where|@)', l)]
        P('  --- 关键逻辑行（前 60 行）---')
        for l in key[:60]:
            P('   ', l.strip()[:180])
        P('  --- 完整定义已存: def_%s.sql ---' % n)

P(''); P('=' * 78); P('T5-2 近效期 / 效期预警 相关定义'); P('=' * 78)
for n in ['L_QueryValidPeriod', 't_qrAutoAlert', 'AutoStopUse', 'GSP_AutoStopUse', 'GP_ValidityServiceQuery']:
    P(''); P('-' * 70); P('【%s】' % n)
    s = dump(n)
    if s:
        lines = [l.rstrip() for l in s.splitlines()]
        key = [l for l in lines if re.search(r'(ValidityPeriod|DATEDIFF|BeforeStopDays|天|效期|预警|@[A-Za-z]+)', l)]
        P('  --- 关键逻辑行（前 50 行）---')
        for l in key[:50]:
            P('   ', l.strip()[:180])

P(''); P('=' * 78); P('T5-3 业务参数表 Xw_BusinessDataParam 内容'); P('=' * 78)
try:
    cur.execute("SELECT * FROM Xw_BusinessDataParam")
    cols = [d[0] for d in cur.description]
    P('  列:', ','.join(cols))
    for row in cur.fetchall():
        P('   ', ' | '.join(str(x)[:60] for x in row))
except Exception as e:
    P('  读取失败:', e)

P(''); P('=' * 78); P('T5-4 SysInfo 中的业务参数（cgday / zdday 等）'); P('=' * 78)
cur.execute("SELECT SysName, SysValue, SysComment FROM SysInfo WHERE SysValue NOT IN ('Yes','YES','DO','Upgraded','yes') ORDER BY SysName")
for r in cur.fetchall():
    P('   %-28s = %-16s %s' % (r[0], r[1], r[2] or ''))

P(''); P('=' * 78); P('T5-5 库存上下限表 UpperLowLimit 现状'); P('=' * 78)
for tb in ['UpperLowLimit', 'PTypeUpperLow', 'StockUpperLow']:
    cur.execute("SELECT OBJECT_ID(?)", [tb])
    if cur.fetchone()[0]:
        cur.execute("SELECT COUNT(*) FROM [%s]" % tb)
        n = cur.fetchone()[0]
        cur.execute("SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID(?) ORDER BY c.column_id", [tb])
        P('   %-18s 行数 %-5d 列: %s' % (tb, n, ','.join(r[0] for r in cur.fetchall())))
        if n:
            cur.execute("SELECT TOP 10 * FROM [%s]" % tb)
            for row in cur.fetchall():
                P('      ', ' | '.join(str(x)[:26] for x in row))

P(''); P('=' * 78); P('T5-6 效期相关 GSP 配置表'); P('=' * 78)
cur.execute("""SELECT t.name, ISNULL(SUM(p.rows),0) n FROM sys.tables t
               LEFT JOIN sys.partitions p ON t.object_id=p.object_id AND p.index_id IN (0,1)
               WHERE (t.name LIKE '%Valid%' OR t.name LIKE '%valid%' OR t.name LIKE '%YXQ%'
                  OR t.name LIKE '%Expire%' OR t.name LIKE '%StopSale%' OR t.name LIKE '%StopUse%')
               GROUP BY t.name ORDER BY n DESC""")
for r in cur.fetchall():
    cc = []
    cur.execute("SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID(?) ORDER BY c.column_id", [r[0]])
    cc = [x[0] for x in cur.fetchall()]
    P('   %-34s 行数 %-6d 列: %s' % (r[0], int(r[1]), ','.join(cc[:12])))

conn.close(); f.close()
print('\n>>> 输出已写入', OUT)
