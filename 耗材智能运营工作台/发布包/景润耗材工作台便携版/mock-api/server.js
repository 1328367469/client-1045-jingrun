const http = require('http');
const fs = require('fs');
const path = require('path');
const { randomUUID } = require('crypto');

const PORT = Number(process.env.MOCK_PORT || 8710);
const DATA_PATH = path.join(__dirname, 'mock-data.json');
const db = JSON.parse(fs.readFileSync(DATA_PATH, 'utf8'));
const idempotentResults = new Map();
const tasks = new Map([['job-mock-001', { status: 'DONE', progress: 1, resultUrl: null }]]);

const DAY = 24 * 60 * 60 * 1000;
const snapshot = new Date(`${db.meta.snapshotDate}T00:00:00+08:00`);

function wrap(data, code = 0, message = 'ok', requestId = randomUUID()) {
  return { code, message, requestId, timestamp: new Date().toISOString(), data };
}

function page(items, query) {
  const p = Math.max(1, Number(query.get('page') || 1));
  const ps = Math.min(200, Math.max(1, Number(query.get('pageSize') || 50)));
  const total = items.length;
  const start = (p - 1) * ps;
  return { total, page: p, pageSize: ps, totalPages: Math.max(1, Math.ceil(total / ps)), hasNext: start + ps < total, items: items.slice(start, start + ps) };
}

function scenario(query, body) {
  return query.get('scenario') || body?.scenario || null;
}

function dateDiff(dateText) {
  if (!dateText) return null;
  return Math.floor((new Date(`${dateText}T00:00:00+08:00`) - snapshot) / DAY);
}

function shelfBand(days) {
  if (days === null) return 'NULL_SHELF';
  if (days < 0) return 'EXPIRED';
  if (days <= 30) return 'LE30';
  if (days <= 60) return '31_60';
  if (days <= 90) return '61_90';
  if (days <= 180) return '91_180';
  return 'GT180';
}

function enrichLot(lot) {
  const goods = db.goods.find(g => g.goodsCode === lot.goodsCode);
  const days = dateDiff(lot.expireDate);
  return { ...lot, goodsName: goods?.goodsName || null, remainShelfDays: days, shelfBand: shelfBand(days), availableQty: lot.stopUse || days === null || days < 0 ? 0 : lot.stockQty };
}

function failForScenario(s, data = {}) {
  if (s === 'db_down') return wrap(data, 5001, '数据源连接失败');
  if (s === 'quality_fail') return wrap({ ...data, failedChecks: [3, 4] }, 4001, '完整率未通过');
  return null;
}

function authError(req) {
  const auth = req.headers.authorization || '';
  return auth !== 'Bearer mock-token-001' ? wrap({}, 2001, '鉴权失败') : null;
}

function withIdempotency(body, handler) {
  const requestId = body?.requestId;
  if (!requestId) return handler();
  if (idempotentResults.has(requestId)) return idempotentResults.get(requestId);
  const result = handler();
  idempotentResults.set(requestId, result);
  return result;
}

