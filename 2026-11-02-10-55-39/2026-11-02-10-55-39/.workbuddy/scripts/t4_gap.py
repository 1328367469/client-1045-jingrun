# -*- coding: utf-8 -*-
"""T4 补充数据项可用性盘点（对应要求第 4 条）"""
import sys, os, re
import pyodbc

sys.stdout.reconfigure(encoding='utf-8')
BASE = 'Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=%s;UID=sa;PWD=123;'
DB = 'MD2025'
OUT = os.path.join(os.path.dirname(__file__), 't4_out.txt')
f = open(OUT, 'w', encoding='utf-8')
def P(*a):
    s = ' '.join(str(x) for x in a)
    print(s); f.write(s + '\n')

conn = pyodbc.connect(BASE % DB, timeout=30)
cur = conn.cursor()

def tables_like(pats):
    where = ' OR '.join("t.name LIKE '%s'" % p for p in pats)
    cur.execute("""SELECT t.name, ISNULL(SUM(p.rows),0) n
                   FROM sys.tables t LEFT JOIN sys.partitions p
                     ON t.object_id=p.object_id AND p.index_id IN (0,1)
                   WHERE %s GROUP BY t.name ORDER BY n DESC""" % where)
    return cur.fetchall()

def cols_of(tb):
    cur.execute("SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID(?) ORDER BY c.column_id", [tb])
    return [r[0] for r in cur.fetchall()]

def rowcount(tb):
    try:
        cur.execute("SELECT COUNT(*) FROM [%s]" % tb)
        return cur.fetchone()[0]
    except Exception:
        return -1

# ---------- D1 单据类型字典表 ----------
P('=' * 78); P('D1 单据类型字典表查找（把 BillType 数字映射成中文含义）'); P('=' * 78)
for p in ['%BillType%', '%BillName%', '%BillKind%', '%TypeList%', '%Enum%', '%Dict%']:
    rs = tables_like([p])
    for n, c in rs:
        P('  %-36s 行数 %d  列: %s' % (n, int(c), ','.join(cols_of(n)[:12])))
P('')
# 直接找 module 表 / 系统模块表
for p in ['%Module%', '%Menu%', '%SysBill%']:
    for n, c in tables_like([p]):
        P('  [%s] %-34s 行数 %d' % (p, n, int(c)))

# ---------- D2 期初库存 ----------
P(''); P('=' * 78); P('D2 期初 / 期末库存'); P('=' * 78)
for p in ['%Ini%', '%ini%', '%Init%', '%Open%', '%Begin%', '%期初%']:
    for n, c in tables_like([p]):
        cc = cols_of(n)
        P('  %-30s 行数 %-8d 列: %s' % (n, int(c), ','.join(cc[:14])))

# ---------- D3 现存量快照 ----------
P(''); P('=' * 78); P('D3 现存量快照 / 快照时间戳'); P('=' * 78)
for p in ['%Snapshot%', '%snapshot%', '%Fast%', '%Now%', '%Current%', '%Balance%', '%快照%', '%现存量%']:
    for n, c in tables_like([p]):
        P('  %-30s 行数 %-8d 列: %s' % (n, int(c), ','.join(cols_of(n)[:14])))
P('  → GoodsStocks 是否有时间戳列（快照日能力）:')
for c in cols_of('GoodsStocks'):
    if re.search(r'time|date|Time|Date', c):
        P('     ', c)

# ---------- D4 出入库流水单据表 ----------
P(''); P('=' * 78); P('D4 出入库单据流水表盘点（采购/退货/调拨/报损/盘盈亏/领用）'); P('=' * 78)
for p in ['%Buy%', '%Sale%', '%Retail%', '%Send%', '%Move%', '%Loss%', '%Damage%',
          '%Check%', '%Assort%', '%Gather%', '%Other%', '%Give%', '%Use%', '%Out%', '%In%']:
    rs = tables_like([p])
    if rs:
        P('  --- 模式 %s ---' % p)
        for n, c in rs[:8]:
            P('    %-28s 行数 %-8d 列数 %d' % (n, int(c), len(cols_of(n))))

# 关键单据明细表的时间范围
P('')
P('  --- 各单据明细表实际数据时间跨度（经 BillIndex 关联）---')
for tb in ['SaleBill', 'BuyBill', 'RetailBill', 'SendBill', 'MoveBill', 'OtherBill',
           'GatherBill', 'CheckBill', 'DamageBill', 'LossBill', 'AssortBill', 'GiveBill']:
    cur.execute("SELECT OBJECT_ID(?)", [tb])
    if not cur.fetchone()[0]:
        continue
    try:
        cur.execute("""SELECT COUNT(*) FROM [%s]""" % tb)
        n = cur.fetchone()[0]
        cur.execute("""SELECT MIN(bi.BillDate), MAX(bi.BillDate), COUNT(*) FROM [%s] d
                       JOIN BillIndex bi ON d.BillID=bi.BillID""" % tb)
        mn, mx, ln = cur.fetchone()
        P('    %-14s 明细行%-8d 关联单据%-8d %s ~ %s' % (tb, n, ln, str(mn)[:10], str(mx)[:10]))
    except Exception as e:
        P('    %-14s 关联失败: %s' % (tb, str(e)[:50]))

# ---------- D5 过期与冻结批次 ----------
P(''); P('=' * 78); P('D5 过期批次 / 冻结批次'); P('=' * 78)
cur.execute("""SELECT COUNT(*), SUM(CASE WHEN ValidityPeriod < CAST('2026-10-31' AS datetime) THEN 1 ELSE 0 END),
                      SUM(CASE WHEN ValidityPeriod IS NULL THEN 1 ELSE 0 END)
               FROM GoodsStocks WHERE Qty<>0""")
