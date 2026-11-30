const { route, db } = require('./server');

let passed = 0;

function assert(condition, message) {
  if (!condition) throw new Error(`FAIL: ${message}`);
  passed += 1;
  console.log(`PASS: ${message}`);
}

function request(method, endpoint, body, auth = true) {
  const url = new URL(`http://mock.local${endpoint}`);
  const req = { headers: auth ? { authorization: 'Bearer mock-token-001' } : {} };
  const json = route(method, url.pathname, url.searchParams, body || {}, req);
  const status = json.code === 0 ? 200 : json.code === 4002 || json.code === 4001 ? 422 : json.code === 2001 ? 401 : json.code === 5001 ? 503 : 400;
  return { status, json };
}

async function main() {
  try {
    const health = await request('GET', '/api/v1/health', undefined, false);
    assert(health.status === 200 && health.json.code === 0 && health.json.data.status === 'UP', '健康检查返回 UP');

    const goods = await request('GET', '/api/v1/goods?pageSize=100');
    assert(goods.json.code === 0 && goods.json.data.items.length === db.goods.length, '商品主数据数量与 Mock 数据一致');

    const profile = await request('GET', '/api/v1/meta/profile');
    assert(profile.json.code === 0 && profile.json.data.precisionLevel === 'MIXED', '批次精度正确标记为 MIXED');

    const lots = await request('GET', '/api/v1/stock/lots?pageSize=100');
    const expired = lots.json.data.items.filter(x => x.shelfBand === 'EXPIRED');
    const missingShelf = lots.json.data.items.filter(x => x.shelfBand === 'NULL_SHELF');
    assert(expired.length === db.expected.expectedExpiredLotCount, '过期批次数量校验通过');
    assert(missingShelf.length === db.expected.expectedNullShelfLotCount, '效期缺失批次数量校验通过');
    assert(lots.json.data.items.every(x => x.goodsName), '批次商品关联完整');

    const missingFactoryShelf = await request('POST', '/api/v1/replenishment/calc', { requestId: 'repl-missing-001', baseMonth: '2026-10', params: { ...db.expected.defaultParams } });
    assert(missingFactoryShelf.status === 422 && missingFactoryShelf.json.code === 4002, '缺厂家最新效期时拒绝猜值计算');

    const replBody = { requestId: 'repl-success-001', baseMonth: '2026-10', params: { ...db.expected.defaultParams, factoryShelfMap: db.factoryLatestShelf } };
    const repl = await request('POST', '/api/v1/replenishment/calc', replBody);
    const replTotal = repl.json.data.items.reduce((sum, item) => sum + item.suggestedQty, 0);
    assert(repl.status === 200 && repl.json.code === 0, '厂家效期齐备时订货计算成功');
    assert(replTotal === db.expected.defaultSuggestedTotal, `默认订货总量为 ${db.expected.defaultSuggestedTotal}`);
    assert(repl.json.data.items.every(item => item.suggestedQty >= 0), '订货量没有出现负数');
    const replAgain = await request('POST', '/api/v1/replenishment/calc', replBody);
    assert(replAgain.json.requestId === repl.json.requestId, 'POST requestId 幂等返回首次结果');

    const allocation = await request('POST', '/api/v1/allocation/suggest', { requestId: 'alloc-success-001', snapshotDate: db.meta.snapshotDate, constraints: { authorizedOnly: false, minShelfDays: 180 } });
    assert(allocation.json.code === 0 && allocation.json.data.items.length === db.allocationExpectations.length, '近效期分配建议数量与期望一致');
    for (const item of allocation.json.data.items.filter(x => x.allocQty > 0)) {
      const usage = db.usage.find(x => x.hospitalCode === item.hospitalCode && x.goodsCode === item.goodsCode);
      const maxConsumable = usage ? usage.mAvg * item.remainShelfDays / 30 : Number.POSITIVE_INFINITY;
      assert(item.allocQty <= maxConsumable + 0.01, `分配量未超过效期内可消化量：${item.lotNo}`);
    }

    const lowHit = await request('GET', '/api/v1/analysis/batch-sales?scenario=low_hit');
    assert(lowHit.json.code === 0 && lowHit.json.data.accuracyLevel === 'GOODS_ONLY', '低命中率场景降级为 GOODS_ONLY');
    const qualityFail = await request('GET', '/api/v1/meta/profile?scenario=quality_fail');
    assert(qualityFail.status === 422 && qualityFail.json.code === 4001, '完整率失败场景返回 4001');
    const dbDown = await request('GET', '/api/v1/goods?scenario=db_down');
    assert(dbDown.status === 503 && dbDown.json.code === 5001, '数据源失败场景返回 5001');
    const empty = await request('GET', '/api/v1/goods?scenario=empty');
    assert(empty.json.code === 0 && Array.isArray(empty.json.data.items) && empty.json.data.items.length === 0, '空列表场景返回空数组而非 null 或 0');

    console.log(`\nMock API 验证完成：${passed} 项通过`);
  } finally {}
}

main().catch(err => { console.error(err.message); process.exitCode = 1; });
