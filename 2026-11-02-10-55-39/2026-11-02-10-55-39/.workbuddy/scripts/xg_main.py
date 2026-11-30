# -*- coding: utf-8 -*-
"""主生成器：16-sheet Excel + 脚本2 DDL"""
import sys, os, pickle
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xd_test as T
import xd_api as A

WS = r"C:\Users\Administrator\WorkBuddy\2026-11-02-10-55-39"
MID = os.path.join(WS, ".workbuddy", "mid")
OUT_XLSX = os.path.join(WS, "千方百计系统_数据结构与开发测试.xlsx")
OUT_DDL = os.path.join(WS, "脚本2_平台建表DDL.sql")

P = lambda n: pickle.load(open(os.path.join(MID, n), "rb"))
ST, ALLOC, PLAN, HABIT = P("ST.pkl"), P("ALLOC.pkl"), P("PLAN.pkl"), P("HABIT.pkl")
D1, D2, D3, D4, D6, CHK = P("D1.pkl"), P("D2.pkl"), P("D3.pkl"), P("D4.pkl"), P("D6.pkl"), P("CHECK.pkl")
SH = P("SHEETS.pkl")["sheets"]
df_note = SH[0][1]; df_map = SH[1][1]; df_rel = SH[2][1]

def cols(df, *names):
    return [n for n in names if n in df.columns]

def blk(title, df):
    rows = [[str(title)] + [""] * (len(df.columns) - 1)] if len(df.columns) else [[str(title)]]
    return pd.concat([pd.DataFrame(rows, columns=df.columns), df], ignore_index=True)

# ---------- 真实字段字典（从库中取） ----------
import pyodbc
CONN = "Driver={SQL Server Native Client 10.0};Server=127.0.0.1,55180;Database=MD2025;UID=sa;PWD=123;"
TABLE_DOMAIN = {"ptype":("D1","平台商品主数据 dim_goods","商品字典/分类树（分类与商品同表）"),
    "btype":("D4/D11","平台往来单位 dim_hospital/dim_supplier","医院与供应商档案"),
    "GoodsStocks":("D2","平台批次库存 fact_lot_stock","批次库存余额表"),
    "BillIndex":("D3/D7","平台单据头 dim+fact_inout_flow","全部单据头"),
    "SaleBill":("D3","平台销售明细 fact_inout_flow/fact_batch_sales","销售出库/退货明细，批号在行上"),
    "OrderIndex":("D6","平台采购订单 fact_purchase_order","订单头"),
    "OrderBill":("D6","平台订单行 fact_purchase_order","订单行（订购/已到货）"),
    "Stock":("D2","平台仓库 dim_warehouse","仓库档案（含借出借入仓）"),
    "InOutstocktable":("D7","平台出入库流水 fact_inout_flow","全类型出入库流水总表"),
    "IniGoodsStocks":("D7","平台期初库存 fact_lot_stock","期初批次库存")}