r = cur.fetchone()
P('  有库存批次 %d，已过期 %s，效期为空 %s' % (r[0], r[1], r[2]))
P('  冻结相关列:', ','.join([c for c in cols_of('GoodsStocks') if re.search(r'Stop|Freeze|Lock|Hold|状态', c)]) or '无')
# 不合格品仓库
cur.execute("SELECT Rec, UserCode, Name FROM Stock")
P('  仓库档案:')
for r in cur.fetchall():
    P('    Rec=%s UserCode=%s Name=%r' % (r[0], r[1], r[2]))
cur.execute("""SELECT gs.KRec, COUNT(*), SUM(gs.Qty) FROM GoodsStocks gs
               WHERE gs.Qty<>0 GROUP BY gs.KRec""")
P('  GoodsStocks 按仓库分布:')
for r in cur.fetchall():
    P('    KRec=%s 批次=%d 数量=%s' % (r[0], r[1], r[2]))

# ---------- D6 商品-医院供货授权目录 ----------
P(''); P('=' * 78); P('D6 商品—医院供货授权目录'); P('=' * 78)
found = False
for p in ['%Auth%', '%auth%', '%Permit%', '%License%', '%GSP%', '%Qualif%', '%供货%', '%目录%', '%Agree%']:
    for n, c in tables_like([p]):
        found = True
        P('  %-32s 行数 %-8d 列: %s' % (n, int(c), ','.join(cols_of(n)[:14])))
if not found:
    P('  ⚠ 未找到授权/资质类表')

# btype 里是否有医院等级/区域/状态
P('')
P('  --- btype（往来单位）关键列 ---')
bc = cols_of('btype')
P('  列数 %d；含等级/区域/状态类: %s' % (len(bc), ','.join([c for c in bc if re.search(r'Level|Area|Region|Grade|Class|Type|Status|Stop|deleted|State', c)])))
cur.execute("SELECT COUNT(*) FROM btype")
P('  btype 总行数 %d' % cur.fetchone()[0])

# ---------- D7 商品分类层级与替代关系 ----------
P(''); P('=' * 78); P('D7 商品分类层级 / 替代关系'); P('=' * 78)
pc = cols_of('ptype')
P('  ptype 列数 %d' % len(pc))
P('  层级类列:', ','.join([c for c in pc if re.search(r'ParId|typeId|sonnum|Level|Class|Group|Sort', c)]))
P('  替代/关联类列:', ','.join([c for c in pc if re.search(r'Substitut|Replace|Relat|Link|Same|Equal|Group', c)]) or '无')
for p in ['%Substitut%', '%Replace%', '%Relat%', '%Link%']:
    for n, c in tables_like([p]):
        P('  表 %-30s 行数 %-8d 列: %s' % (n, int(c), ','.join(cols_of(n)[:10])))

# ---------- D8 供应商档案与到货实绩 ----------
P(''); P('=' * 78); P('D8 供应商档案 / 历史到货实绩（实际提前期）'); P('=' * 78)
cur.execute("""SELECT COUNT(*) FROM btype WHERE deleted=0""")
P('  btype 未删除单位数 %d' % cur.fetchone()[0])
# 采购订单 vs 采购入库 的日期差（实际提前期）
cur.execute("""SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID('OrderIndex')
               AND (c.name LIKE '%Date%' OR c.name LIKE '%date%' OR c.name LIKE '%Arriv%' OR c.name LIKE '%Expect%' OR c.name LIKE '%Plan%')""")
P('  OrderIndex 日期类列:', ','.join(r[0] for r in cur.fetchall()))
cur.execute("""SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID('BuyBill')""")
P('  BuyBill 列:', ','.join(r[0] for r in cur.fetchall()))
# 采购入库单是否记录了源订单号
cur.execute("""SELECT c.name FROM sys.columns c WHERE c.object_id=OBJECT_ID('BillIndex')
               AND (c.name LIKE '%Source%' OR c.name LIKE '%Src%' OR c.name LIKE '%From%' OR c.name LIKE '%Order%' OR c.name LIKE '%Relat%')""")
P('  BillIndex 源单关联类列:', ','.join(r[0] for r in cur.fetchall()) or '无')

# ---------- D9 批次成本与销售金额 ----------
P(''); P('=' * 78); P('D9 批次成本 / 销售金额'); P('=' * 78)
gc = cols_of('GoodsStocks')
P('  GoodsStocks 成本类列:', ','.join([c for c in gc if re.search(r'Price|Cost|Total|Amount|Tax|单价|金额', c)]))
sc = cols_of('SaleBill')
P('  SaleBill 金额类列:', ','.join([c for c in sc if re.search(r'Price|Cost|Total|Amount|Tax|单价|金额|Discount', c)]))
cur.execute("""SELECT TOP 3 gs.PRec, gs.Price, gs.Total FROM GoodsStocks gs WHERE gs.Qty<>0""")
P('  样例 (PRec, 单价, 金额):', [tuple(r) for r in cur.fetchall()])

# ---------- D10 时间维 ----------
P(''); P('=' * 78); P('D10 时间维（工作日/节假日/月末）'); P('=' * 78)
for p in ['%Holiday%', '%holiday%', '%Calendar%', '%WorkDay%', '%Workday%', '%Festival%', '%节日%', '%假日%']:
    rs = tables_like([p])
    if rs:
        for n, c in rs:
            P('  %-32s 行数 %d' % (n, int(c)))
    else:
        pass
P('  → 若以上无输出，则系统无节假日/工作日日历表，需外部生成')

conn.close(); f.close()
print('\n>>> 输出已写入', OUT)