function calculateReplenishment(body, query) {
  const params = body?.params || body || {};
  const leadDays = Number(params.leadDays ?? db.expected.defaultParams.leadDays);
  const coverDays = Number(params.coverDays ?? db.expected.defaultParams.coverDays);
  const safeDays = Number(params.safeDays ?? db.expected.defaultParams.safeDays);
  const hospitalMinShelf = Number(params.hospitalMinShelf ?? db.expected.defaultParams.hospitalMinShelf);
  const shelfMap = params.factoryShelfMap || body?.factoryShelfMap;
  const s = scenario(query, body);
  if (s === 'no_factory_shelf' || !shelfMap || Object.keys(shelfMap).length === 0) return wrap({ invalidItems: db.salesSummary.map(x => x.goodsCode), assumptions: { leadDays, coverDays, safeDays, hospitalMinShelf } }, 4002, '缺厂家最新效期(外部输入)');
  const stock = new Map(db.stockSummary.map(x => [x.goodsCode, x]));
  const items = db.salesSummary.map(x => {
    const st = stock.get(x.goodsCode) || { availStock: 0 };
    const raw = x.dAvg * (leadDays + coverDays + safeDays) - st.availStock - 0;
    const suggestedQty = Math.max(0, Math.ceil(raw));
    const factoryShelf = shelfMap[x.goodsCode] || null;
    const arrivalDate = new Date(snapshot.getTime() + leadDays * DAY);
    const arrivalRemain = factoryShelf ? Math.floor((new Date(`${factoryShelf}T00:00:00+08:00`) - arrivalDate) / DAY) : null;
    const reduced = arrivalRemain !== null && arrivalRemain < hospitalMinShelf && suggestedQty > 0;
    return { goodsCode: x.goodsCode, m3Qty: x.m3Qty, mAvg: x.mAvg, dAvg: x.dAvg, availStock: st.availStock, transitQty: 0, factoryLatestShelf: factoryShelf, suggestedQty: reduced ? 0 : suggestedQty, calculatedQty: suggestedQty, reduceReason: reduced ? `厂家效期到货后剩余 ${arrivalRemain} 天，小于医院门槛 ${hospitalMinShelf} 天` : null, valueSource: 'CALCULATED' };
  });
  return wrap({ baseMonth: body?.baseMonth || db.meta.baseMonth, formula: 'ceil(dAvg*(leadDays+coverDays+safeDays)-availStock-transitQty)', boundary: '本结果为平台计算建议，不写回千方百计', assumptions: { leadDays, coverDays, safeDays, hospitalMinShelf, factoryLatestShelf: '外部输入' }, items });
}

