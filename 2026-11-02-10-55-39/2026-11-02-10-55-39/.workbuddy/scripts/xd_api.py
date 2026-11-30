# -*- coding: utf-8 -*-
"""静态内容：接口清单(28)、接口参数与返回字段、平台建表 DDL（19张表）——平台侧设计基线"""

API_COLS = ["序号","接口编号","接口名称","Method","请求地址","用途","对应数据域","对应需求",
            "鉴权","分页","幂等","主要请求参数","返回data结构","主要错误码","状态","备注"]
def _api(no, code, name, method, path, use, dom, req, auth, page, idem, params, ret, err, status, note):
    return [no, code, name, method, path, use, dom, req, auth, page, idem, params, ret, err, status, note]

API_ROWS = [
    _api(1,"GET /api/v1/health","健康检查","GET","/api/v1/health","服务存活探测","公共","—","无","否","幂等","无","{status,version,snapshotDate}","—","待开发","平台侧设计基线"),
    _api(2,"POST /api/v1/auth/token","获取令牌","POST","/api/v1/auth/token","客户端换取Bearer Token","公共","—","AppKey+Secret","否","否","appKey,secret,nonce,timestamp","{token,expiresIn}","1001,2001","待开发","平台侧设计基线"),
    _api(3,"GET /api/v1/meta/databases","账套库清单","GET","/api/v1/meta/databases","列出业务账套库及选定理由","D12元数据","—","是","否","幂等","无","{items:[{db,tables,activeAccounts,selected,reason}]}","—","待开发","平台侧设计基线"),
    _api(4,"GET /api/v1/meta/tables","表清单","GET","/api/v1/meta/tables","表级字典：行数/主键/分表标记","D12","—","是","是","幂等","db,keyword,page,pageSize","分页items:表字典","1001","待开发","平台侧设计基线"),
    _api(5,"GET /api/v1/meta/columns","字段清单","GET","/api/v1/meta/columns","字段级字典（sheet02同源）","D12","—","是","是","幂等","db,table,page","分页items:字段字典","1001,3001","待开发","平台侧设计基线"),
    _api(6,"GET /api/v1/meta/enums","枚举字典","GET","/api/v1/meta/enums","单据类型/状态/单位等枚举","D12","—","是","是","幂等","category,page","分页items:枚举项","1001","待开发","平台侧设计基线"),
    _api(7,"GET /api/v1/meta/profile","数据画像与完整率","GET","/api/v1/meta/profile","6道校验结果与画像","D12","S11","是","否","幂等","db","{checks,coverage,precisionLevel}","4001","待开发","完整率未过返回4001"),
    _api(8,"GET /api/v1/goods","商品主数据同步","GET","/api/v1/goods","D1商品字典增量/全量","D1","—","是","是","幂等","updatedAt,category,page","分页items:商品","1001","待开发","平台侧设计基线"),
    _api(9,"GET /api/v1/hospitals","医院主数据同步","GET","/api/v1/hospitals","D4医院档案","D4","—","是","是","幂等","updatedAt,page","分页items:医院","1001","待开发","平台侧设计基线"),
    _api(10,"GET /api/v1/suppliers","供应商主数据同步","GET","/api/v1/suppliers","D11供应商档案","D11","—","是","是","幂等","updatedAt,page","分页items:供应商","1001","待开发","平台侧设计基线"),
    _api(11,"GET /api/v1/authorizations","商品-医院授权目录","GET","/api/v1/authorizations","D9供货授权（硬约束）","D9","需求A","是","是","幂等","goodsCode,hospitalCode,page","分页items:授权项","1001","待开发","真实系统无此目录→4001降级声明"),
    _api(12,"GET /api/v1/stock/lots","批次库存查询","GET","/api/v1/stock/lots","D2批次库存+效期分层","D2","需求A/B","是","是","幂等","snapshotDate,goodsCode,shelfBand,page","分页items:批次","1001","待开发","平台侧设计基线"),
    _api(13,"GET /api/v1/stock/snapshot","现存量快照","GET","/api/v1/stock/snapshot","D7现存量+时间戳","D7","S8","是","否","幂等","snapshotDate","{snapshotDate,items}","1001","待开发","快照日必标"),
    _api(14,"GET /api/v1/flow/inout","出入库全流水","GET","/api/v1/flow/inout","D7全类型出入库流水","D7","S8","是","是","幂等","billTypes,start,end,page","分页items:流水","1001","待开发","平台侧设计基线"),
    _api(15,"GET /api/v1/purchase/orders","采购订单与在途","GET","/api/v1/purchase/orders","D6在途","D6","需求B","是","是","幂等","status=open,page","分页items:订单","1001","待开发","平台侧设计基线"),
    _api(16,"GET /api/v1/purchase/acceptances","到货验收","GET","/api/v1/purchase/acceptances","D11到货实绩→实际提前期","D11","需求B","是","是","幂等","start,end,page","分页items:验收","1001","待开发","平台侧设计基线"),
    _api(17,"GET /api/v1/analysis/batch-sales","批次销量","GET","/api/v1/analysis/batch-sales","批次级销量（含精度分级）","D3","需求A/B","是","是","幂等","month,goodsCode,accuracy,page","分页items+batchNoHitRate+accuracyLevel+checks","1001","待开发","关键口径接口"),
    _api(18,"GET /api/v1/analysis/sales-summary","前三月销量与月均","GET","/api/v1/analysis/sales-summary","月均/日均/波动/连续月数","D3","需求B","是","是","幂等","baseMonth,goodsCode","{items:{m3,mAvg,dAvg,maxMonth,cv,consecutiveMonths}}","1001","待开发","平台侧设计基线"),
    _api(19,"GET /api/v1/analysis/hospital-usage","医院用量与使用习惯","GET","/api/v1/analysis/hospital-usage","近6/12月医院画像","D3/D4","需求A","是","是","幂等","hospitalCode,goodsCode,months","分页items:用量画像","1001","待开发","平台侧设计基线"),
    _api(20,"GET /api/v1/analysis/near-expiry","近效期批次清单","GET","/api/v1/analysis/near-expiry","按分层列近效期批次","D2","需求A","是","是","幂等","snapshotDate,bands","分页items:批次+剩余效期","1001","待开发","平台侧设计基线"),
    _api(21,"POST /api/v1/allocation/suggest","近效期分配建议","POST","/api/v1/allocation/suggest","需求A：生成分配矩阵","D2/D3/D9","需求A","是","否","按requestId幂等","snapshotDate,bands,constraints","{items,boundary,assumptions}","1001,4001","待开发","带边界声明"),
    _api(22,"GET /api/v1/allocation/results","分配结果查询","GET","/api/v1/allocation/results","需求A结果回查","需求A","需求A","是","是","幂等","taskId,page","分页items:分配行","1001,3001","待开发","平台侧设计基线"),
    _api(23,"POST /api/v1/config/replenish-params","补货参数录入","POST","/api/v1/config/replenish-params","D5参数+厂家最新效期外部录入","D5","需求B","是","否","按requestId幂等","leadDays,safeDays,coverDays,factoryShelfMap","{saved,invalidItems}","1001,4002","待开发","缺必填返回4002"),
    _api(24,"POST /api/v1/replenishment/calc","建议订货量计算","POST","/api/v1/replenishment/calc","需求B：计算订货量","D2/D3/D5/D6","需求B","是","否","按requestId幂等","baseMonth,params","{items,boundary,formula,assumptions}","1001,4001,4002","待开发","缺厂家效期返回4002"),
    _api(25,"GET /api/v1/replenishment/results","建议订货量查询","GET","/api/v1/replenishment/results","需求B结果回查","需求B","需求B","是","是","幂等","taskId,page","分页items:订货行","1001,3001","待开发","平台侧设计基线"),
    _api(26,"GET /api/v1/reports/export","报表导出","GET","/api/v1/reports/export","报表导出xlsx","报表","—","是","否","幂等","reportType,month,format","文件流","1001,5002","待开发","平台侧设计基线"),
    _api(27,"POST /api/v1/jobs/monthly/trigger","月度任务触发","POST","/api/v1/jobs/monthly/trigger","每月20号前自动统计触发","任务","需求B","是","否","按requestId幂等","baseMonth,db","{taskId,status}","1001,5002","待开发","平台侧设计基线"),
    _api(28,"GET /api/v1/jobs/{taskId}","任务状态查询","GET","/api/v1/jobs/{taskId}","异步任务状态","任务","—","是","否","幂等","taskId","{taskId,status,progress,resultUrl}","1001,3001","待开发","平台侧设计基线"),
]

