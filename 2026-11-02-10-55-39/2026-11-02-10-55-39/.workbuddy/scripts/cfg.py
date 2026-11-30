# -*- coding: utf-8 -*-
"""月度报表参数配置：所有脚本共用。改 monthly_config.json 即可切换月份/账套。"""
import os, json
import pandas as pd

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(_HERE))   # 工作区根目录
CFG_PATH = os.path.join(os.path.dirname(_HERE), "monthly_config.json")

DEFAULTS = {
    "db": "MD2025",
    "month": "2026-10",
    "lead_days": 7,
    "safe_days": 15,
    "cover_days": 30,
    "hosp_min_shelf": 180,
    "near_exp": [30, 60, 90, 180],
    "s1_goods": "01010001",
    "s1_hosp": "00066",
    "out_dir": ROOT,
    "out_name": None,
    "sqlserver_host": "127.0.0.1,55180",
    "sqlserver_user": "sa",
    "sqlserver_pwd": "123",
    "sqlserver_driver": "SQL Server Native Client 10.0",
}

CFG = dict(DEFAULTS)
if os.path.exists(CFG_PATH):
    with open(CFG_PATH, encoding="utf-8") as f:
        CFG.update(json.load(f))

DB = CFG["db"]
MONTH = CFG["month"]
_ts = pd.Timestamp(MONTH + "-01")
BASE_START = _ts
BASE_END = _ts + pd.DateOffset(months=1)
BASE_DAY = BASE_END - pd.Timedelta(days=1)
M3_END = BASE_START
M3_START = BASE_START - pd.DateOffset(months=3)
M6_START = BASE_START - pd.DateOffset(months=5)
M12_START = BASE_START - pd.DateOffset(months=11)
M3_DAYS = (M3_END - M3_START).days
M6_DAYS = (BASE_END - M6_START).days
PREV3_START = BASE_START - pd.DateOffset(months=6)
PREV3_END = M3_START

BASE_DAY_STR = BASE_DAY.strftime("%Y-%m-%d")
BASE_START_STR = BASE_START.strftime("%Y-%m-%d")
BASE_END_STR = BASE_END.strftime("%Y-%m-%d")
M3_START_STR = M3_START.strftime("%Y-%m-%d")
M3_END_STR = M3_END.strftime("%Y-%m-%d")
M6_START_STR = M6_START.strftime("%Y-%m-%d")
M12_START_STR = M12_START.strftime("%Y-%m-%d")
PREV3_START_STR = PREV3_START.strftime("%Y-%m-%d")

OUT_NAME = CFG["out_name"] or ("千方百剂耗材效期与订货分析_%s_%s.xlsx" % (DB, MONTH))
OUT_PATH = os.path.join(CFG["out_dir"], OUT_NAME)
MID = os.path.join(os.path.dirname(_HERE), "mid")
os.makedirs(MID, exist_ok=True)


def conn_str(db=None):
    return ("Driver={%s};Server=%s;Database=%s;UID=%s;PWD=%s;" %
            (CFG["sqlserver_driver"], CFG["sqlserver_host"], db or DB,
             CFG["sqlserver_user"], CFG["sqlserver_pwd"]))


def summary():
    return ("账套=%s 基准月=%s(基准日%s) 前3月=%s~%s(%d天) 近6月起=%s 近12月起=%s" %
            (DB, MONTH, BASE_DAY_STR, M3_START_STR, BASE_DAY_STR, M3_DAYS, M6_START_STR, M12_START_STR))


if __name__ == "__main__":
    print(summary())
    print("输出:", OUT_PATH)
