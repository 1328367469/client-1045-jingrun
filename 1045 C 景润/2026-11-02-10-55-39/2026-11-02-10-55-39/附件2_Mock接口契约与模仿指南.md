# 附件2 Mock 接口契约与模仿指南

> 目标：零第三方依赖，用 Python 标准库 `http.server` 起一个覆盖全部 28 条路由的 Mock 服务，返回体与附件1统一约定、与 Excel sheet05-08 的虚构样例完全一致，供前端/联调在真实平台服务就绪前并行开发。

## 1. 实现要点（零依赖可直接运行）

```python
# mock_server.py —— 仅用标准库；python mock_server.py [--port 8710]
import json, uuid, time, argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

def wrap(data, code=0, message="ok"):
    return {"code": code, "message": message,
            "requestId": str(uuid.uuid4()),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S+08:00"),
            "data": data}

def page(items, p=1, ps=50):
    total = len(items); s = (p-1)*ps
    return {"total": total, "page": p, "pageSize": ps,
            "totalPages": (total+ps-1)//ps, "hasNext": s+ps < total,
            "items": items[s:s+ps]}

ROUTES = {}          # (method, path) -> fn(query, body)
SCENARIOS = set()    # 异常开关："db_down","no_factory_shelf","quality_fail","low_hit","slow"

def route(method, path):
    def deco(fn):
        ROUTES[(method, path)] = fn
        return fn
    return deco
```

- 每个接口 = 一条路由 + 一个返回体函数；**新增接口只需在 ROUTES 加一条**（改哪：`@route("GET","/api/v1/xxx")` 处新增装饰器函数即可，统一走 `wrap()`，无需动 handler）。
- handler 里统一解析 query string 与 JSON body，按 `ROUTES[(method, path)]` 查表分发；未注册路由返回 `wrap({}, 1001, "route not found")`。
- 返回体里的虚构样例数据直接内嵌自 sheet05-08（商品 11 行、批次 16 行、流水 26 行、配置 43 行），**禁止另造一套**。
- 参数校验失败 → `code=1001`；`Authorization` 头缺失或不是 `Bearer mock-token-001` → `code=2001`。

## 2. 路由表与返回体映射（28 条，按附件1分组）

| # | Method+Path | 返回体要点（data） | Mock 数据源 |
|---|---|---|---|
| 1 | GET /api/v1/health | `{status:"UP",version:"1.0",snapshotDate:"2026-10-31"}` | 静态 |
| 2 | POST /api/v1/auth/token | `{token:"mock-token-001",expiresIn:7200}` | 静态 |
| 3 | GET /meta/databases | items:11 个库，MD2025 selected=true+reason | sheet01 |
| 4 | GET /meta/tables | page(items) 25 行 | sheet01 |
| 5 | GET /meta/columns | page(items) 469 行（可先内嵌前 50 行+分页语义） | sheet02 |
| 6 | GET /meta/enums | page(items) 43 行 | sheet04 |
| 7 | GET /meta/profile | `{precisionLevel:"MIXED",checks:[...6项]}`；开关 quality_fail→4001 | sheet09/12 |
| 8 | GET /goods | page(items) 11 行商品 | sheet05 |
| 9 | GET /hospitals | page(items) 医院样例（含 minShelfLife:180） | sheet08 |
| 10 | GET /suppliers | page(items)（actualLeadDays:5） | sheet08 |
| 11 | GET /authorizations | 空列表+boundary 降级声明 | sheet08 |
| 12 | GET /stock/lots | page(items) 16 行批次，含 shelfBand/remainShelfDays | sheet06 |
| 13 | GET /stock/snapshot | `{snapshotDate,items}` | sheet06 汇总 |
| 14 | GET /flow/inout | page(items) 26 行流水，含 caliberTag | sheet07 |
| 15 | GET /purchase/orders | page(items)（transitQty=12） | sheet08 |
| 16 | GET /purchase/acceptances | page(items)（leadDays=5） | sheet08 |
| 17 | GET /analysis/batch-sales | batchNoHitRate/accuracyLevel/checks/boundary/valueSource | sheet12 |
| 18 | GET /analysis/sales-summary | `{m3,mAvg,dAvg,maxMonth,cv,consecutiveMonths}` | sheet12 PLAN |
| 19 | GET /analysis/hospital-usage | page(items) 医院画像 | sheet12 HABIT |
| 20 | GET /analysis/near-expiry | page(items) 近效期批次 | sheet06 + sheet12 |
| 21 | POST /allocation/suggest | items+boundary+assumptions | sheet12 ALLOC |
| 22 | GET /allocation/results | page(items) | sheet12 ALLOC |
| 23 | POST /config/replenish-params | factoryShelfMap=null→4002 | sheet08 P002 |
| 24 | POST /replenishment/calc | formula+boundary+items；开关 no_factory_shelf→4002 | sheet12 PLAN |
| 25 | GET /replenishment/results | page(items)，reduceReason:null | sheet12 PLAN |
| 26 | GET /reports/export | xlsx 字节流（可回 4002/5001 开关） | 静态占位 |
| 27 | POST /jobs/monthly/trigger | `{taskId:"job-mock-001",status:"ACCEPTED"}` | 静态 |
| 28 | GET /jobs/{taskId} | `{status:"DONE",progress:1.0,resultUrl:null}` | 静态 |

## 3. 异常场景开关（query 参数触发，便于测试错误码）

| 开关 | 触发方式 | 预期返回 |
|---|---|---|
| 数据库连不上 | 任意接口加 `?scenario=db_down` | `code=5001,message:"数据源连接失败"` |
| 缺厂家最新效期 | `/replenishment/calc?scenario=no_factory_shelf` 或 body 里 factoryShelfMap=null | `code=4002,message:"缺厂家最新效期(外部输入)"`，data 不含猜测值 |
| 完整率未通过 | `/meta/profile?scenario=quality_fail` 或计算类接口 | `code=4001` + `data.failedChecks:[3,4]` |
| 批号命中率<50% | `/analysis/batch-sales?scenario=low_hit` | `accuracyLevel:"GOODS_ONLY"`，items 仅商品级 |
| 空列表 | `?scenario=empty` | `data.items=[]`（不是 null，不是 0 冒充） |
| 慢响应 | `?scenario=slow` | sleep 5s 后正常返回（测 5002/客户端超时） |

## 4. 与表格一致性自检

Mock 数据必须逐行来自 sheet05-08，改动表格后同步改 Mock。核对点：商品编码 01010001 的效期天数=75；批次 L005 剩余效期=20 天；流水 F018 批号为空→接口返回 `lotNo:null` 且 `valueSource:"GOODS_LEVEL"`。

## 5. 「模仿新接口」自检清单

1. 地址与方法是否符合分组前缀（/meta /goods /stock /analysis /allocation /replenishment /reports /jobs）？
2. 参数位置（path/query/body/data）与必填、默认值是否标注？
3. 是否走统一响应包装 wrap()，requestId/timestamp 是否自动生成？
4. 列表是否用 page() 结构（total/page/pageSize/totalPages/hasNext/items）？
5. 错误码是否只用错误码表里的值（1001/2001/3001/4001/4002/5001/5002）？
6. 枚举是否返回编码+中文名两个字段？
7. null 语义：缺失= null（+nullReason），是否杜绝 0 冒充？
8. 日期 `yyyy-MM-dd`、时间戳 `yyyy-MM-dd HH:mm:ss`、金额两位小数？
9. 精度分级字段（accuracyLevel/valueSource）与 boundary 边界声明是否带出？
10. POST 是否按 requestId 幂等（重复请求返回首次结果）？