# 接口参数与返回字段（每接口至少1请求行+1返回行）
PARAM_COLS = ["序号","接口编号","方向","位置","字段路径","字段名","类型","必填或默认","说明","示例值","备注"]
def _p(no, api, d, loc, path, name, typ, req, desc, ex, note="平台侧设计基线"):
    return [no, api, d, loc, path, name, typ, req, desc, ex, note]
PARAM_ROWS = []
_pid = 0
def _add(api, rows):
    global _pid
    for r in rows:
        _pid += 1
        PARAM_ROWS.append(_p(_pid, api, *r))

_add("GET /api/v1/health", [("返回","data","data.status","status","string","否","服务状态","UP",""),("返回","data","data.snapshotDate","snapshotDate","string","否","当前库存快照日","2026-10-31","")])
_add("POST /api/v1/auth/token", [("请求","body","$.appKey","appKey","string","是","平台分配的应用标识","QF_PLATFORM",""),("请求","body","$.secret","secret","string","是","签名密钥","***",""),("返回","data","data.token","token","string","否","Bearer令牌","eyJhbGciOi...",""),("返回","data","data.expiresIn","expiresIn","int","否","有效期秒","7200","")])
_add("GET /api/v1/meta/databases", [("返回","data","data.items[].db","db","string","否","库名","MD2025",""),("返回","data","data.items[].selected","selected","boolean","否","是否选定账套","true","")])
_add("GET /api/v1/meta/tables", [("请求","query","db","db","string","是","账套库","MD2025",""),("请求","query","page","page","int","否","默认1","1",""),("返回","data","data.items[].tableName","tableName","string","否","真实表名","ptype",""),("返回","data","data.total","total","int","否","总数","152","")])
_add("GET /api/v1/meta/columns", [("请求","query","table","table","string","是","表名","SaleBill",""),("返回","data","data.items[].realColumn","realColumn","string","否","真实字段名","jobnumber","")])
_add("GET /api/v1/meta/enums", [("请求","query","category","category","string","否","枚举类别","billType",""),("返回","data","data.items[].code","code","string","否","枚举编码","11",""),("返回","data","data.items[].name","name","string","否","枚举中文名","销售出库","")])
_add("GET /api/v1/meta/profile", [("返回","data","data.precisionLevel","precisionLevel","string","否","精度等级","MIXED(50~90%)",""),("返回","data","data.checks[].id","checks[].id","int","否","校验编号","3",""),("返回","data","data.checks[].passed","checks[].passed","boolean","否","是否通过","true","")])
_add("GET /api/v1/goods", [("请求","query","updatedAt","updatedAt","string","否","增量游标","2026-11-01 00:00",""),("返回","data","data.items[].goodsCode","goodsCode","string","否","商品编码","01010001",""),("返回","data","data.items[].ifBatchManaged","ifBatchManaged","boolean","否","批号管理标志","true","")])
_add("GET /api/v1/hospitals", [("返回","data","data.items[].hospitalCode","hospitalCode","string","否","医院编码","0200008",""),("返回","data","data.items[].minShelfLife","minShelfLife","int","否","效期接收门槛（平台补录）","180","真实系统无此字段")])
_add("GET /api/v1/suppliers", [("返回","data","data.items[].actualLeadDays","actualLeadDays","int","否","实际提前期（由到货实绩计算）","5","推算值")])
_add("GET /api/v1/authorizations", [("请求","query","goodsCode","goodsCode","string","否","按商品过滤","01010001",""),("返回","data","data.items[].hospitalCode","hospitalCode","string","否","授权医院","H001","")])
_add("GET /api/v1/stock/lots", [("请求","query","snapshotDate","snapshotDate","string","是","快照日","2026-10-31",""),("请求","query","shelfBand","shelfBand","string","否","效期分层","LE30","LE30/31_60/61_90/91_180/GT180"),("返回","data","data.items[].lotNo","lotNo","string","否","批号","29544","null=系统无批号"),("返回","data","data.items[].remainShelfDays","remainShelfDays","int","否","剩余效期天数","151","推算值")])
_add("GET /api/v1/stock/snapshot", [("请求","query","snapshotDate","snapshotDate","string","否","默认基准月期末","2026-10-31",""),("返回","data","data.snapshotDate","snapshotDate","string","否","快照时间戳","2026-10-31","")])
_add("GET /api/v1/flow/inout", [("请求","query","billTypes","billTypes","string","否","单据类型逗号分隔","11,34,45",""),("请求","query","start","start","string","是","开始日期","2026-07-01",""),("返回","data","data.items[].billCode","billCode","string","否","单据号","XS20261009001364","")])
_add("GET /api/v1/purchase/orders", [("请求","query","status","status","string","否","订单状态","open",""),("返回","data","data.items[].transitQty","transitQty","number","否","在途=订购-已到货","12","")])
_add("GET /api/v1/purchase/acceptances", [("返回","data","data.items[].leadDays","leadDays","int","否","实际提前期=到货-下单","5","推算值")])
_add("GET /api/v1/analysis/batch-sales", [("请求","query","month","month","string","是","统计月","2026-10",""),("请求","query","goodsCode","goodsCode","string","否","商品过滤","01010001",""),("返回","data","data.batchNoHitRate","batchNoHitRate","number","否","批号命中率","0.5366",""),("返回","data","data.accuracyLevel","accuracyLevel","string","否","精度等级","MIXED","PRECISE/MIXED/GOODS_ONLY"),("返回","data","data.items[].valueSource","items[].valueSource","string","否","取值来源","RAW","RAW=原始/FIFO=推算值"),("返回","data","data.checks.recon2Passed","checks.recon2Passed","boolean","否","勾稽②是否通过","true","")])
_add("GET /api/v1/analysis/sales-summary", [("请求","query","baseMonth","baseMonth","string","是","基准月","2026-10",""),("返回","data","data.items.mAvg","items.mAvg","number","否","月均销量","141.3",""),("返回","data","data.items.cv","items.cv","number","否","波动系数=σ/μ","0.45","推算值"),("返回","data","data.items.consecutiveMonths","items.consecutiveMonths","int","否","连续领用月数","12","")])
_add("GET /api/v1/analysis/hospital-usage", [("请求","query","months","months","int","否","回溯月数","12",""),("返回","data","data.items[].lastUseDate","items[].lastUseDate","string","否","最近一次领用日期","2026-10-28","")])
_add("GET /api/v1/analysis/near-expiry", [("请求","query","bands","bands","string","否","分层","LE30,31_60",""),("返回","data","data.items[].shelfBand","items[].shelfBand","string","否","分层","LE30","")])
_add("POST /api/v1/allocation/suggest", [("请求","body","$.requestId","requestId","string","是","幂等键","uuid",""),("请求","body","$.snapshotDate","snapshotDate","string","是","快照日","2026-10-31",""),("返回","data","data.boundary","boundary","string","否","边界声明","系统不具备自动分配能力，本结果为建议值",""),("返回","data","data.items[].lotNo","items[].lotNo","string","否","批号","BP31",""),("返回","data","data.items[].hospitalCode","items[].hospitalCode","string","否","建议医院","0200073","")])
_add("GET /api/v1/allocation/results", [("请求","query","taskId","taskId","string","是","任务ID","t-123",""),("返回","data","data.items[].allocatedQty","items[].allocatedQty","number","否","分配数量","30","")])
_add("POST /api/v1/config/replenish-params", [("请求","body","$.factoryShelfMap","factoryShelfMap","object","是","厂家最新效期映射","{\"01010001\":\"2027-06-30\"}","null触发4002"),("返回","data","data.invalidItems","invalidItems","array","否","校验失败项","[]","")])
_add("POST /api/v1/replenishment/calc", [("请求","body","$.baseMonth","baseMonth","string","是","基准月","2026-10",""),("返回","data","data.formula","formula","string","否","公式披露","ceil(dAvg*(lead+cover+safe)-avail-transit)",""),("返回","data","data.boundary","boundary","string","否","边界声明","系统不具备按厂家效期自动生成订货量的能力",""),("返回","data","data.items[].suggestedQty","items[].suggestedQty","int","否","建议订货量","7348","")])
_add("GET /api/v1/replenishment/results", [("请求","query","taskId","taskId","string","是","任务ID","t-456",""),("返回","data","data.items[].reduceReason","items[].reduceReason","string","否","压减原因","到货后剩余效期<180天","null=未压减")])
_add("GET /api/v1/reports/export", [("请求","query","reportType","reportType","string","是","报表类型","allocation",""),("返回","data","data","data","binary","否","xlsx文件流","—","")])
_add("POST /api/v1/jobs/monthly/trigger", [("请求","body","$.baseMonth","baseMonth","string","否","默认上一自然月","2026-10",""),("返回","data","data.taskId","taskId","string","否","任务ID","job-202611",""),("返回","data","data.status","status","string","否","任务状态","ACCEPTED","")])
_add("GET /api/v1/jobs/{taskId}", [("请求","path","taskId","taskId","string","是","任务ID","job-202611",""),("返回","data","data.progress","progress","number","否","进度0-1","1.0",""),("返回","data","data.resultUrl","resultUrl","string","否","结果下载地址","/api/v1/reports/export?...","null=未完成")])