function route(method, pathname, query, body, req) {
  const s = scenario(query, body);
  const scenarioFailure = failForScenario(s);
  if (scenarioFailure) return scenarioFailure;
  if (method !== 'GET' && method !== 'HEAD' && pathname !== '/api/v1/auth/token') {
    const authFailure = authError(req);
    if (authFailure) return authFailure;
  }
  if (s === 'empty') return wrap({ total: 0, page: 1, pageSize: 50, totalPages: 1, hasNext: false, items: [] });

  if (method === 'GET' && pathname === '/api/v1/health') return wrap({ status: 'UP', version: '1.0.0-mock', snapshotDate: db.meta.snapshotDate });
  if (method === 'POST' && pathname === '/api/v1/auth/token') return wrap({ token: 'mock-token-001', expiresIn: 7200 });
  if (method === 'GET' && pathname === '/api/v1/meta/databases') return wrap(page([{ db: 'MD2025', selected: true, reason: '152 有数据表+近30天变更+业务表齐全' }, { db: 'JRZL', selected: false }, { db: 'JRHY', selected: false }, { db: 'THZH', selected: false }], query));
  if (method === 'GET' && ['/api/v1/meta/tables', '/api/v1/meta/columns', '/api/v1/meta/enums'].includes(pathname)) return wrap(page([{ name: pathname.split('/').pop(), status: 'MOCKED', source: 'workspace-contract' }], query));
  if (method === 'GET' && pathname === '/api/v1/meta/profile') {
    return wrap({ db: db.meta.db, precisionLevel: s === 'low_hit' ? 'GOODS_ONLY' : db.expected.expectedMixedAccuracy, batchNoHitRate: s === 'low_hit' ? 0.33 : 0.6366, checks: [{id:1,name:'表覆盖',passed:true},{id:2,name:'时间覆盖',passed:true},{id:3,name:'库存勾稽',passed:true},{id:4,name:'字段覆盖',passed:true},{id:5,name:'枚举完整',passed:true},{id:6,name:'可复现',passed:true}] });
  }
  if (method === 'GET' && pathname === '/api/v1/goods') return wrap(page(db.goods, query));
  if (method === 'GET' && pathname === '/api/v1/hospitals') return wrap(page(db.hospitals, query));
  if (method === 'GET' && pathname === '/api/v1/suppliers') return wrap(page(db.suppliers, query));
  if (method === 'GET' && pathname === '/api/v1/authorizations') return wrap({ ...page([], query), boundary: '系统无正式授权目录，已降级为历史供货关系' });
  if (method === 'GET' && pathname === '/api/v1/stock/lots') {
    let lots = db.lots.map(enrichLot);
    const goodsCode = query.get('goodsCode'); const band = query.get('shelfBand');
    if (goodsCode) lots = lots.filter(x => x.goodsCode === goodsCode);
    if (band) lots = lots.filter(x => x.shelfBand === band);
    return wrap(page(lots, query));
  }
  if (method === 'GET' && pathname === '/api/v1/stock/snapshot') return wrap({ snapshotDate: query.get('snapshotDate') || db.meta.snapshotDate, items: db.stockSummary });
  if (method === 'GET' && pathname === '/api/v1/flow/inout') return wrap(page(db.inoutFlow, query));
  if (method === 'GET' && pathname === '/api/v1/purchase/orders') return wrap(page(db.purchaseOrders, query));
  if (method === 'GET' && pathname === '/api/v1/purchase/acceptances') return wrap(page([{orderNo:'JD-MOCK-2026-001',arriveDate:'2026-09-08',acceptQty:64,rejectQty:0,leadDays:7}], query));
  if (method === 'GET' && pathname === '/api/v1/analysis/batch-sales') {
    const items = s === 'low_hit' ? db.batchSales.map(x => ({ goodsCode: x.goodsCode, saleQty: x.saleQty })) : db.batchSales;
    return wrap({ month: query.get('month') || db.meta.baseMonth, snapshotDate: db.meta.snapshotDate, batchNoHitRate: s === 'low_hit' ? 0.33 : 0.6366, accuracyLevel: s === 'low_hit' ? 'GOODS_ONLY' : 'MIXED', checks: { recon1Passed: true, recon2Passed: true, recon3Passed: true }, boundary: 'RAW / FIFO / GOODS_LEVEL 分列展示', ...page(items, query) });
  }
  if (method === 'GET' && pathname === '/api/v1/analysis/sales-summary') {
    let items = db.salesSummary; const code = query.get('goodsCode'); if (code) items = items.filter(x => x.goodsCode === code); return wrap(page(items, query));
  }
  if (method === 'GET' && pathname === '/api/v1/analysis/hospital-usage') return wrap(page(db.usage, query));
  if (method === 'GET' && pathname === '/api/v1/analysis/trend-metrics') return wrap(page(db.trendMetrics, query));
  if (method === 'GET' && pathname === '/api/v1/analysis/monthly-sales') return wrap(page(db.trendMetrics.map(x => ({goodsCode:x.goodsCode, currentMonths:x.currentMonths, lastMonthQty:x.lastMonthQty, previousMonthQty:x.previousMonthQty})), query));
  if (method === 'GET' && pathname === '/api/v1/push/next-month') return wrap(page(db.nextMonthPushes, query));
  if (method === 'GET' && pathname === '/api/v1/flow/traces') return wrap(page(db.flowTrace, query));
  if (method === 'GET' && pathname === '/api/v1/analysis/near-expiry') {
    const requestedBands = (query.get('bands') || '').split(',').filter(Boolean); let items = db.lots.map(enrichLot).filter(x => ['LE30','31_60','61_90','EXPIRED','NULL_SHELF'].includes(x.shelfBand));
    if (requestedBands.length) items = items.filter(x => requestedBands.includes(x.shelfBand)); return wrap(page(items, query));
  }
  if (method === 'POST' && pathname === '/api/v1/allocation/suggest') return withIdempotency(body, () => wrap({ taskId: 'alloc-mock-001', snapshotDate: body?.snapshotDate || db.meta.snapshotDate, items: db.allocationExpectations.map(x => { const lot = enrichLot(db.lots.find(l => l.lotId === x.lotId)); return { ...x, lotNo: lot.lotNo, goodsCode: lot.goodsCode, remainShelfDays: lot.remainShelfDays, hospitalName: db.hospitals.find(h => h.hospitalCode === x.hospitalCode)?.hospitalName || null, estConsumeDays: x.hospitalCode ? Number((x.allocQty / Math.max(0.001, (db.usage.find(u => u.hospitalCode === x.hospitalCode && u.goodsCode === lot.goodsCode)?.mAvg || 1)) * 30).toFixed(1)) : null }; }), boundary: '系统不具备自动分配能力，本结果仅为建议值', assumptions: { authorizedOnly: false, minShelfDays: body?.constraints?.minShelfDays || 180 } }));
  if (method === 'GET' && pathname === '/api/v1/allocation/results') return wrap(page(db.allocationExpectations, query));
  if (method === 'POST' && pathname === '/api/v1/config/replenish-params') return withIdempotency(body, () => body?.factoryShelfMap ? wrap({saved:true, factoryShelfMap:body.factoryShelfMap}) : wrap({invalidItems:db.salesSummary.map(x=>x.goodsCode)},4002,'缺厂家最新效期(外部输入)'));
  if (method === 'POST' && pathname === '/api/v1/replenishment/calc') return withIdempotency(body, () => calculateReplenishment(body, query));
  if (method === 'GET' && pathname === '/api/v1/replenishment/results') return wrap(page(db.salesSummary.map(x => ({...x, suggestedQty: Math.max(0, Math.ceil(x.dAvg * 52 - (db.stockSummary.find(s=>s.goodsCode===x.goodsCode)?.availStock || 0))), reduceReason:null})), query));
  if (method === 'GET' && pathname === '/api/v1/reports/export') return wrap({format:query.get('format') || 'xlsx',reportType:query.get('reportType') || 'monthly',downloadUrl:null,boundary:'Mock 不生成真实文件流'});
  if (method === 'POST' && pathname === '/api/v1/jobs/monthly/trigger') { tasks.set('job-mock-002',{status:'DONE',progress:1,resultUrl:null}); return wrap({taskId:'job-mock-002',status:'ACCEPTED'}); }
  if (method === 'GET' && pathname.startsWith('/api/v1/jobs/')) return wrap(tasks.get(pathname.split('/').pop()) || {status:'DONE',progress:1,resultUrl:null});
  return wrap({}, 1001, 'route not found');
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let raw = ''; req.on('data', chunk => { raw += chunk; if (raw.length > 2_000_000) reject(new Error('payload too large')); });
    req.on('end', () => { if (!raw) return resolve({}); try { resolve(JSON.parse(raw)); } catch { reject(new Error('invalid json')); } });
    req.on('error', reject);
  });
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host || '127.0.0.1'}`);
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  if (req.method === 'OPTIONS') { res.writeHead(204); return res.end(); }
  if (url.pathname === '/mock-data.json') { res.setHeader('Content-Type','application/json; charset=utf-8'); return res.end(JSON.stringify(db)); }
  let body = {};
  try { body = req.method === 'POST' ? await readBody(req) : {}; } catch (err) { const out = wrap({}, 1001, err.message); res.writeHead(400, {'Content-Type':'application/json'}); return res.end(JSON.stringify(out)); }
  const out = route(req.method, url.pathname, url.searchParams, body, req);
  const status = out.code === 0 ? 200 : out.code === 4002 || out.code === 4001 ? 422 : out.code === 2001 ? 401 : out.code === 5001 ? 503 : 400;
  res.writeHead(status, {'Content-Type':'application/json; charset=utf-8'});
  res.end(JSON.stringify(out));
});

if (require.main === module) {
  server.listen(PORT, '127.0.0.1', () => console.log(`Mock API ready: http://127.0.0.1:${PORT}`));
}

module.exports = { route, db, server, shelfBand, enrichLot, calculateReplenishment };