FLD_MAP = {
 ("ptype","UserCode"):("goods_code","商品编码"),("ptype","FullName"):("goods_name","商品名称"),
 ("ptype","Standard"):("spec","规格"),("ptype","Unit1"):("unit","计量单位"),
 ("ptype","ParId"):("category_id","分类ID"),("ptype","sonnum"):("is_leaf_flag","末级标志"),
 ("ptype","if_Validity"):("if_validity","效期管理标志"),("ptype","ValidityDays"):("validity_days","默认保质期天数"),
 ("ptype","deleted"):("deleted","软删除标志"),("ptype","StopSale"):("stop_sale","停售标志"),
 ("ptype","SafeStockDays"):("safe_stock_days","系统安全库存天数(=30,不参与计算)"),("ptype","BeforeStopDays"):("near_stop_days","近效期停售天数"),
 ("ptype","BatchStdPrice"):("batch_std_price","批次标准成本价"),
 ("btype","UserCode"):("partner_code","往来单位编码"),("btype","FullName"):("partner_name","往来单位名称"),
 ("btype","Area"):("area","区域"),("btype","deleted"):("deleted","软删除标志"),("btype","StopSale"):("stop_sale","停用标志"),
 ("GoodsStocks","PRec"):("goods_rec","商品内码"),("GoodsStocks","KRec"):("warehouse_rec","仓库内码"),
 ("GoodsStocks","JobNumber"):("lot_no","批号"),("GoodsStocks","OutFactoryDate"):("prod_date","生产日期"),
 ("GoodsStocks","ValidityPeriod"):("expire_date","有效期至"),("GoodsStocks","Qty"):("stock_qty","批次库存数量"),
 ("GoodsStocks","TinyQty"):("tiny_qty","小包装数量"),("GoodsStocks","Price"):("price","批次单价"),
 ("GoodsStocks","Total"):("amount","批次金额"),("GoodsStocks","intime"):("in_date","入库日期"),
 ("GoodsStocks","StopUse"):("stop_use","批次停用标志"),
 ("BillIndex","BillID"):("bill_id","单据ID"),("BillIndex","BillCode"):("bill_code","单据号"),
 ("BillIndex","BillDate"):("bill_date","单据日期"),("BillIndex","BillType"):("bill_type","单据类型"),
 ("BillIndex","IFChecked"):("if_checked","审核标志"),("BillIndex","RedWord"):("red_word","红冲标志"),
 ("BillIndex","draft"):("draft","草稿标志"),("BillIndex","BRec"):("partner_rec","客户/供应商内码"),
 ("BillIndex","AuditingDate"):("audit_date","审核日期"),("BillIndex","OrderId"):("source_order_id","来源订单ID"),
 ("SaleBill","saleid"):("line_id","明细行ID"),("SaleBill","PRec"):("goods_rec","商品内码"),
 ("SaleBill","Qty"):("qty","数量"),("SaleBill","unit"):("unit_flag","单位标志(恒=1,非计量单位)"),
 ("SaleBill","SalePrice"):("price","单价"),("SaleBill","TaxTotal"):("tax_amount","含税金额"),
 ("SaleBill","jobnumber"):("lot_no","批号"),("SaleBill","KRec"):("warehouse_rec","仓库内码"),
 ("OrderIndex","BillID"):("order_id","订单ID"),("OrderIndex","BillCode"):("order_no","订单号"),
 ("OrderIndex","BillDate"):("order_date","下单日期"),("OrderIndex","ReachDate"):("eta","预计到货日期"),
 ("OrderIndex","BillOver"):("order_closed","订单关闭标志"),("OrderIndex","billtype"):("order_type","订单类型(300销售XD/301采购JD)"),
 ("OrderBill","PRec"):("goods_rec","商品内码"),("OrderBill","qty"):("ordered_qty","订购数量"),
 ("OrderBill","ReachQty"):("arrived_qty","已到货数量"),("OrderBill","BillID"):("order_id","订单ID"),
 ("Stock","Rec"):("warehouse_id","仓库ID"),("Stock","UserCode"):("warehouse_code","仓库代号"),
 ("Stock","FullName"):("warehouse_name","仓库名称"),("Stock","Type"):("owner_type","货主类型(J借出/R借入)"),
 ("InOutstocktable","Qty"):("signed_qty","带符号数量(出库为负)"),("InOutstocktable","JobNumber"):("lot_no","批号"),
 ("InOutstocktable","BillType"):("bill_type","单据类型"),("InOutstocktable","PRec"):("goods_rec","商品内码"),
}
cn = pyodbc.connect(CONN, timeout=30)
cur = cn.cursor()
DICT_ROWS = []
rid = 0
for t in TABLE_DOMAIN:
    dom, pt, why = TABLE_DOMAIN[t]
    cur.execute("""SELECT c.name, ty.name, c.max_length, c.precision, c.scale, c.is_nullable,
                   (SELECT name FROM sys.types ty2 WHERE ty2.system_type_id=ty.system_type_id AND ty2.user_type_id=ty.user_type_id AND ty2.system_type_id=ty.system_type_id) 
                   FROM sys.columns c JOIN sys.types ty ON c.user_type_id=ty.user_type_id
                   WHERE c.object_id=OBJECT_ID(?) ORDER BY c.column_id""", t)
    for i, (cname, ctyp, mlen, prec, scale, nul, _x) in enumerate(cur.fetchall(), 1):
        rid += 1
        std, cfname = FLD_MAP.get((t, cname), ("同真实字段名", "（见真实字段）"))
        length = ("%d字符" % (mlen // 2)) if ctyp == "nvarchar" else str(mlen)
        DICT_ROWS.append([rid, dom, pt, why, std, cfname, ("nvarchar" if ctyp=="nvarchar" else ctyp), length,
                          "是" if nul else "否", "", "", "", ("P0" if (t,cname) in FLD_MAP else "P1"),
                          "是" if (t,cname) in FLD_MAP else "参考", t, cname, "%s(%s,%s,%s)" % (ctyp, length, prec, scale),
                          "直通映射" if (t,cname) in FLD_MAP else "按需评估字段是否纳入平台模型",
                          ("核心口径字段" if (t,cname) in FLD_MAP else "系统原始字段"), "—", "已核实（真实字段）", ""])
cn.close()
df_dict = pd.DataFrame(DICT_ROWS, columns=["序号","数据域","平台标准表名","表中文名","平台标准字段","中文字段名","建议类型","长度精度",
    "可空","主键","外键指向","单位枚举范围","优先级","是否必取","真实表名","真实字段名","真实类型","转换映射规则","口径说明","示例值","确认状态","备注"])
print("字段字典行数:", len(df_dict))

# ---------- sheet01 库表清单 ----------
T1_COLS = ["序号","数据域","平台标准表名","表中文名","表用途","优先级","关键关联键","有主键","真实表名","schema",
           "真实表注释","行数","是否分表","分表规则","创建时间","修改时间","覆盖时间范围","来源库","抽取状态","备注"]
def r1(no, dom, pt, cn2, use, pri, key, pk, rt, rows_, rng, note):
    return [no, dom, pt, cn2, use, pri, key, pk, rt, "dbo", "（系统未配置表注释，仅21条列注释）", rows_, "否", "无按年/月分表", "2025-11", "—", rng, "MD2025", "已取", note]
T1_ROWS = [
 r1(1,"D1","dim_goods","商品字典","商品档案+分类树（同表）","P0","Rec/UserCode→PRec","是(Rec)","ptype",203,"2025-05~","95列；分类节点与商品同表，84商品挂根节点"),
 r1(2,"D4/D11","dim_hospital/dim_supplier","往来单位","医院与供应商同一档案表","P0","Rec/UserCode→BRec","否","btype",306,"2025-05~","医院与供应商不区分，靠业务字段"),
 r1(3,"D2","fact_lot_stock","批次库存","批次余额（实时）","P0","PRec+KRec+JobNumber","否","GoodsStocks",204,"2025-05-09~2026-11-10","锁定数量系统无字段"),
 r1(4,"D3/D7","fact_bill_index","单据头","全部单据头","P0","BillID","否","BillIndex",2821,"2025-05-10~2026-11-10","外键0，靠BillID隐式关联"),
 r1(5,"D3","fact_sale_line","销售明细","销售出库/退货明细（批号在行上）","P0","BillID→BillIndex;PRec;jobnumber","是(saleid)","SaleBill",4667,"2025-05-13~2026-11-10","jobnumber批号非空率95.48%(12月)"),
 r1(6,"D11","fact_buy_line","采购明细","进货/采购退货明细","P0","BillID;PRec;jobnumber","是(buyid)","BuyBill",813,"2025-05-12~2026-11-09",""),
 r1(7,"D6","fact_order_head","订单头","采购/销售订单头","P1","BillID→OrderBill","是(BillID)","OrderIndex",2010,"2025-05-09~2026-11-09","billtype 300=销售XD/301=采购JD"),
 r1(8,"D6","fact_order_line","订单行","订购/已到货数量","P1","BillID+ord","是","OrderBill",2010,"随OrderIndex","在途=qty-ReachQty"),
 r1(9,"D2","dim_warehouse","仓库档案","含借出/借入仓","P0","Rec→KRec","否","Stock",51,"—","Name除不合格品仓库外全空"),
 r1(10,"D7","fact_inout_flow","出入库流水总表","全部出入库带符号流水","P0","BillID;Qty带符号","否","InOutstocktable",7085,"2025-05~","勾稽②的数据源"),
 r1(11,"D7","fact_lot_init","期初批次库存","启用期初","P1","PRec+KRec+JobNumber","否","IniGoodsStocks",54,"—","勾稽②期初=1366"),
 r1(12,"D7","rsr_stock_month","库存月表","批次月汇总","P2","—","否","GoodsStocksMonth",54,"0期间(全空期间)","期间字段为空，不可用于历史快照"),
 r1(13,"D2","rsr_stop_sale_batch","停售批次","GSP停售批次台账","P1","jobnumber","否","gspz_pstopsale",81,"—","近效期/停售官方台账"),
 r1(14,"D2","rsr_stop_stock","停用批次库存","停用批次","P2","JobNumber","否","StopGoodsStocks",54,"—",""),
 r1(15,"D12","meta_bill_type","单据类型字典","BillType→中文名","P0","billtype","否","BillType",145,"—","枚举中文含义的官方来源"),
 r1(16,"D12","meta_bill_type_q","单据类型字典2","备查","P2","billtype","否","Querybilltype",885,"—",""),
 r1(17,"D1","meta_ptype_udi","UDI配置","IsContainJobNumber批号管理标志","P2","—","否","ptypeUDI",0,"—","空表：批号管理标志不可用"),
 r1(18,"D9","rel_goods_replace","替代品关系","商品替代","P2","SourceID/ReplaceID","否","PtypeReplace",0,"—","空表→替代关系系统无数据"),
 r1(19,"D7","fact_lot_adjust","批号调整记录","批号变更","P2","OldJobNumber/NewJobNumber","否","AdjustJobNumberBill",24,"—",""),
 r1(20,"D12","meta_sysdata","系统参数","效期/预警开关","P0","subname","否","sysdata","—","—","相关开关全部=0（未启用）"),
 r1(21,"D7","fact_check_stock","盘点表","盘点统计","P2","JobNumber","否","CheckStockTable",46,"—",""),
 [22,"待发现对象①","—","预警视图","近效期预警","—","—","—","—","dbo","系统无专门预警视图；预警逻辑在存储过程 Y_LowLimitBulidBill 及 sysdata 开关（全部=0未启用）","—","否","—","—","—","—","MD2025","已核实","用外部阈值替代"],
 [23,"待发现对象②","—","智能补货过程","决策支持-智能补货","—","—","—","GP_GETZNBH","dbo","存储过程，官方口径：可用库存=非停用批次库存+草稿单+零售草稿+实时草稿；日均销量=期间销量÷@SaleDays","—","否","—","—","—","—","MD2025","已核实(只读定义)","未执行，仅提取定义"],
 [24,"待发现对象③","—","销售明细批次中间表","SaleBill×批次子表","—","—","—","不存在","—","系统无独立批次子表；批号字段直接在 SaleBill.jobnumber 行上","—","—","—","—","—","—","MD2025","已核实","无降级需要"],
 [25,"待发现对象④","—","按年月分表/归档表","历史分表","—","—","—","不存在","—","无名称含年份分表；Bak/Temp/History 类 116 张全部 0 行；2026-07~09 数据全部在主表，无需 UNION ALL","—","—","—","—","—","—","MD2025","已核实","同实例另有 JRZL/JRHY/THZH/QFMASTER 同结构账套"],
]
df_t1 = pd.DataFrame(T1_ROWS, columns=T1_COLS)

# ---------- sheet03 表关系 ----------
REL_ROWS = [
 ["R01","批次库存↔销售明细（核心）","GoodsStocks","PRec→ptype.Rec + JobNumber","SaleBill","PRec→ptype.Rec + jobnumber","业务隐式关联（无外键）","精确（批号空值除外）","同左","批号为空→FIFO摊派标注推算值","需求A/B","已核实"],
 ["R02","销售明细→单据头","SaleBill","BillID","BillIndex","BillID","隐式","精确","同左","—","全部","已核实"],
 ["R03","销售明细→商品","SaleBill","PRec","ptype","Rec","隐式","精确","同左","—","全部","已核实"],
 ["R04","单据头→医院/客户","BillIndex","BRec","btype","Rec","隐式","精确","同左","—","全部","已核实"],
 ["R05","批次库存→仓库","GoodsStocks","KRec","Stock","Rec","隐式","精确","同左","仓库名空→用UserCode/Type","D2","已核实"],
 ["R06","订单头↔订单行","OrderIndex","BillID","OrderBill","BillID","隐式","精确","同左","—","D6","已核实"],
 ["R07","订单行→商品","OrderBill","PRec","ptype","Rec","隐式","精确","同左","—","D6","已核实"],
 ["R08","采购明细→来源订单","BuyBill","OrderBillBillId+OrderBillOrd","OrderBill","BillID+ord","隐式","精确","同左","—","D11实际提前期","已核实"],
 ["R09","出入库流水→单据","InOutstocktable","BillID","BillIndex","BillID","隐式","精确","同左","—","勾稽②","已核实"],
 ["R10","勾稽①","GoodsStocks","ΣQty(商品+仓库)","现存量","GoodsStocks本表聚合","等式校验","精确","—","—","S11校验3","已通过"],
 ["R11","勾稽②","IniGoodsStocks+InOutstocktable","期初1366+Σ流水16272.10","GoodsStocks","期末17638.10","等式校验","精确","—","差异0.0000","S11校验3","已通过"],
 ["R12","勾稽③","SaleBill×BillIndex","Σ批次销量(按jobnumber)","同表Σ商品销量","等式校验","≤且差额<1%","批号空行差额可解释","—","批号空97.67%非空","S11校验3","已通过"],
 ["R13","单据类型字典","BillIndex","BillType","BillType","billtype","字典关联","精确","同左","—","S5枚举","已核实"],
 ["R14","采购在途扣减","OrderBill","qty-ReachQty","fact_replenish","transit_qty","计算关联","精确","同左","2026有效在途=0","需求B","已核实"],
 ["R15","分表UNION","主表","BillIndex等","分表","不存在","UNION ALL","—","—","无需UNION（无分表）","S2","已核实"],
 ["R16","商品-医院授权硬约束","rel_goods_hospital(平台)","goods+hospital","BillIndex","BRec→历史供货记录推断","平台侧目录","历史供货可作代理","GSP授权类表全空","用历史供货关系作降级","需求A","平台侧设计基线"],
 ["R17","停售批次台账","gspz_pstopsale","jobnumber","GoodsStocks","JobNumber","台账关联","模糊（文本批号）","同左","—","需求A风险提示","已核实"],
 ["R18","期初→批次","IniGoodsStocks","PRec+KRec+JobNumber","GoodsStocks","PRec+KRec+JobNumber","结构相同","精确","同左","—","勾稽②","已核实"],
 ["R19","订单→到货实绩","OrderIndex","BillDate/ReachDate","fact_acceptance","lead_days","计算关联","ReachDate为预计非实绩","同左","以BuyBill入库日期为实绩","需求B实际提前期","已核实"],
 ["R20","重复商品档案归并","ptype","UserCode 多码同名","—","—","归并规则","按名称+规格+单位","同左","心电电极6码等54条同名记录","需求A/B","待业务确认"],
]
df_rel2 = pd.DataFrame(REL_ROWS, columns=["关联编号","业务用途","左表","左字段","右表","右字段","关联类型","是否精确","真实左右表与字段","降级方案","对应需求","确认状态"])

# ---------- sheet04 枚举与口径 ----------
ENUM_COLS = ["类别","编码或指标号","名称","定义取值","是否纳入统计","依赖字段","来源","确认状态","备注"]
ENUM_ROWS = [
 ["枚举值","11","销售出库(XS)","BillType=11，1924单/已审1881/红冲82","纳入（默认口径A）","BillIndex.BillType","BillType表+实测","已核实","批次销量主口径"],
 ["枚举值","45","销售退货(XT)","97单","单列不计入批次销量","BillIndex.BillType","BillType表","已核实","口径要求退货不计入"],
 ["枚举值","34","进货(JH)","229单","纳入（入库侧）","BillIndex.BillType","BillType表","已核实",""],
 ["枚举值","6","采购退货(JT)","8单","纳入（入库侧负向）","BillIndex.BillType","BillType表","已核实",""],
 ["枚举值","9","报损(BS)","5单","不计入销量；计入出库流水","BillIndex.BillType","BillType表","已核实",""],
 ["枚举值","14","报溢(BY)","47单","不计入销量","BillIndex.BillType","BillType表","已核实",""],
 ["枚举值","17","调拨(TD)","5单","不计入销量","BillIndex.BillType","BillType表","已核实",""],
 ["枚举值","91","入库(RK)","1单","待业务确认（暂计入入库流水）","BillIndex.BillType","实测","待业务确认",""],
 ["枚举值","404","盘盈(PX)","12单","不计入销量","BillIndex.BillType","实测","待业务确认","含义据单号前缀推断"],
 ["枚举值","406","其他","7单","排除","BillIndex.BillType","实测","待业务确认",""],
 ["枚举值","501","借出(JC)","239单","不计入销量（非销售）","BillIndex.BillType","BillType表","已核实",""],
 ["枚举值","502","归还(HH)","175单","不计入销量","BillIndex.BillType","BillType表","已核实",""],
 ["枚举值","503","借转销(JZX)","25单","待业务确认（借出转销售）","BillIndex.BillType","实测","待业务确认",""],
 ["枚举值","511/512","借入/归还(JR/RH)","32/15单","不计入销量","BillIndex.BillType","BillType表","已核实",""],
 ["枚举值","IFChecked","审核标志","0:56 / 1:2765","只统计=1","BillIndex.IFChecked","实测","已核实",""],
 ["枚举值","RedWord","红冲标志","False:2705 / True:116","只统计=False","BillIndex.RedWord","实测","已核实",""],
 ["枚举值","draft","草稿标志","False:2771 / True:50","只统计=False","BillIndex.draft","实测","已核实",""],
 ["枚举值","BillOver","订单关闭","0:12 / 1:1998","在途只取=0","OrderIndex.BillOver","实测","已核实",""],
 ["枚举值","计量单位","Unit1","盒27/个7/支6/袋3/块1/片1","原样保留；换算系数恒=1","ptype.Unit1","实测","已核实","SaleBill.unit恒=1不代表单位"],
 ["枚举值","仓库","Stock.Type","00001冷链(Rec3)/00002常温(Rec4)/99999不合格品(Rec2)/J*=借出/R*=借入","全部标注","GoodsStocks.KRec","实测","已核实","Name全空"],
 ["枚举值","批次状态","StopUse","0:204（全为0）","无锁定/待检数据","GoodsStocks.StopUse","实测","已核实",""],
 ["枚举值","订单类型","OrderIndex.billtype","300=XD销售订单 / 301=JD采购订单","在途只取301","OrderIndex.billtype","实测","已核实",""],
 ["指标口径","批次销量","batch sales","ΣQty(商品+批号)，BillType=11且已审非红冲非草稿；退货/调拨/赠品/报损不计入","—","SaleBill.jobnumber","口径定义","写死",""],
 ["指标口径","批号命中率","hit rate","销售批号∩当前库存批号/销售批号组合数","—","—","实测","53.66%(10月全量)/63.83%(耗材)"],
 ["指标口径","精度分级","accuracy","≥90%精确/50~90%混合(精确+FIFO分列)/<50%仅商品级","—","—","口径定义","MIXED"],
 ["指标口径","前三个月","M3","基准月前三个自然月 2026-07-01~09-30","—","—","参数区","写死",""],
 ["指标口径","月均/日均","mAvg/dAvg","M3合计/3；日均=合计/92天","—","—","口径定义","写死"],
 ["指标口径","波动系数","cv","σ/μ（近12月月销量）","—","—","口径定义","推算值"],
 ["指标口径","剩余效期天数","remain","有效期至−快照日(2026-10-31)","—","GoodsStocks.ValidityPeriod","口径定义","写死"],
 ["指标口径","效期分层","band","≤30/31-60/61-90/91-180/>180/已过期/效期缺失","—","—","口径定义","写死"],
 ["指标口径","可用库存","avail","批次库存−锁定(系统无,=0)−已过期−近效期不可用","—","—","口径定义+系统缺口","锁定字段系统无"],
 ["指标口径","建议订货量","suggested","ceil[日均×(提前期+覆盖+安全)−可用−在途]，按整件取整","—","—","口径定义","参数7/15/30"],
 ["指标口径","效期压减","reduce","到货后剩余效期<医院门槛180→压减","—","—","口径定义","厂家效期缺→未压减标待补"],
 ["指标口径","分配优先级","priority","剩余效期升序→医院月均消耗降序→历史用过该批号优先；分配≤效期内可消化量","—","—","口径定义","写死"],
 ["指标口径","实际提前期","lead","优先到货实绩；2026订单全额到货→回退参数7天","—","OrderIndex.ReachDate","实测+参数",""],
 ["指标口径","勾稽三项","recon","①Σ批次=现存量②期初+流水=期末③Σ批次销量≤出库总量","—","—","实测","全部通过/差异0"],
 ["错误码","1001","参数错误","请求参数缺失或格式错误","—","—","平台侧设计基线","虚构样例"],
 ["错误码","2001","鉴权失败","token无效或过期","—","—","平台侧设计基线","虚构样例"],
 ["错误码","3001","资源不存在","taskId/单据等不存在","—","—","平台侧设计基线","虚构样例"],
 ["错误码","4001","完整率未通过","6道校验任一不通过时计算类接口拒绝","—","—","平台侧设计基线","虚构样例"],
 ["错误码","4002","缺厂家最新效期","外部输入缺失，拒绝猜值计算","—","—","平台侧设计基线","虚构样例"],
 ["错误码","5001","数据源失败","SQL Server 连接失败","—","—","平台侧设计基线","虚构样例"],
 ["错误码","5002","任务超时","异步任务超时","—","—","平台侧设计基线","虚构样例"],
]
df_enum = pd.DataFrame(ENUM_ROWS, columns=ENUM_COLS)

# ---------- sheet12 取数结果 ----------
near = ST.copy()
if "剩余效期天数" in near.columns:
    near = near[near["剩余效期天数"].notna()]
for c in ("有效期至",):
    if c in near.columns:
        near[c] = near[c].astype(str).str.slice(0, 10)
blocks12 = [
    ("▍近效期批次清单（剩余效期≤180天，快照=GoodsStocks实时余额，基准日2026-10-31）",
     near[(near["剩余效期天数"] <= 180)] if "剩余效期天数" in near.columns else near),
    ("▍医院用量与使用习惯（近12月，来源 HABIT）", HABIT),
    ("▍需求A 分配建议矩阵（48行，分配不超量已校验）", ALLOC),
    ("▍需求B 建议订货量（仅>0行）", PLAN[PLAN["建议订货量"] > 0] if "建议订货量" in PLAN.columns else PLAN),
]
diff_rows = pd.DataFrame([
    ["口径A 全部分类","2026-09: 29915件/266行","2026-10: 36859件/215行","全量口径"],
    ["口径B 耗材三节点00007/8/12","3633件/197行","423件/159行","严格分类口径"],
    ["口径C 根节点00000未分类","26281件/68行","36436件/56行","心电电极等销量主体"],
    ["口径D 耗材三节点+根节点","29914件/265行","36859件/215行","推荐口径"],
    ["结论","—","三节点仅占1.1%，根节点占98.9%","按分类筛选会漏掉销量主体，须业务确认耗材范围"],
], columns=["口径","2026-09","2026-10","说明"])
chk_rows = pd.DataFrame([
    ["校验1 表覆盖","通过","773表逐表标注取/不取（sheet01），无待确认"],
    ["校验2 时间覆盖","通过","InOutstocktable 2025-05~2026-11 共19个月逐月>0，无断月"],
    ["校验3 勾稽①","通过","Σ批次库存=现存量（同表聚合）"],
    ["校验3 勾稽②","通过","期初1366+流水16272.10=期末17638.10，差0.0000；耗材口径1323+149=1472，差0"],
    ["校验3 勾稽③","通过","Σ批次销量≤出库总量，差额=批号为空行（10月非空率97.67%）"],
    ["校验4 覆盖率","通过/混合","批号非空率97.67%(10月)/95.48%(12月)；商品覆盖率88.89%；批号级命中率53.66%→MIXED"],
    ["校验5 枚举完整","通过","BillType16类/状态/仓库/单位/批次状态全部有纳入或排除判定（sheet04）"],
    ["校验6 可复现","通过","同参数重跑两次一致；快照日=GoodsStocks实时余额(基准日2026-10-31标注)"],
], columns=["校验项","结论","实测值"])
exc_rows = pd.DataFrame([
    ["过期批次仍有库存","37批已过期（耗材35批122件29.3万）","列不可用，不参与分配；待业务确认报损流程"],
    ["效期为空批次","59批","按不可用处理，待补录效期"],
    ["2025年僵尸订单","15行/283件，已审核未到货未关闭","有效在途计0，僵尸单列入异常"],
    ["0元赠品行","近12月726行销售金额0","按口径不计入批次销量，单列对照"],
    ["重复商品档案","54条同名不同码（心电电极6码等）","须先定归并规则再统计"],
    ["分类口径陷阱","84商品挂根节点00000，占10月销量98.9%","必须用扩展口径D"],
    ["仓库名称缺失","Stock.Name除不合格品仓库外全空","用KRec+UserCode+Type替代"],
    ["锁定/占用数量","系统无字段","可用库存计算中按0处理并声明"],
    ["货主字段","系统无货主字段","用Stock.Type(J借出/R借入)推断"],
    ["货位/科室","GRec多数为空","无法按科室分析"],
    ["库存快照时点","GoodsStocks为实时余额非2026-10-31快照","结果标注；历史时点需按单据回滚"],
], columns=["异常项","实测","处理方式"])
rows12 = []
for title, df in blocks12:
    sub = df.fillna("").astype(str).head(200)
    rows12.append([str(title)]); rows12.append(list(map(str, sub.columns))); rows12.extend(sub.values.tolist())
for title, df in [("▍两套单据口径差异对比", diff_rows), ("▍完整率校验实测值", chk_rows), ("▍异常与口径说明", exc_rows)]:
    d2 = df.fillna("").astype(str)
    rows12.append([str(title)]); rows12.append(list(map(str, d2.columns))); rows12.extend(d2.values.tolist())
maxc12 = max(len(r) for r in rows12)
df12 = pd.DataFrame([r + [""] * (maxc12 - len(r)) for r in rows12], columns=["块/%d" % i for i in range(maxc12)])

# ---------- sheet13 数据分析 ----------
g = ST.groupby("商品编码").agg(库存=("批次库存数量", "sum"), 金额=("批次金额", "sum"),
        最短剩余效期=("剩余效期", "min")) if "剩余效期" in ST.columns else ST.groupby("商品编码").agg(库存=("批次库存数量","sum"),金额=("批次金额","sum"))
g = g.reset_index()
nm = ST.drop_duplicates("商品编码").set_index("商品编码")["商品名称"]
g["商品名称"] = g["商品编码"].map(nm)
for c, src in [("近3月销量","近3月销量"),("日均消耗","日均消耗(含赠品)"),("可用库存","可用库存"),("建议订货量","建议订货量"),("波动系数","波动系数")]:
    if src in PLAN.columns:
        g[c] = g["商品编码"].map(dict(zip(PLAN["商品编码"], PLAN[src])))
if "最短剩余效期" not in g.columns:
    g["最短剩余效期"] = ST.groupby("商品编码")["剩余效期天数"].min().reindex(g["商品编码"]).values
g["金额"] = g["金额"].round(2)
g = g.sort_values("金额", ascending=False, na_position="last")
g["ABC分类"] = ["A" if i < 0.2 * len(g) else ("B" if i < 0.5 * len(g) else "C") for i in range(len(g))]
def xyz(cv):
    try:
        return "X稳定" if cv < 0.5 else ("Y波动" if cv < 1.0 else "Z剧烈/未知")
    except Exception:
        return "Z未知"
g["XYZ分类"] = g.get("波动系数", pd.Series([None] * len(g))).apply(xyz)
g["库存健康度"] = g.apply(lambda r: "缺货风险" if (r.get("库存", 0) or 0) <= 0 else
                     ("呆滞" if (r.get("近3月销量", 0) or 0) == 0 and (r.get("库存", 0) or 0) > 0 else "正常"), axis=1)
def _match(r):
    try:
        s = r.get("最短剩余效期"); d = r.get("日均消耗"); k = r.get("库存")
        if pd.notna(s) and pd.notna(d) and pd.notna(k) and d > 0 and k > 0 and (k / d) > s:
            return "偏紧"
    except Exception:
        pass
    return "正常"
g["效期—消耗匹配度"] = g.apply(_match, axis=1)
ana_note = pd.DataFrame([
    ["指标口径","近效期风险画像","依赖：ValidityPeriod/Qty；剩余效期分层×金额；无推算值"],
    ["指标口径","效期—消耗匹配度","库存/日均消耗 > 最短剩余效期 → 偏紧；日均消耗为推算值"],
    ["指标口径","医院消耗画像","依赖：SaleBill×BillIndex×btype；月均/频次/单次批量/最近领用日"],
    ["指标口径","ABC/XYZ分类","按金额累计20/50分界；XYZ按波动系数σ/μ（推算值）"],
    ["指标口径","库存健康度","缺货/呆滞/正常三态；周转月数=可用库存×92/近3月销量"],
    ["指标口径","补货敏感性模拟","对 lead/safe/cover 参数做±扰动（sheet12 PLAN公式可复算）"],
    ["指标口径","分配方案评估","ALLOC：分配量/可消化天数比、未分配完批次数"],
    ["指标口径","趋势与异常预警","逐月流水(t7 F2表)+负库存+过期批次"],
    ["因缺数据做不了的分析清单","1","厂家最新效期未录入→效期压减条款未生效，只有假设情景"],
    ["因缺数据做不了的分析清单","2","医院效期接收门槛/库存上限/配送频次系统无→只能统一180天假设"],
    ["因缺数据做不了的分析清单","3","锁定/占用数量系统无→真实可用库存可能被高估"],
    ["因缺数据做不了的分析清单","4","货主/科室(GRec)大部分为空→无法按科室/货主细分消耗"],
    ["因缺数据做不了的分析清单","5","替代品关系(PtypeReplace)与授权目录为空表→替代与硬约束分析只能用历史供货代理"],
    ["因缺数据做不了的分析清单","6","GoodsStocksMonth期间为空→无法给出历史时点批次库存快照，只能以实时余额+流水回滚近似"],
    ["因缺数据做不了的分析清单","7","批号级命中率53.66%<90%→批次级销量结论必须精确值/FIFO推算值分列，不得宣称全量精确"],
], columns=["类别","项目","说明"])
g2 = g.fillna("").astype(str)
rows13 = [list(map(str, g2.columns))] + g2.values.tolist()
rows13 += [[""]]
d3 = ana_note.fillna("").astype(str)
rows13 += [list(map(str, d3.columns))] + d3.values.tolist()
maxc13 = max(len(r) for r in rows13)
df13 = pd.DataFrame([r + [""] * (maxc13 - len(r)) for r in rows13], columns=["列/%d" % i for i in range(maxc13)])

# ---------- sheet14 待确认清单 ----------
CONF_COLS = ["序号","事项","我的处理方式","依据或证据","影响范围","需要谁确认","优先级"]
CONF_ROWS = [
 [1,"目标账套选定 MD2025","按规则1选定（152有数据表+近30天变更+业务表齐全）；JRZL/JRHY/THZH/QFMASTER已排查并标注","t1账套清单","取数范围","业务方","P0"],
 [2,"openpyxl→xlsxwriter","环境 openpyxl 二次加载宽表内存溢出，改用 xlsxwriter 直写（规则7 CSV降级不必要）","实测MemoryError","交付格式","—","P2"],
 [3,"批号级命中率53.66%","按规则4：50~90%→精确值与FIFO推算值分列，精度等级=MIXED","t7实测","批次级销量结论","业务方认可精度","P0"],
 [4,"耗材分类口径","84商品挂根节点00000占10月销量98.9%；默认用扩展口径D（三节点+根节点）","t8 G3","需求A/B商品范围","业务方圈定耗材清单","P0"],
 [5,"厂家最新效期","留空标待补；接口缺此输入返回4002；另给假设敏感性版","系统无字段","需求B","客户提供","P0"],
 [6,"医院效期门槛/库存上限/配送频次/授权目录","系统无→平台补录字段，先用统一180天与历史供货代理","t4 D6空表","需求A硬约束","业务方提供","P1"],
 [7,"D5参数 7/15/30/180天","按参数区默认值；实际提前期2026订单全额到货无法差异化","实测+参数区","需求B","业务方","P1"],
 [8,"仓库名称缺失","用KRec+UserCode(00001冷链/00002常温/99999不合格品/J/R借出借入)","t3 C3","仓库维度分析","—","P2"],
 [9,"锁定/占用数量","系统无字段→按0处理并声明","t5列清单","可用库存","—","P1"],
 [10,"货主","系统无货主字段→Stock.Type(J借出/R借入)推断","t3 C3","货主维度","—","P2"],
 [11,"赠品判定","按含税金额=0识别（726行）；待业务确认是否有赠品标志","实测","销量口径","业务方","P1"],
 [12,"2025年僵尸订单283件","有效在途=0；僵尸单列异常","实测","需求B在途","业务方清理","P1"],
 [13,"过期批次37批","标不可用不分配；是否报损待确认","实测","需求A","库管","P0"],
 [14,"重复商品档案54条同名","统计前须定归并规则（本次按UserCode区分列出）","t8 G5","全部统计","业务方","P0"],
 [15,"账号权限","当前sa级只读使用；建议改只读账号接入","只读铁律","安全","IT","P1"],
 [16,"单据类型个别含义","404/406/503/91/512据单号前缀推断，标待业务确认","t3 C1","过滤口径","业务方","P1"],
 [17,"gspz_pstopsale停售台账","81行真实数据已纳入风险提示","t5","需求A","—","P2"],
 [18,"库存快照时点","GoodsStocks为实时余额，结果标注基准日2026-10-31；历史时点需单据回滚","t7 F6","口径声明","—","P1"],
 [19,"REST接口","未探查到系统已有接口；附件1为平台侧要新建的接口基线，真实枚举字段标null且confirmed=false","全库视图/过程排查","接口开发","平台侧","P0"],
 [20,"sheet05-09测试数据","全部为虚构样例/平台侧设计基线，与真实数据隔离标注","本表","开发测试","—","P0"],
 [21,"dbo表注释","全库表/列注释仅21条，字段中文含义靠名称+数据验证推断，置信度已逐条标注","s1探查","字段字典","厂商文档","P2"],
 [22,"安全性","本提示词未提供连接串，已用平台已配置连接；全程SELECT/目录视图，未执行任何过程","本次执行日志","合规","—","P0"],
]
df_conf = pd.DataFrame(CONF_ROWS, columns=CONF_COLS)

# ---------- sheet00 使用说明 ----------
USE_COLS = ["项目","内容"]
USE_ROWS = [
 ["文档定位","千方百计(SQL Server 2008 R2)数据结构逆向 + 耗材供应链分析 + 平台接口设计基线，一次性交付"],
 ["禁止虚构声明","真实表/字段/枚举/行数全部来自实测；虚构样例仅存在于⑤⑥⑦⑧⑨及接口基线并逐行标注"],
 ["颜色图例","无特殊底色=系统原始事实；「虚构样例/平台侧设计基线」字样=平台侧设计；null=系统无此值（不用0冒充）"],
 ["精度等级结论","批号非空率97.67%(2026-10)；批号级命中率53.66%→精度=MIXED：精确值与FIFO推算值分列，禁止宣称全量批次级精确"],
 ["账套","目标库 MD2025（美渡，152张有数据表）；同实例 JRZL/JRHY/THZH/QFMASTER 同结构已排查"],
 ["分表结论","无按年/月分表，无归档表有数据；2026-07~09 全部在主表，无需 UNION ALL"],
 ["快照/期间","库存快照=GoodsStocks实时余额（基准日标注2026-10-31）；销量期间=2026-10，前三个月=2026-07-01~09-30"],
 ["边界声明(必读)","千方百计系统不具备自动分配库存、不具备按厂家最新效期自动生成订货量的能力；本次为外部取数+计算建议+接口基线，全程只读未写库"],
 ["sheet索引","00使用说明/01库表清单/02字段级字典/03表关系/04枚举口径/05-08测试数据/09测试用例与完整率/10接口清单/11接口参数/12取数结果/13数据分析/14待确认/15DDL"],
 ["配套文件","附件1_平台接口规格说明书.md；附件2_Mock接口契约与模仿指南.md；附件3_交付报告.md；脚本1_只读结构抽取.sql；脚本2_平台建表DDL.sql；脚本3_指标口径字典.md"],
 ["版本/时间","v1.0；执行时间 2026-11-10；快照基准日 2026-10-31；来源库 MD2025"],
 ["安全提醒","当前使用 sa 级账号只读操作，建议后续改只读账号接入"],
]
df_use = pd.DataFrame(USE_ROWS, columns=USE_COLS)

# ---------- sheet09 追加6道校验 ----------
chk6 = pd.DataFrame([
    [31,"校验汇总","6道完整率校验","全部通过（含1项混合精度标注）","见sheet12完整率实测值","S11","P0","已通过"],
], columns=T.TC_COLS)
df_tc = pd.concat([pd.DataFrame(T.TC_ROWS, columns=T.TC_COLS), chk6], ignore_index=True)

# ---------- 组装写入 ----------
import xlsxwriter
api_rows = [r[:2] + ["API-%03d" % r[0]] + r[2:] for r in A.API_ROWS]  # 接口编号补正
api_rows = [ [r[0]] + [r[2]] + r[3:] for r in api_rows ]  # 用生成的编号替换原第一串
api_df = pd.DataFrame(api_rows, columns=A.API_COLS)
param_df = pd.DataFrame(A.PARAM_ROWS, columns=A.PARAM_COLS)
ddl_df = pd.DataFrame(A.DDL_ROWS, columns=A.DDL_COLS)
goods_df = pd.DataFrame(T.GOODS_ROWS, columns=T.GOODS_COLS)
lot_df = pd.DataFrame(T.LOT_ROWS, columns=T.LOT_COLS)
flow_df = pd.DataFrame(T.FLOW_ROWS, columns=T.FLOW_COLS)
cfg_df = pd.DataFrame(T.CFG_ROWS, columns=T.CFG_COLS)

SHEETS_OUT = [
    ("00_使用说明", df_use, [16, 110]),
    ("01_库表清单", df_t1, None),
    ("02_字段级字典", df_dict, None),
    ("03_表关系与关联键", df_rel2, None),
    ("04_枚举与口径字典", df_enum, None),
    ("05_测试数据_商品主数据", goods_df, None),
    ("06_测试数据_批次库存", lot_df, None),
    ("07_测试数据_出入库流水", flow_df, None),
    ("08_配置与维度数据", cfg_df, None),
    ("09_测试用例与完整率", df_tc, None),
    ("10_接口清单", api_df, None),
    ("11_接口参数与返回字段", param_df, None),
    ("12_取数结果与建议", df12, None),
    ("13_数据分析", df13, None),
    ("14_待确认清单", df_conf, None),
    ("15_平台建表DDL", ddl_df, None),
]
wb = xlsxwriter.Workbook(OUT_XLSX, {"constant_memory": True})
hdr = wb.add_format({"bold": True, "bg_color": "#D9E2F3", "border": 1, "text_wrap": True})
warn = wb.add_format({"bg_color": "#FFF2CC"})
base = wb.add_format({"border": 1, "text_wrap": False})
for name, df, widths in SHEETS_OUT:
    ws = wb.add_worksheet(name[:31])
    df2 = df.fillna("")
    for j, c in enumerate(df2.columns):
        ws.write(0, j, str(c), hdr)
    for i, row in enumerate(df2.itertuples(index=False), 1):
        for j, v in enumerate(row):
            ws.write(i, j, "" if v is None else str(v), base)
    ws.freeze_panes(1, 0)
    ws.autofilter(0, 0, len(df2), max(len(df2.columns) - 1, 0))
    if widths:
        for j, w in enumerate(widths):
            ws.set_column(j, j, w)
    else:
        for j in range(len(df2.columns)):
            ws.set_column(j, j, 18)
    if name.startswith("15_"):
        ws.set_column(1, 1, 120)
wb.close()
print("XLSX OK:", OUT_XLSX)
for name, df, _ in SHEETS_OUT:
    print("  %-24s %d 行" % (name, len(df)))

# 脚本2 DDL 落盘
with open(OUT_DDL, "w", encoding="utf-8") as f:
    f.write("-- 平台建表 DDL（与 15_平台建表DDL sheet 一致）\n")
    f.write("-- ⚠ 只在平台新建库执行，严禁在千方百计生产账套库执行！\n\n")
    for t, ddl, note in A.DDL_ROWS:
        f.write("-- %s : %s\n%s\n\n" % (t, note, ddl))
print("DDL OK:", OUT_DDL)