# ============ 平台建表 DDL（19张） ============
DDL_COLS = ["表名","DDL语句","说明"]
DDL_ROWS = [
["dim_goods","CREATE TABLE dim_goods (goods_id BIGINT IDENTITY PRIMARY KEY, goods_code VARCHAR(50) NOT NULL UNIQUE, goods_name NVARCHAR(200), spec NVARCHAR(200), model NVARCHAR(100), category NVARCHAR(100), unit NVARCHAR(20), factory NVARCHAR(200), if_validity CHAR(1), if_batch CHAR(1), validity_days INT, pack_unit NVARCHAR(20), pack_rate DECIMAL(18,4), status NVARCHAR(20), replace_goods_code VARCHAR(50), reg_no NVARCHAR(100), storage_cond NVARCHAR(100), src_db VARCHAR(20), src_table VARCHAR(50), etl_time DATETIME);","D1 商品字典"],
["dim_hospital","CREATE TABLE dim_hospital (hospital_id BIGINT IDENTITY PRIMARY KEY, hospital_code VARCHAR(50) NOT NULL UNIQUE, hospital_name NVARCHAR(200), level_type NVARCHAR(50), area NVARCHAR(100), status NVARCHAR(20), min_shelf_life INT NULL, stock_upper_limit DECIMAL(18,4) NULL, delivery_freq NVARCHAR(50), settlement NVARCHAR(100), src_db VARCHAR(20), etl_time DATETIME);","D4/D10 医院档案（min_shelf_life 等为平台补录字段，真实系统无）"],
["dim_supplier","CREATE TABLE dim_supplier (supplier_id BIGINT IDENTITY PRIMARY KEY, supplier_code VARCHAR(50) NOT NULL UNIQUE, supplier_name NVARCHAR(200), actual_lead_days INT NULL, min_order_qty DECIMAL(18,4) NULL, order_multiple DECIMAL(18,4) NULL, status NVARCHAR(20), etl_time DATETIME);","D11 供应商（actual_lead_days 为推算字段）"],
["dim_date","CREATE TABLE dim_date (date_key INT PRIMARY KEY, cal_date DATE NOT NULL, ym VARCHAR(7), quarter INT, is_workday CHAR(1), is_holiday CHAR(1), is_month_start CHAR(1), is_month_end CHAR(1));","D8 时间维（平台生成，真实系统无节假日表）"],
["dim_category","CREATE TABLE dim_category (category_id BIGINT IDENTITY PRIMARY KEY, type_id VARCHAR(20) NOT NULL, par_id VARCHAR(20), category_name NVARCHAR(100), level INT, is_leaf CHAR(1), src_db VARCHAR(20), etl_time DATETIME);","D9 分类层级"],
["rel_goods_hospital","CREATE TABLE rel_goods_hospital (id BIGINT IDENTITY PRIMARY KEY, goods_code VARCHAR(50), hospital_code VARCHAR(50), valid_from DATE, valid_to DATE NULL, is_authorized CHAR(1));","D9 商品-医院授权（平台侧建目录；真实系统无授权目录表）"],
["rel_goods_replace","CREATE TABLE rel_goods_replace (id BIGINT IDENTITY PRIMARY KEY, source_goods VARCHAR(50), replace_goods VARCHAR(50));","D9 替代品关系（真实系统 PtypeReplace 为空表）"],
["fact_lot_stock","CREATE TABLE fact_lot_stock (id BIGINT IDENTITY PRIMARY KEY, snapshot_date DATE NOT NULL, goods_code VARCHAR(50), lot_no VARCHAR(50) NULL, prod_date DATE NULL, expire_date DATE NULL, stock_qty DECIMAL(18,4), locked_qty DECIMAL(18,4) DEFAULT 0, warehouse_code VARCHAR(50), owner NVARCHAR(100) NULL, price DECIMAL(18,6), amount DECIMAL(18,4), in_date DATETIME, remain_shelf_days AS (DATEDIFF(DAY, snapshot_date, expire_date)), shelf_band VARCHAR(10), src_db VARCHAR(20), etl_time DATETIME);","D2 批次库存"],
["fact_stock_snapshot","CREATE TABLE fact_stock_snapshot (id BIGINT IDENTITY PRIMARY KEY, snapshot_date DATE NOT NULL, goods_code VARCHAR(50), warehouse_code VARCHAR(50), qty DECIMAL(18,4), amount DECIMAL(18,4), etl_time DATETIME);","D7 现存量快照"],
["fact_inout_flow","CREATE TABLE fact_inout_flow (id BIGINT IDENTITY PRIMARY KEY, bill_code VARCHAR(50), bill_type INT, bill_date DATETIME, audit_date DATETIME NULL, if_checked CHAR(1), red_word CHAR(1), hospital_code VARCHAR(50) NULL, goods_code VARCHAR(50), lot_no VARCHAR(50) NULL, qty DECIMAL(18,4), unit NVARCHAR(20), warehouse_code VARCHAR(50), price DECIMAL(18,6), tax_amount DECIMAL(18,4), caliber_tag VARCHAR(30), src_db VARCHAR(20), etl_time DATETIME);","D7 出入库全流水"],
["fact_batch_sales","CREATE TABLE fact_batch_sales (id BIGINT IDENTITY PRIMARY KEY, stat_month VARCHAR(7), goods_code VARCHAR(50), lot_no VARCHAR(50) NULL, hospital_code VARCHAR(50) NULL, sale_qty DECIMAL(18,4), value_source VARCHAR(10) NOT NULL, batch_hit CHAR(1), src_db VARCHAR(20), etl_time DATETIME);","D3 批次销量（value_source: RAW/FIFO）"],
["fact_purchase_order","CREATE TABLE fact_purchase_order (id BIGINT IDENTITY PRIMARY KEY, order_no VARCHAR(50), goods_code VARCHAR(50), ordered_qty DECIMAL(18,4), arrived_qty DECIMAL(18,4), transit_qty DECIMAL(18,4), eta DATE NULL, order_status VARCHAR(20), bill_date DATE, reach_date DATE NULL, lead_days INT NULL, src_db VARCHAR(20), etl_time DATETIME);","D6 在途采购"],
["fact_acceptance","CREATE TABLE fact_acceptance (id BIGINT IDENTITY PRIMARY KEY, order_no VARCHAR(50), arrive_date DATE, accept_qty DECIMAL(18,4), reject_qty DECIMAL(18,4), etl_time DATETIME);","D11 到货验收"],
["cfg_replenish_param","CREATE TABLE cfg_replenish_param (id BIGINT IDENTITY PRIMARY KEY, param_key VARCHAR(50) NOT NULL, param_value VARCHAR(200) NULL, goods_code VARCHAR(50) NULL, valid_from DATE, valid_to DATE NULL, updated_at DATETIME);","D5 补货参数（factory_latest_shelf 为外部录入）"],
["rsr_hospital_usage","CREATE TABLE rsr_hospital_usage (id BIGINT IDENTITY PRIMARY KEY, hospital_code VARCHAR(50), goods_code VARCHAR(50), stat_month VARCHAR(7), use_qty DECIMAL(18,4), use_times INT, avg_batch_qty DECIMAL(18,4), last_use_date DATE NULL, is_est CHAR(1));","医院用量画像汇总"],
["rsr_near_expiry","CREATE TABLE rsr_near_expiry (id BIGINT IDENTITY PRIMARY KEY, snapshot_date DATE, goods_code VARCHAR(50), lot_no VARCHAR(50), expire_date DATE, remain_shelf_days INT, shelf_band VARCHAR(10), stock_qty DECIMAL(18,4), amount DECIMAL(18,4), unusable_reason NVARCHAR(100) NULL);","近效期批次汇总"],
["rsr_alloc_suggest","CREATE TABLE rsr_alloc_suggest (id BIGINT IDENTITY PRIMARY KEY, task_id VARCHAR(50), snapshot_date DATE, goods_code VARCHAR(50), lot_no VARCHAR(50), hospital_code VARCHAR(50), alloc_qty DECIMAL(18,4), reason NVARCHAR(200), est_consume_days DECIMAL(18,2) NULL, risk_note NVARCHAR(200), value_source VARCHAR(10));","需求A 分配建议"],
["rsr_replenish_suggest","CREATE TABLE rsr_replenish_suggest (id BIGINT IDENTITY PRIMARY KEY, task_id VARCHAR(50), base_month VARCHAR(7), goods_code VARCHAR(50), m3_qty DECIMAL(18,4), m_avg DECIMAL(18,4), d_avg DECIMAL(18,4), max_month_qty DECIMAL(18,4), cv DECIMAL(18,4) NULL, avail_stock DECIMAL(18,4), transit_qty DECIMAL(18,4), factory_shelf DATE NULL, suggested_qty INT, formula NVARCHAR(200), reduce_reason NVARCHAR(200) NULL, value_source VARCHAR(10));","需求B 订货建议"],
["meta_quality_check","CREATE TABLE meta_quality_check (id BIGINT IDENTITY PRIMARY KEY, run_date DATETIME, check_id INT, check_name NVARCHAR(100), expect_value NVARCHAR(100), actual_value NVARCHAR(100), passed CHAR(1), note NVARCHAR(500));","D12 完整率校验"],
["meta_sync_log","CREATE TABLE meta_sync_log (id BIGINT IDENTITY PRIMARY KEY, db_name VARCHAR(20), table_name VARCHAR(50), rows_extracted BIGINT, start_time DATETIME, end_time DATETIME, status VARCHAR(20), error_msg NVARCHAR(500) NULL);","D12 同步日志"],
]
