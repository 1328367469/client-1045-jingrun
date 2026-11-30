-- 平台建表 DDL（与 15_平台建表DDL sheet 一致）
-- ⚠ 只在平台新建库执行，严禁在千方百计生产账套库执行！

-- dim_goods : D1 商品字典
CREATE TABLE dim_goods (goods_id BIGINT IDENTITY PRIMARY KEY, goods_code VARCHAR(50) NOT NULL UNIQUE, goods_name NVARCHAR(200), spec NVARCHAR(200), model NVARCHAR(100), category NVARCHAR(100), unit NVARCHAR(20), factory NVARCHAR(200), if_validity CHAR(1), if_batch CHAR(1), validity_days INT, pack_unit NVARCHAR(20), pack_rate DECIMAL(18,4), status NVARCHAR(20), replace_goods_code VARCHAR(50), reg_no NVARCHAR(100), storage_cond NVARCHAR(100), src_db VARCHAR(20), src_table VARCHAR(50), etl_time DATETIME);

-- dim_hospital : D4/D10 医院档案（min_shelf_life 等为平台补录字段，真实系统无）
CREATE TABLE dim_hospital (hospital_id BIGINT IDENTITY PRIMARY KEY, hospital_code VARCHAR(50) NOT NULL UNIQUE, hospital_name NVARCHAR(200), level_type NVARCHAR(50), area NVARCHAR(100), status NVARCHAR(20), min_shelf_life INT NULL, stock_upper_limit DECIMAL(18,4) NULL, delivery_freq NVARCHAR(50), settlement NVARCHAR(100), src_db VARCHAR(20), etl_time DATETIME);

-- dim_supplier : D11 供应商（actual_lead_days 为推算字段）
CREATE TABLE dim_supplier (supplier_id BIGINT IDENTITY PRIMARY KEY, supplier_code VARCHAR(50) NOT NULL UNIQUE, supplier_name NVARCHAR(200), actual_lead_days INT NULL, min_order_qty DECIMAL(18,4) NULL, order_multiple DECIMAL(18,4) NULL, status NVARCHAR(20), etl_time DATETIME);

-- dim_date : D8 时间维（平台生成，真实系统无节假日表）
CREATE TABLE dim_date (date_key INT PRIMARY KEY, cal_date DATE NOT NULL, ym VARCHAR(7), quarter INT, is_workday CHAR(1), is_holiday CHAR(1), is_month_start CHAR(1), is_month_end CHAR(1));

-- dim_category : D9 分类层级
CREATE TABLE dim_category (category_id BIGINT IDENTITY PRIMARY KEY, type_id VARCHAR(20) NOT NULL, par_id VARCHAR(20), category_name NVARCHAR(100), level INT, is_leaf CHAR(1), src_db VARCHAR(20), etl_time DATETIME);

-- rel_goods_hospital : D9 商品-医院授权（平台侧建目录；真实系统无授权目录表）
CREATE TABLE rel_goods_hospital (id BIGINT IDENTITY PRIMARY KEY, goods_code VARCHAR(50), hospital_code VARCHAR(50), valid_from DATE, valid_to DATE NULL, is_authorized CHAR(1));

-- rel_goods_replace : D9 替代品关系（真实系统 PtypeReplace 为空表）
CREATE TABLE rel_goods_replace (id BIGINT IDENTITY PRIMARY KEY, source_goods VARCHAR(50), replace_goods VARCHAR(50));

-- fact_lot_stock : D2 批次库存
CREATE TABLE fact_lot_stock (id BIGINT IDENTITY PRIMARY KEY, snapshot_date DATE NOT NULL, goods_code VARCHAR(50), lot_no VARCHAR(50) NULL, prod_date DATE NULL, expire_date DATE NULL, stock_qty DECIMAL(18,4), locked_qty DECIMAL(18,4) DEFAULT 0, warehouse_code VARCHAR(50), owner NVARCHAR(100) NULL, price DECIMAL(18,6), amount DECIMAL(18,4), in_date DATETIME, remain_shelf_days AS (DATEDIFF(DAY, snapshot_date, expire_date)), shelf_band VARCHAR(10), src_db VARCHAR(20), etl_time DATETIME);

-- fact_stock_snapshot : D7 现存量快照
CREATE TABLE fact_stock_snapshot (id BIGINT IDENTITY PRIMARY KEY, snapshot_date DATE NOT NULL, goods_code VARCHAR(50), warehouse_code VARCHAR(50), qty DECIMAL(18,4), amount DECIMAL(18,4), etl_time DATETIME);

