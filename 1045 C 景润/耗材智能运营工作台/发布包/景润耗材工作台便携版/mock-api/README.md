# Mock 数据源与验证说明

这套 Mock 用来替代真实千方百剂系统，为当前工作台提供稳定、可重复的测试输入。实现只使用 Node.js 内置模块，不依赖第三方包。

## 文件

- `mock-data.json`：结构化 Mock 数据集，覆盖商品、医院、供应商、批次、库存汇总、前三月销量、医院习惯、批次销量、出入库流水、采购订单和厂家最新效期。
- `server.js`：按平台接口基线提供 Mock API，包含 28 条接口路由。
- `validate-api.js`：不经过真实数据库，直接调用接口路由做 25 项自动校验。

## 运行

在本目录执行：

```text
node server.js
```

默认地址：`http://127.0.0.1:8710`

需要鉴权的接口使用：

```text
Authorization: Bearer mock-token-001
```

## 验证

```text
node validate-api.js
```

当前验证覆盖：

- 商品、批次、医院关联完整性
- 过期批次与效期缺失批次数量
- 批次精度 MIXED / GOODS_ONLY 降级
- 默认订货量 7,609 件
- 缺厂家效期返回 4002，不猜测计算
- 近效期分配量不超过效期内可消化量
- POST requestId 幂等
- 完整率失败 4001、数据源失败 5001、空列表场景

## 异常场景

接口查询参数支持：

- `?scenario=no_factory_shelf`：模拟厂家最新效期缺失
- `?scenario=quality_fail`：模拟完整率失败
- `?scenario=low_hit`：模拟批号命中率低于 50%，降级为 GOODS_ONLY
- `?scenario=db_down`：模拟数据库连接失败
- `?scenario=empty`：模拟合法空列表

正式联调时，只需把当前工作台的数据读取层从 `mock-api` 的返回体切换到真实平台 API，不需要改动页面上的指标口径和校验规则。