-- fact_inout_flow : D7 出入库全流水
CREATE TABLE fact_inout_flow (id BIGINT IDENTITY PRIMARY KEY, bill_code VARCHAR(50), bill_type INT, bill_date DATETIME, audit_date DATETIME NULL, if_checked CHAR(1), red_word CHAR(1), hospital_code VARCHAR(50) NULL, goods_code VARCHAR(50), lot_no VARCHAR(50) NULL, qty DECIMAL(18,4), unit NVARCHAR(20), warehouse_code VARCHAR(50), price DECIMAL(18,6), tax_amount DECIMAL(18,4), caliber_tag VARCHAR(30), src_db VARCHAR(20), etl_time DATETIME);

-- fact_batch_sales : D3 批次销量（value_source: RAW/FIFO）
CREATE TABLE fact_batch_sales (id BIGINT IDENTITY PRIMARY KEY, stat_month VARCHAR(7), goods_code VARCHAR(50), lot_no VARCHAR(50) NULL, hospital_code VARCHAR(50) NULL, sale_qty DECIMAL(18,4), value_source VARCHAR(10) NOT NULL, batch_hit CHAR(1), src_db VARCHAR(20), etl_time DATETIME);

-- fact_purchase_order : D6 在途采购
CREATE TABLE fact_purchase_order (id BIGINT IDENTITY PRIMARY KEY, order_no VARCHAR(50), goods_code VARCHAR(50), ordered_qty DECIMAL(18,4), arrived_qty DECIMAL(18,4), transit_qty DECIMAL(18,4), eta DATE NULL, order_status VARCHAR(20), bill_date DATE, reach_date DATE NULL, lead_days INT NULL, src_db VARCHAR(20), etl_time DATETIME);

-- fact_acceptance : D11 到货验收
CREATE TABLE fact_acceptance (id BIGINT IDENTITY PRIMARY KEY, order_no VARCHAR(50), arrive_date DATE, accept_qty DECIMAL(18,4), reject_qty DECIMAL(18,4), etl_time DATETIME);

-- cfg_replenish_param : D5 补货参数（factory_latest_shelf 为外部录入）
CREATE TABLE cfg_replenish_param (id BIGINT IDENTITY PRIMARY KEY, param_key VARCHAR(50) NOT NULL, param_value VARCHAR(200) NULL, goods_code VARCHAR(50) NULL, valid_from DATE, valid_to DATE NULL, updated_at DATETIME);

-- rsr_hospital_usage : 医院用量画像汇总
CREATE TABLE rsr_hospital_usage (id BIGINT IDENTITY PRIMARY KEY, hospital_code VARCHAR(50), goods_code VARCHAR(50), stat_month VARCHAR(7), use_qty DECIMAL(18,4), use_times INT, avg_batch_qty DECIMAL(18,4), last_use_date DATE NULL, is_est CHAR(1));

-- rsr_near_expiry : 近效期批次汇总
CREATE TABLE rsr_near_expiry (id BIGINT IDENTITY PRIMARY KEY, snapshot_date DATE, goods_code VARCHAR(50), lot_no VARCHAR(50), expire_date DATE, remain_shelf_days INT, shelf_band VARCHAR(10), stock_qty DECIMAL(18,4), amount DECIMAL(18,4), unusable_reason NVARCHAR(100) NULL);

-- rsr_alloc_suggest : 需求A 分配建议
CREATE TABLE rsr_alloc_suggest (id BIGINT IDENTITY PRIMARY KEY, task_id VARCHAR(50), snapshot_date DATE, goods_code VARCHAR(50), lot_no VARCHAR(50), hospital_code VARCHAR(50), alloc_qty DECIMAL(18,4), reason NVARCHAR(200), est_consume_days DECIMAL(18,2) NULL, risk_note NVARCHAR(200), value_source VARCHAR(10));

-- rsr_replenish_suggest : 需求B 订货建议
CREATE TABLE rsr_replenish_suggest (id BIGINT IDENTITY PRIMARY KEY, task_id VARCHAR(50), base_month VARCHAR(7), goods_code VARCHAR(50), m3_qty DECIMAL(18,4), m_avg DECIMAL(18,4), d_avg DECIMAL(18,4), max_month_qty DECIMAL(18,4), cv DECIMAL(18,4) NULL, avail_stock DECIMAL(18,4), transit_qty DECIMAL(18,4), factory_shelf DATE NULL, suggested_qty INT, formula NVARCHAR(200), reduce_reason NVARCHAR(200) NULL, value_source VARCHAR(10));

-- meta_quality_check : D12 完整率校验
CREATE TABLE meta_quality_check (id BIGINT IDENTITY PRIMARY KEY, run_date DATETIME, check_id INT, check_name NVARCHAR(100), expect_value NVARCHAR(100), actual_value NVARCHAR(100), passed CHAR(1), note NVARCHAR(500));

-- meta_sync_log : D12 同步日志
CREATE TABLE meta_sync_log (id BIGINT IDENTITY PRIMARY KEY, db_name VARCHAR(20), table_name VARCHAR(50), rows_extracted BIGINT, start_time DATETIME, end_time DATETIME, status VARCHAR(20), error_msg NVARCHAR(500) NULL);

