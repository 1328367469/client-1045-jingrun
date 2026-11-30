const API_BASE = 'http://127.0.0.1:8710';

const allocationRows = [
  {priority:1,code:'01010001',name:'肌钙蛋白I测试卡',lot:'29544',expire:'2027-03-31',days:151,hospital:'中国人民解放军空军第九八六医院',avg:9.667,qty:9,reason:'历史使用过该批号',status:'normal'},
  {priority:2,code:'01010002',name:'肌酸激酶MB同工酶测试卡',lot:'29219',expire:'2026-10-31',days:0,hospital:'未能分配完',avg:0,qty:1,reason:'效期内可消化量不足',status:'urgent'},
  {priority:3,code:'01010002',name:'肌酸激酶MB同工酶测试卡',lot:'29778',expire:'2027-01-31',days:92,hospital:'中国人民解放军空军第九八六医院',avg:4.667,qty:1,reason:'历史使用过该批号',status:'normal'},
  {priority:4,code:'01010002',name:'肌酸激酶MB同工酶测试卡',lot:'29922',expire:'2027-02-28',days:120,hospital:'咸阳市第一人民医院',avg:6.833,qty:23,reason:'月均消耗高，余量已排满',status:'normal'},
  {priority:5,code:'01010003',name:'肌红蛋白测试卡',lot:'29215',expire:'2026-10-31',days:0,hospital:'未能分配完',avg:0,qty:1,reason:'效期内可消化量不足',status:'urgent'},
  {priority:6,code:'01010003',name:'肌红蛋白测试卡',lot:'29404',expire:'2026-11-30',days:30,hospital:'中国人民解放军空军第九八六医院',avg:9.167,qty:1,reason:'历史使用过该批号',status:'urgent'},
  {priority:7,code:'01010003',name:'肌红蛋白测试卡',lot:'29639',expire:'2026-12-31',days:61,hospital:'中国人民解放军空军第九八六医院',avg:9.167,qty:1,reason:'月均消耗高',status:'watch'},
  {priority:8,code:'01010003',name:'肌红蛋白测试卡',lot:'29902',expire:'2027-02-28',days:120,hospital:'中国人民解放军空军第九八六医院',avg:9.167,qty:15,reason:'历史使用过该批号',status:'normal'},
  {priority:9,code:'01010004',name:'D-二聚体测试卡',lot:'29314',expire:'2027-02-28',days:120,hospital:'中国人民解放军空军第九八六医院',avg:10.833,qty:3,reason:'历史使用过该批号',status:'normal'},
  {priority:10,code:'01010004',name:'D-二聚体测试卡',lot:'29480',expire:'2027-03-31',days:151,hospital:'中国人民解放军空军第九八六医院',avg:10.833,qty:18,reason:'月均消耗高',status:'normal'},
  {priority:11,code:'01010005',name:'氨基末端B型脑钠肽测试卡',lot:'29236',expire:'2027-01-31',days:92,hospital:'中国人民解放军空军第九八六医院',avg:15.833,qty:1,reason:'历史使用过该批号',status:'normal'},
  {priority:12,code:'01010005',name:'氨基末端B型脑钠肽测试卡',lot:'29541',expire:'2027-03-31',days:151,hospital:'中国人民解放军空军第九八六医院',avg:15.833,qty:20,reason:'历史使用过该批号',status:'normal'},
  {priority:13,code:'01010007',name:'肌钙蛋白T测试卡',lot:'29512',expire:'2027-03-31',days:151,hospital:'陕西省森林工业职工医院',avg:1,qty:4,reason:'月均消耗稳定',status:'normal'},
  {priority:14,code:'01030001',name:'AQT90 FLEX清洗液试管',lot:'00759',expire:'2027-01-31',days:92,hospital:'中国人民解放军空军第九八六医院',avg:4.333,qty:4,reason:'历史使用过该批号',status:'normal'},
  {priority:15,code:'01040002',name:'电极测试卡 ABL80',lot:'413986',expire:'2026-12-26',days:56,hospital:'陕西省森林工业职工医院',avg:3,qty:2,reason:'优先消化，≤60天',status:'caution'},
  {priority:16,code:'01040002',name:'电极测试卡 ABL80',lot:'414023',expire:'2026-12-29',days:59,hospital:'陕西省森林工业职工医院',avg:3,qty:5.77,reason:'优先消化，≤60天',status:'caution'},
  {priority:17,code:'01040002',name:'电极测试卡 ABL80',lot:'414024',expire:'2026-12-29',days:59,hospital:'陕西省森林工业职工医院',avg:3,qty:3,reason:'优先消化，≤60天',status:'caution'},
  {priority:18,code:'01050004',name:'血气质控/定标液',lot:'WF21',expire:'2027-03-31',days:151,hospital:'陕西景润智疗科技有限公司',avg:10.667,qty:8,reason:'历史常用批号',status:'normal'}
];

const replenishmentRows = [
  {code:'02010001',name:'一次性使用心电电极',m3:13000,avg:4333.333,daily:141.3043,stock:0,transit:0,suggested:7348,conclusion:'正常补货',factoryShelf:''},
  {code:'01050004',name:'血气、血氧、电解质质控/定标液',m3:253,avg:84.333,daily:2.75,stock:79,transit:0,suggested:64,conclusion:'正常补货',factoryShelf:''},
  {code:'01050001',name:'ABL90测试卡 300 带QC',m3:109,avg:36.333,daily:1.1848,stock:16,transit:0,suggested:46,conclusion:'正常补货',factoryShelf:''},
  {code:'01050002',name:'SC90 测试卡',m3:122,avg:40.667,daily:1.3261,stock:31,transit:0,suggested:38,conclusion:'正常补货',factoryShelf:''},
  {code:'060003',name:'除颤电极片',m3:62,avg:20.667,daily:.6739,stock:16,transit:0,suggested:20,conclusion:'正常补货',factoryShelf:''},
  {code:'01010003',name:'肌红蛋白测试卡',m3:106,avg:35.333,daily:1.1522,stock:43,transit:0,suggested:17,conclusion:'正常补货',factoryShelf:''},
  {code:'01030001',name:'AQT90 FLEX清洗液试管',m3:37,avg:12.333,daily:.4022,stock:4,transit:0,suggested:17,conclusion:'正常补货',factoryShelf:''},
  {code:'01030002',name:'空白卡',m3:51,avg:17,daily:.5543,stock:19,transit:0,suggested:10,conclusion:'正常补货',factoryShelf:''},
  {code:'01010002',name:'肌酸激酶MB同工酶测试卡',m3:84,avg:28,daily:.913,stock:39,transit:0,suggested:9,conclusion:'正常补货',factoryShelf:''},
  {code:'01050003',name:'ABL90测试卡 300 血氧带QC',m3:19,avg:6.333,daily:.2065,stock:3,transit:0,suggested:8,conclusion:'正常补货',factoryShelf:''},
  {code:'01010008',name:'降钙素原测定试剂盒（160个测试）',m3:8,avg:2.667,daily:.087,stock:0,transit:0,suggested:5,conclusion:'正常补货',factoryShelf:''},
  {code:'01040001',name:'电极测试卡 ABL80 50人份',m3:8,avg:2.667,daily:.087,stock:0,transit:0,suggested:5,conclusion:'正常补货',factoryShelf:''},
  {code:'01040002',name:'电极测试卡 ABL80 100人份',m3:32,avg:10.667,daily:.3478,stock:14,transit:0,suggested:5,conclusion:'正常补货',factoryShelf:''},
  {code:'01040004',name:'定标液 ABL80 试剂包',m3:15,avg:5,daily:.163,stock:4,transit:0,suggested:5,conclusion:'正常补货',factoryShelf:''},
  {code:'00075',name:'ABL90血气分析仪限位器',m3:4,avg:1.333,daily:.0435,stock:0,transit:0,suggested:3,conclusion:'正常补货',factoryShelf:''},
  {code:'01020001',name:'降钙素原非定值质控品-水平2',m3:12,avg:4,daily:.1304,stock:5,transit:0,suggested:2,conclusion:'正常补货',factoryShelf:''},
  {code:'01020002',name:'降钙素原非定值质控品-水平1',m3:12,avg:4,daily:.1304,stock:5,transit:0,suggested:2,conclusion:'正常补货',factoryShelf:''},
  {code:'010300004',name:'AQT90免疫分析仪空气过滤器',m3:1,avg:.333,daily:.0109,stock:0,transit:0,suggested:1,conclusion:'正常补货',factoryShelf:''},
  {code:'010600004',name:'ABL9血气分析仪年保养套',m3:1,avg:.333,daily:.0109,stock:0,transit:0,suggested:1,conclusion:'正常补货',factoryShelf:''},
  {code:'01060001',name:'电极测试卡 SC9 50/30',m3:6,avg:2,daily:.0652,stock:3,transit:0,suggested:1,conclusion:'正常补货',factoryShelf:''},
  {code:'01060003',name:'定标液 SC9',m3:6,avg:2,daily:.0652,stock:3,transit:0,suggested:1,conclusion:'正常补货',factoryShelf:''},
  {code:'01070001',name:'AQT90免疫分析仪进样针',m3:1,avg:.333,daily:.0109,stock:0,transit:0,suggested:1,conclusion:'正常补货',factoryShelf:''}
];

const pushRows = [
  {code:'02010001',name:'一次性使用心电电极',hospital:'中国人民解放军空军第九八六医院',department:'检验科',recentAvg:4333,forecast:4467,qty:1300,basis:'科室近 3 个月均量 + 去年同期趋势',shelfRisk:'厂家效期已维护',status:'待库管审核'},
  {code:'01050004',name:'血气、血氧、电解质质控/定标液',hospital:'陕西景润智疗科技有限公司',department:'技术服务部',recentAvg:10.667,forecast:88,qty:11,basis:'科室月均 10.67 + 上月增长',shelfRisk:'无',status:'待库管审核'},
  {code:'01010002',name:'肌酸激酶MB同工酶测试卡',hospital:'中国人民解放军空军第九八六医院',department:'检验科',recentAvg:28,forecast:30,qty:6,basis:'历史常用批号 + 近 3 月增长',shelfRisk:'批号 29778 余量 1 件',status:'待库管审核'},
  {code:'01010002',name:'肌酸激酶MB同工酶测试卡',hospital:'陕西省森林工业职工医院',department:'检验科',recentAvg:28,forecast:30,qty:7,basis:'科室近 3 个月均量 6.83',shelfRisk:'需保持同批次 2 个月',status:'待库管审核'},
  {code:'01040002',name:'电极测试卡 ABL80',hospital:'陕西省森林工业职工医院',department:'检验科',recentAvg:10.667,forecast:11,qty:4,basis:'近 3 月均量 + 科室同批次规则',shelfRisk:'413986 / 414023 近效期',status:'需调整'},
  {code:'01010003',name:'肌红蛋白测试卡',hospital:'中国人民解放军空军第九八六医院',department:'检验科',recentAvg:35.333,forecast:37,qty:8,basis:'近 3 月均量 + 去年同期修正',shelfRisk:'29404 剩余 30 天',status:'待库管审核'},
  {code:'01030001',name:'AQT90 FLEX清洗液试管',hospital:'中国人民解放军空军第九八六医院',department:'检验科',recentAvg:12.333,forecast:14,qty:4,basis:'近 3 月均量 + 近效期优先',shelfRisk:'效期不足需替代批次',status:'需调整'},
  {code:'060003',name:'除颤电极片',hospital:'陕西省森林工业职工医院',department:'重症医学科',recentAvg:20.667,forecast:22,qty:5,basis:'科室历史用量 + 上月增长',shelfRisk:'无',status:'待库管审核'}
];
const trendRows = [
  {code:'02010001',name:'一次性使用心电电极',unit:'片',months:[3900,4300,4800],previousQuarterAvg:3767,samePeriodLastYearAvg:3367,lastMonth:4800,previousMonth:4300,forecast:4467,coverageDays:0,returnRate:0,sameLotRate:100,risk:'需求量大，当前库存为 0'},
  {code:'01050004',name:'血气、血氧、电解质质控/定标液',unit:'盒',months:[76,82,95],previousQuarterAvg:75,samePeriodLastYearAvg:65,lastMonth:95,previousMonth:82,forecast:88,coverageDays:28,returnRate:2.4,sameLotRate:100,risk:'上月增长，需关注厂家效期'},
  {code:'01050001',name:'ABL90测试卡 300 带QC',unit:'盒',months:[32,35,42],previousQuarterAvg:31,samePeriodLastYearAvg:29,lastMonth:42,previousMonth:35,forecast:38,coverageDays:14,returnRate:1.8,sameLotRate:100,risk:'需求稳定增长'},
  {code:'01050002',name:'SC90 测试卡',unit:'盒',months:[38,40,44],previousQuarterAvg:39,samePeriodLastYearAvg:42,lastMonth:44,previousMonth:40,forecast:41,coverageDays:23,returnRate:0,sameLotRate:96,risk:'同比下降但近期回升'},
  {code:'060003',name:'除颤电极片',unit:'片',months:[18,20,24],previousQuarterAvg:21,samePeriodLastYearAvg:19,lastMonth:24,previousMonth:20,forecast:22,coverageDays:24,returnRate:1.2,sameLotRate:100,risk:'波动可控'},
  {code:'01010003',name:'肌红蛋白测试卡',unit:'盒',months:[30,35,41],previousQuarterAvg:33,samePeriodLastYearAvg:36,lastMonth:41,previousMonth:35,forecast:37,coverageDays:36,returnRate:3.8,sameLotRate:86,risk:'同比下降，近期反弹'},
  {code:'01030001',name:'AQT90 FLEX清洗液试管',unit:'盒',months:[9,12,16],previousQuarterAvg:13,samePeriodLastYearAvg:11,lastMonth:16,previousMonth:12,forecast:14,coverageDays:10,returnRate:5.4,sameLotRate:82,risk:'近效期批次需优先审核'},
  {code:'01010002',name:'肌酸激酶MB同工酶测试卡',unit:'盒',months:[24,27,33],previousQuarterAvg:25,samePeriodLastYearAvg:23,lastMonth:33,previousMonth:27,forecast:30,coverageDays:42,returnRate:1.1,sameLotRate:93,risk:'月度需求增长'},
  {code:'01040002',name:'电极测试卡 ABL80 100人份',unit:'盒',months:[9,10,13],previousQuarterAvg:12,samePeriodLastYearAvg:14,lastMonth:13,previousMonth:10,forecast:11,coverageDays:18,returnRate:4.8,sameLotRate:75,risk:'同比下降，科室规则要求同批次'},
  {code:'01030002',name:'空白卡',unit:'盒',months:[15,17,19],previousQuarterAvg:16,samePeriodLastYearAvg:15,lastMonth:19,previousMonth:17,forecast:18,coverageDays:34,returnRate:0.7,sameLotRate:100,risk:'库存覆盖正常'}
];
const flowRows = [
  {id:'FT-001',code:'01010003',name:'肌红蛋白测试卡',lot:'29404',source:'仓库自留',sourceHospital:'本公司仓库',location:'仓00001',finalHospital:'中国人民解放军空军第九八六医院',department:'检验科',qty:1,date:'2026-11-01',status:'已分配',note:'近效期优先消化'},
  {id:'FT-002',code:'01010002',name:'肌酸激酶MB同工酶测试卡',lot:'29778',source:'医院退回',sourceHospital:'陕西省森林工业职工医院',location:'仓00001-退回区',finalHospital:'中国人民解放军空军第九八六医院',department:'检验科',qty:1,date:'2026-10-29',status:'待复核',note:'退回后重新匹配同种耗材'},
  {id:'FT-003',code:'01040002',name:'电极测试卡 ABL80',lot:'414023',source:'医院退回',sourceHospital:'陕西省森林工业职工医院',location:'仓00001-退回区',finalHospital:'陕西省森林工业职工医院',department:'检验科',qty:2,date:'2026-10-30',status:'待复核',note:'原医院继续使用，等待库管确认'},
  {id:'FT-004',code:'01050004',name:'血气质控/定标液',lot:'WF21',source:'仓库自留',sourceHospital:'本公司仓库',location:'仓00001-待出库区',finalHospital:'陕西景润智疗科技有限公司',department:'技术服务部',qty:8,date:'2026-10-28',status:'送货中',note:'已生成送货单，等待医院签收'},
  {id:'FT-005',code:'01010001',name:'肌钙蛋白I测试卡',lot:'29544',source:'仓库自留',sourceHospital:'本公司仓库',location:'医院在用库存',finalHospital:'中国人民解放军空军第九八六医院',department:'检验科',qty:9,date:'2026-10-27',status:'已送达',note:'连续同批次优先'},
  {id:'FT-006',code:'01030001',name:'AQT90 FLEX清洗液试管',lot:'00759',source:'医院退回',sourceHospital:'中国人民解放军空军第九八六医院',location:'仓00001-待处理区',finalHospital:'待分配',department:'待确认',qty:2,date:'2026-10-31',status:'异常',note:'效期规则不满足，等待替代批次'}
];
const pushExpandedGroups=new Set();
const DELIVERY_STORAGE_KEY='jingrun-delivery-records-v4';
const PURCHASE_STORAGE_KEY='jingrun-purchase-plans-v1';
let deliveryRecords=[];
let deliverySequence=0;
let editingDeliveryNo='';
let deliveryDraft=null;
let editingDeliveryDetailIndex=-1;
let correctionDraft=null;
let editingAllocationKey='';
let purchasePlanRows=[];
let purchaseSequence=0;
let editingPurchasePlanId='';

const ruleDefaults = {shelfMonths:2,sameLotMonths:1,fallback:'warn',noMix:false,substitute:true,upperLimit:false};
const hospitalRuleData = [
  {code:'00066',name:'中国人民解放军空军第九八六医院',type:'终端医院',rule:{...ruleDefaults},departments:[
    {code:'00066-LAB',name:'检验科',rule:{shelfMonths:3,sameLotMonths:2,fallback:'warn',noMix:true,substitute:true,upperLimit:false},productRules:[{product:'01010001',shelfMonths:3,sameLotMonths:3,fallback:'block',noMix:true,substitute:false,upperLimit:false}]},
    {code:'00066-ER',name:'急诊科',rule:{shelfMonths:2,sameLotMonths:1,fallback:'warn',noMix:false,substitute:true,upperLimit:true},productRules:[]}
  ]},
  {code:'00005',name:'陕西省森林工业职工医院',type:'终端医院',rule:{shelfMonths:1,sameLotMonths:1,fallback:'warn',noMix:false,substitute:true,upperLimit:false},departments:[
    {code:'00005-LAB',name:'检验科',rule:{shelfMonths:1,sameLotMonths:2,fallback:'warn',noMix:true,substitute:true,upperLimit:false},productRules:[]},
    {code:'00005-ICU',name:'重症医学科',rule:{shelfMonths:2,sameLotMonths:1,fallback:'block',noMix:true,substitute:false,upperLimit:true},productRules:[]}
  ]},
  {code:'00058',name:'陕西景润智疗科技有限公司',type:'关联公司',rule:{shelfMonths:1,sameLotMonths:0,fallback:'allow-mix',noMix:false,substitute:true,upperLimit:false},departments:[
    {code:'00058-SVC',name:'技术服务部',rule:{shelfMonths:1,sameLotMonths:1,fallback:'warn',noMix:false,substitute:true,upperLimit:false},productRules:[]}
  ]}
];
let selectedHospitalCode='00066';
let selectedDepartmentCode='00066-LAB';
let selectedProductCode='';
const productNames={'01010001':'肌钙蛋白I测试卡','01010003':'肌红蛋白测试卡','01050004':'血气质控/定标液','01040002':'电极测试卡 ABL80'};
const fallbackNames={warn:'生成建议并告警',block:'阻止生成，等待人工处理','allow-mix':'允许混批并标记原因'};
const hospitalCodeByName={'中国人民解放军空军第九八六医院':'00066','陕西省森林工业职工医院':'00005','陕西景润智疗科技有限公司':'00058'};
const allocationDepartmentByHospital={'00066':'00066-LAB','00005':'00005-LAB','00058':'00058-SVC'};
const alternativeLotByLot={'29219':'29778、29922','29215':'29404、29639、29902','29404':'29639、29902','29639':'29902','29778':'29922'};
const catalogProducts=[...new Map([...replenishmentRows,...allocationRows].map(row=>[row.code,{code:row.code,name:row.name,unit:row.unit||'件'}])).values()];
const catalogBatches=allocationRows.map(row=>({code:row.code,name:row.name,lot:row.lot,expire:row.expire,qty:row.qty}));

const fmt = n => Number(n).toLocaleString('zh-CN',{maximumFractionDigits:2});
const toast = message => {const el=document.querySelector('#toast');el.textContent=message;el.classList.add('show');setTimeout(()=>el.classList.remove('show'),2400)};

function populateCatalogOptions(){
  document.querySelector('#delivery-product-options').innerHTML=catalogProducts.map(p=>'<option value="'+p.name+'">'+p.code+'</option>').join('');
  document.querySelector('#delivery-code-options').innerHTML=catalogProducts.map(p=>'<option value="'+p.code+'">'+p.name+'</option>').join('');
  document.querySelector('#purchase-product-options').innerHTML=catalogProducts.map(p=>'<option value="'+p.name+'">'+p.code+'</option>').join('');
  document.querySelector('#purchase-code-options').innerHTML=catalogProducts.map(p=>'<option value="'+p.code+'">'+p.name+'</option>').join('');
  document.querySelector('#allocation-product-options').innerHTML=catalogProducts.map(p=>'<option value="'+p.name+'">'+p.code+'</option>').join('');
  document.querySelector('#allocation-code-options').innerHTML=catalogProducts.map(p=>'<option value="'+p.code+'">'+p.name+'</option>').join('');
  refreshDeliveryLotOptions();
  refreshAllocationLotOptions();
}
function matchCatalogProduct(keyword){
  const value=String(keyword||'').trim().toLowerCase();if(!value)return null;
  return catalogProducts.find(p=>p.code.toLowerCase()===value||p.name.toLowerCase()===value)||catalogProducts.find(p=>p.code.toLowerCase().includes(value)||p.name.toLowerCase().includes(value))||null;
}
function refreshDeliveryLotOptions(){
  const code=document.querySelector('#delivery-form-code')?.value.trim()||'';const rows=catalogBatches.filter(b=>!code||b.code===code);
  document.querySelector('#delivery-lot-options').innerHTML=rows.map(b=>'<option value="'+b.lot+'">'+b.name+' · 有效期 '+b.expire+' · 库存参考 '+fmt(b.qty)+'</option>').join('');
  const recommendation=document.querySelector('#delivery-recommendation');if(recommendation)recommendation.textContent=rows.length?'推荐批次：'+rows.sort((a,b)=>a.expire.localeCompare(b.expire)).slice(0,3).map(b=>b.lot+'（'+b.expire+'）').join('、'):'暂无匹配的可用批次';
}
function syncDeliveryDetailCatalog(source){
  const nameInput=document.querySelector('#delivery-form-name');const codeInput=document.querySelector('#delivery-form-code');const lotInput=document.querySelector('#delivery-form-lot');const expireInput=document.querySelector('#delivery-form-expire');const hint=document.querySelector('#delivery-detail-match-hint');
  const product=matchCatalogProduct(source==='name'?nameInput.value:codeInput.value);if(product){nameInput.value=product.name;codeInput.value=product.code}refreshDeliveryLotOptions();
  const batch=catalogBatches.find(b=>(!codeInput.value||b.code===codeInput.value)&&b.lot.toLowerCase()===lotInput.value.trim().toLowerCase())||catalogBatches.find(b=>b.lot.toLowerCase().includes(lotInput.value.trim().toLowerCase())&&(!codeInput.value||b.code===codeInput.value));
  if(batch){nameInput.value=batch.name;codeInput.value=batch.code;lotInput.value=batch.lot;expireInput.value=batch.expire;hint.textContent='已匹配库存批次：'+batch.name+' / '+batch.lot+' / 有效期 '+batch.expire;hint.classList.add('matched')}else hint.textContent='可从当前 Mock 库存批次中匹配';
}
function allocationRowKey(row){return [row.hospital,row.department||allocationMeta(row).departmentName,row.code,row.lot].join('||')}
function refreshAllocationLotOptions(){
  const code=document.querySelector('#allocation-form-code')?.value.trim()||'';const rows=catalogBatches.filter(b=>!code||b.code===code).sort((a,b)=>a.expire.localeCompare(b.expire));document.querySelector('#allocation-lot-options').innerHTML=rows.map(b=>'<option value="'+b.lot+'">'+b.lot+' · '+b.name+' · 有效期 '+b.expire+' · 库存参考 '+fmt(b.qty)+'</option>').join('');
  document.querySelector('#allocation-recommendation').innerHTML=rows.length?'<b>推荐批次</b>：'+rows.slice(0,3).map(b=>b.lot+'（'+b.expire+'）').join('、'):'暂无匹配的可用批次';
}
function syncAllocationCatalog(source){
  const nameInput=document.querySelector('#allocation-form-name');const codeInput=document.querySelector('#allocation-form-code');const lotInput=document.querySelector('#allocation-form-lot');const expireInput=document.querySelector('#allocation-form-expire');const hint=document.querySelector('#allocation-match-hint');const product=matchCatalogProduct(source==='name'?nameInput.value:codeInput.value);if(product){nameInput.value=product.name;codeInput.value=product.code}refreshAllocationLotOptions();const batch=catalogBatches.find(b=>(!codeInput.value||b.code===codeInput.value)&&b.lot.toLowerCase()===lotInput.value.trim().toLowerCase())||catalogBatches.find(b=>b.lot.toLowerCase().includes(lotInput.value.trim().toLowerCase())&&(!codeInput.value||b.code===codeInput.value));if(batch){nameInput.value=batch.name;codeInput.value=batch.code;lotInput.value=batch.lot;expireInput.value=batch.expire;hint.textContent='已匹配批次：'+batch.lot+' / 有效期 '+batch.expire;hint.classList.add('matched')}else hint.textContent='先输入耗材名称或编码，系统将推荐可用批次';
}
function syncPurchaseCatalog(source){
  const nameInput=document.querySelector('#purchase-form-name');const codeInput=document.querySelector('#purchase-form-code');const product=matchCatalogProduct(source==='name'?nameInput.value:codeInput.value);if(product){nameInput.value=product.name;codeInput.value=product.code}
}
function seedPurchasePlans(){
  try{const saved=JSON.parse(localStorage.getItem(PURCHASE_STORAGE_KEY)||'null');if(Array.isArray(saved)&&saved.length){purchasePlanRows=saved;purchaseSequence=Math.max(...saved.map(r=>Number(String(r.planId||'').split('-').pop())||0),0);return}}catch(error){localStorage.removeItem(PURCHASE_STORAGE_KEY)}
  purchasePlanRows=replenishmentRows.map((row,index)=>({...row,planId:'PP-202611-'+String(index+1).padStart(3,'0'),planMonth:'2026-11',planStatus:'草案',finalQty:undefined,note:'前三月销量 + 当前库存 + 在途 + 安全库存'}));purchaseSequence=purchasePlanRows.length;persistPurchasePlans();
}
function persistPurchasePlans(){localStorage.setItem(PURCHASE_STORAGE_KEY,JSON.stringify(purchasePlanRows))}

async function checkMockApi(){
  const label=document.querySelector('.connection-dot span');
  const dot=document.querySelector('.connection-dot i');
  try{
    const response=await fetch(`${API_BASE}/api/v1/health`);
    const payload=await response.json();
    if(!response.ok||payload.code!==0) throw new Error('health check failed');
    label.textContent='Mock 数据源连接正常';
    dot.style.background='#61d1a4';
    dot.style.boxShadow='0 0 0 4px rgba(97,209,164,.12)';
  }catch(error){
    label.textContent='Mock 数据源未连接';
    dot.style.background='#e99b43';
    dot.style.boxShadow='0 0 0 4px rgba(233,155,67,.14)';
  }
}

function selectedHospital(){return hospitalRuleData.find(h=>h.code===selectedHospitalCode)||hospitalRuleData[0]}
function selectedDepartment(){return selectedHospital().departments.find(d=>d.code===selectedDepartmentCode)||null}
function ruleFor(hospitalCode,departmentCode,goodsCode){
  const hospital=hospitalRuleData.find(h=>h.code===hospitalCode);
  if(!hospital) return {...ruleDefaults};
  const department=hospital.departments.find(d=>d.code===departmentCode);
  const base=department?department.rule:hospital.rule;
  const productRule=(department?.productRules||[]).find(r=>r.product===goodsCode)||(hospital.productRules||[]).find(r=>r.product===goodsCode);
  return productRule?{...base,...productRule}:{...base};
}
function editableRule(){
  const hospital=selectedHospital();
  const department=selectedDepartment();
  const base=department?department.rule:hospital.rule;
  if(!selectedProductCode) return {...base};
  const productRule=(department?.productRules||[]).find(r=>r.product===selectedProductCode);
  return productRule?{...base,...productRule}:{...base};
}
function applyRuleInputs(rule){
  document.querySelector('#rule-shelf-months').value=rule.shelfMonths;
  document.querySelector('#rule-same-lot-months').value=rule.sameLotMonths;
  document.querySelector('#rule-fallback').value=rule.fallback;
  document.querySelector('#rule-no-mix').checked=Boolean(rule.noMix);
  document.querySelector('#rule-substitute').checked=Boolean(rule.substitute);
  document.querySelector('#rule-upper-limit').checked=Boolean(rule.upperLimit);
}
function readRuleInputs(){return {shelfMonths:Number(document.querySelector('#rule-shelf-months').value)||0,sameLotMonths:Number(document.querySelector('#rule-same-lot-months').value)||0,fallback:document.querySelector('#rule-fallback').value,noMix:document.querySelector('#rule-no-mix').checked,substitute:document.querySelector('#rule-substitute').checked,upperLimit:document.querySelector('#rule-upper-limit').checked}}
function renderConfig(){
  const hospital=selectedHospital();
  const department=selectedDepartment();
  document.querySelector('#hospital-list').innerHTML=hospitalRuleData.map(h=>`<div class="hospital-item ${h.code===hospital.code?'active':''}" data-hospital="${h.code}"><b>${h.name}</b><small>${h.type}</small><div class="item-meta"><span class="item-tag">${h.departments.length} 个科室</span><span class="item-tag">默认 ${h.rule.shelfMonths} 个月</span></div></div>`).join('');
  document.querySelector('#selected-hospital-title').textContent=`${hospital.name} · 科室`;
  document.querySelector('#department-list').innerHTML=`<div class="department-item ${!department?'active':''}" data-department="DEFAULT"><b>医院默认规则</b><small>所有未单独配置的科室继承</small><div class="item-meta"><span class="item-tag">默认规则</span><span class="department-count">效期 ${hospital.rule.shelfMonths} 个月</span></div></div>`+hospital.departments.map(d=>`<div class="department-item ${d.code===selectedDepartmentCode?'active':''}" data-department="${d.code}"><b>${d.name}</b><small>${d.productRules.length} 条耗材特殊规则</small><div class="item-meta"><span class="item-tag">科室覆盖</span><span class="department-count">同批次 ${d.rule.sameLotMonths||0} 个月</span></div></div>`).join('');
  const rule=editableRule();
  const scope=selectedProductCode?`${hospital.name} / ${department?.name||'医院默认'} / ${productNames[selectedProductCode]}`:department?`${hospital.name} / ${department.name}`:`${hospital.name} / 医院默认规则`;
  document.querySelector('#rule-scope-label').textContent=scope;
  applyRuleInputs(rule);
  document.querySelector('#rule-product').value=selectedProductCode;
  document.querySelectorAll('[data-hospital]').forEach(el=>el.addEventListener('click',()=>{selectedHospitalCode=el.dataset.hospital;selectedDepartmentCode='';selectedProductCode='';renderConfig()}));
  document.querySelectorAll('[data-department]').forEach(el=>el.addEventListener('click',()=>{selectedDepartmentCode=el.dataset.department==='DEFAULT'?'':el.dataset.department;selectedProductCode='';renderConfig()}));
  renderRulePreview();
}
function renderRulePreview(){
  const rows=[];
  hospitalRuleData.forEach(h=>{
    rows.push({hospital:h.name,department:'医院默认',product:'全部耗材',rule:h.rule,source:'医院默认'});
    (h.productRules||[]).forEach(p=>rows.push({hospital:h.name,department:'医院默认',product:productNames[p.product]||p.product,rule:p,source:'医院耗材特殊'}));
    h.departments.forEach(d=>{
      rows.push({hospital:h.name,department:d.name,product:'全部耗材',rule:d.rule,source:'科室覆盖'});
      d.productRules.forEach(p=>rows.push({hospital:h.name,department:d.name,product:productNames[p.product]||p.product,rule:p,source:'耗材特殊'}));
    });
  });
  document.querySelector('#rule-preview-table tbody').innerHTML=rows.map(r=>`<tr><td>${r.hospital}</td><td>${r.department}</td><td>${r.product}</td><td>${r.rule.shelfMonths} 个月</td><td>${r.rule.sameLotMonths?`${r.rule.sameLotMonths} 个月`:'不限制'}</td><td class="${r.rule.fallback==='warn'?'rule-warn':''}">${fallbackNames[r.rule.fallback]}</td><td class="source-cell">${r.source}</td></tr>`).join('');
}
function saveCurrentRule(){
  const hospital=selectedHospital();
  const department=selectedDepartment();
  const next=readRuleInputs();
  if(selectedProductCode){
    const target=department||hospital;
    target.productRules=target.productRules||[];
    const existing=target.productRules.find(r=>r.product===selectedProductCode);
    if(existing) Object.assign(existing,next); else target.productRules.push({product:selectedProductCode,...next});
  }else if(department){Object.assign(department.rule,next)}else{Object.assign(hospital.rule,next)}
  renderConfig();toast('规则已保存，后续建议清单将采用当前优先级');
}

function showView(view){
  document.querySelectorAll('.nav-item').forEach(btn=>btn.classList.toggle('active',btn.dataset.view===view));
  document.querySelectorAll('.view').forEach(el=>el.classList.toggle('active',el.id===`view-${view}`));
  const titles={overview:'运营驾驶舱',push:'下月需求计划',allocation:'库存分配执行',delivery:'送货清单',flow:'耗材流转追踪',trends:'耗材趋势分析',replenishment:'公司采购计划',rules:'规则与参数',config:'医院与科室',system:'数据接口与任务'};
  document.querySelector('#page-title').textContent=titles[view];
  window.scrollTo({top:0,behavior:'smooth'});
}

function statusForDays(days){if(days<=30)return ['urgent','紧急消化'];if(days<=60)return ['caution','优先消化'];if(days<=90)return ['caution','关注'];return ['normal','正常消化'];}
function allocationMeta(row){
  const hospitalCode=hospitalCodeByName[row.hospital];
  const hospital=hospitalRuleData.find(h=>h.code===hospitalCode);
  const departmentCode=row.department?(hospital?.departments.find(d=>d.name===row.department)?.code||allocationDepartmentByHospital[hospitalCode]):allocationDepartmentByHospital[hospitalCode];
  const department=hospital?.departments.find(d=>d.code===departmentCode);
  return {hospitalCode,departmentCode,departmentName:department?.name||'待处理'};
}
function allocationRuleState(row){
  const meta=allocationMeta(row);const rule=ruleFor(meta.hospitalCode,meta.departmentCode,row.code);const deliveryDate=new Date('2026-11-07T00:00:00');const requiredDate=new Date(deliveryDate);requiredDate.setMonth(requiredDate.getMonth()+rule.shelfMonths);const shelfOk=Boolean(meta.hospitalCode)&&new Date(`${row.expire}T00:00:00`)>=requiredDate;const fallback=alternativeLotByLot[row.lot];return {meta,rule,shelfOk,fallback,exception:row.hospital==='未能分配完'||!shelfOk};
}
function allocationDetailRowLegacy(row){
  const [cls]=statusForDays(row.days);const state=allocationRuleState(row);const shelfLabel=state.shelfOk?'满足':'无法满足';const shelfClass=state.shelfOk?'green':'red';const handling=row.hospital==='未能分配完'?`${row.reason}<small class="subtle-warning">建议批号：${state.fallback||'请人工选择'}</small>`:(!state.shelfOk&&state.fallback?`${row.reason}<small class="subtle-warning">可替代批号：${state.fallback}</small>`:row.reason);
  return `<tr><td><b>${row.name}</b><small class="lot">${row.code}</small></td><td>${row.lot}</td><td>${row.expire}<small><span class="table-status ${cls}">${row.days<=0?'已到期':`${row.days} 天`}</span></small></td><td><b>${fmt(row.qty)} 件</b></td><td><span class="table-status ${shelfClass}">${shelfLabel}</span><small class="rule-mini">效期≥${state.rule.shelfMonths}月 · 同批${state.rule.sameLotMonths||0}月</small></td><td>${handling}</td><td><button class="row-action" data-allocation-edit="${row.lot}">修改</button></td></tr>`;
}
function renderAllocationBase(){
  const hospital=document.querySelector('#allocation-hospital').value;
  const department=document.querySelector('#allocation-department').value;
  const taskStatus=document.querySelector('#allocation-status').value;
  const sort=document.querySelector('#allocation-sort').value;
  const query=document.querySelector('#allocation-search').value.trim().toLowerCase();
  const rows=allocationRows.filter(r=>{
    const meta=allocationMeta(r);
    const hospOk=hospital==='all'||r.hospital===hospital;
    const deptOk=department==='all'||meta.departmentName===department;
    const qOk=!query||`${r.code}${r.name}${r.lot}${r.hospital}${meta.departmentName}`.toLowerCase().includes(query);
    return hospOk&&deptOk&&qOk;
  });
  document.querySelector('#allocation-scope-summary').textContent=`${hospital==='all'?'全部医院':hospital} / ${department==='all'?'全部科室':department}`;
  const exceptionRows=rows.filter(r=>allocationRuleState(r).exception);const normalRows=rows.filter(r=>!allocationRuleState(r).exception);const grouped=new Map();
  normalRows.forEach(r=>{const state=allocationRuleState(r);const key=`${r.hospital}||${state.meta.departmentName}`;if(!grouped.has(key))grouped.set(key,{key,hospital:r.hospital,department:state.meta.departmentName,qty:0,products:new Set(),details:[],riskCount:0,ruleOk:true});const group=grouped.get(key);group.qty+=r.qty;group.products.add(r.code);group.details.push(r);if(!state.shelfOk)group.riskCount++;});
  let groups=[...grouped.values()].map(g=>({...g,status:g.riskCount?'需处理':'待审核',riskText:g.riskCount?`${g.riskCount} 项规则风险`:'无效期风险',deliveryDate:'2026-11-07'}));
  if(taskStatus!=='all')groups=groups.filter(g=>g.status===taskStatus);
  groups.sort((a,b)=>sort==='qty-desc'?b.qty-a.qty:sort==='name-asc'?`${a.hospital}${a.department}`.localeCompare(`${b.hospital}${b.department}`,'zh-CN'):b.riskCount-a.riskCount);
  document.querySelector('#allocation-dept-count').textContent=groups.length;document.querySelector('#allocation-delivery-count').textContent=groups.filter(g=>g.status!=='需处理').length;document.querySelector('#allocation-warning-count').textContent=groups.filter(g=>g.status==='需处理').length+exceptionRows.length;document.querySelector('#allocation-exception-count').textContent=`${exceptionRows.length} 条`;
  document.querySelector('#allocation-table tbody').innerHTML=groups.map((g,index)=>{const detailId=`allocation-detail-${index}`;return `<tr class="task-group-row"><td><span class="table-status ${g.status==='需处理'?'red':'orange'}">${g.status}</span></td><td><b>${g.hospital}</b><small>${g.department}</small></td><td><b>2026年11月</b><small>下月分配任务</small></td><td>${g.deliveryDate}</td><td><b>${g.products.size} 种</b><small>${g.details.length} 条批次建议</small></td><td><b>${fmt(g.qty)} 件</b></td><td><span class="table-status ${g.riskCount?'red':'green'}">${g.riskText}</span></td><td><span class="table-status green">规则可执行</span><small class="rule-mini">科室规则优先</small></td><td><button class="row-action" data-allocation-detail="${detailId}">查看耗材明细</button></td></tr><tr class="task-detail-row" id="${detailId}" hidden><td colspan="9"><div class="task-detail-box"><div class="detail-title"><b>${g.hospital} / ${g.department} · 2026年11月耗材明细</b><span>${g.details.length} 条建议</span></div><table class="nested-table"><thead><tr><th>耗材</th><th>批号</th><th>有效期</th><th>数量</th><th>规则校验</th><th>处理原因</th><th>操作</th></tr></thead><tbody>${g.details.map(allocationDetailRow).join('')}</tbody></table></div></td></tr>`}).join('')||'<tr><td colspan="9" style="text-align:center;color:#8d9aa6;padding:28px">没有匹配的科室任务</td></tr>';
  document.querySelector('#allocation-exception-table tbody').innerHTML=exceptionRows.map(r=>{const state=allocationRuleState(r);return `<tr><td><b>${r.name}</b><small class="lot">${r.code} · 批号 ${r.lot}</small></td><td>${r.hospital==='未能分配完'?'待分配':`${r.hospital} / ${state.meta.departmentName}`}</td><td>${fmt(r.qty)} 件</td><td><span class="table-status red">无法满足</span><small>${r.reason}</small></td><td>${state.fallback?`建议替代批号：${state.fallback}`:'等待人工指定替代批次'}</td><td><button class="row-action" data-allocation-edit="${r.lot}">处理</button></td></tr>`}).join('')||'<tr><td colspan="6" style="text-align:center;color:#8d9aa6;padding:20px">暂无异常待处理记录</td></tr>';
}

function openAllocationEditor(row){
  editingAllocationKey=row?allocationRowKey(row):'';const hospital=row?.hospital||((document.querySelector('#allocation-hospital').value!=='all')?document.querySelector('#allocation-hospital').value:'中国人民解放军空军第九八六医院');const meta=row?allocationMeta(row):null;const department=row?.department||meta?.departmentName||((document.querySelector('#allocation-department').value!=='all')?document.querySelector('#allocation-department').value:'检验科');
  document.querySelector('#allocation-editor-title').textContent=row?'编辑分配明细':'新增分配明细';document.querySelector('#allocation-form-hospital').value=hospital;document.querySelector('#allocation-form-department').value=department;document.querySelector('#allocation-form-name').value=row?.name||'';document.querySelector('#allocation-form-code').value=row?.code||'';document.querySelector('#allocation-form-lot').value=row?.lot||'';document.querySelector('#allocation-form-qty').value=row?.qty??1;document.querySelector('#allocation-form-expire').value=row?.expire||'2027-03-31';document.querySelector('#allocation-form-reason').value=row?.reason||'人工新增分配明细';document.querySelector('#allocation-editor').hidden=false;syncAllocationCatalog(row?'lot':'code');document.querySelector('#allocation-form-name').focus();
}
function closeAllocationEditor(){editingAllocationKey='';document.querySelector('#allocation-editor').hidden=true}
function saveAllocationEditor(){
  const hospital=document.querySelector('#allocation-form-hospital').value;const department=document.querySelector('#allocation-form-department').value.trim();const name=document.querySelector('#allocation-form-name').value.trim();const code=document.querySelector('#allocation-form-code').value.trim();const lot=document.querySelector('#allocation-form-lot').value.trim();const qty=Number(document.querySelector('#allocation-form-qty').value);const reason=document.querySelector('#allocation-form-reason').value.trim();const product=matchCatalogProduct(code)||matchCatalogProduct(name);const batch=catalogBatches.find(b=>b.code===code&&b.lot===lot);
  if(!hospital||!department||!product||product.code!==code){toast('请输入并匹配有效的商品名称或编码');return}if(!batch){toast('请选择或输入当前商品库中存在的库存批号');return}if(!Number.isFinite(qty)||qty<=0){toast('分配数量必须大于 0');return}
  const deliveryDate=new Date('2026-11-07T00:00:00');const days=Math.ceil((new Date(batch.expire+'T00:00:00')-deliveryDate)/86400000);const base=allocationRows.find(r=>r.code===code)||{};const next={...base,priority:base.priority||allocationRows.length+1,code,name:product.name,lot,expire:batch.expire,days,hospital,department,avg:base.avg||0,qty,reason:reason||'人工新增分配明细',status:days<=30?'urgent':days<=60?'caution':'normal'};
  if(editingAllocationKey){const index=allocationRows.findIndex(r=>allocationRowKey(r)===editingAllocationKey);if(index>=0)allocationRows[index]=next;toast('分配明细已修改')}else{allocationRows.push(next);toast('已新增分配明细')}
  closeAllocationEditor();renderAllocation();
}
function deleteAllocationRow(row){if(!row)return;if(!window.confirm('确定删除这条库存分配明细吗？删除后可重新新增。'))return;const index=allocationRows.indexOf(row);if(index>=0)allocationRows.splice(index,1);renderAllocation();toast('分配明细已删除')}
function allocationDetailRow(row){const [cls]=statusForDays(row.days);const state=allocationRuleState(row);const shelfLabel=state.shelfOk?'满足':'无法满足';const shelfClass=state.shelfOk?'green':'red';const handling=row.hospital==='未能分配完'?row.reason+'<small class="subtle-warning">建议批号：'+(state.fallback||'请人工选择')+'</small>':(!state.shelfOk&&state.fallback?row.reason+'<small class="subtle-warning">可替代批号：'+state.fallback+'</small>':row.reason);return '<tr><td><b>'+row.name+'</b><small class="lot">'+row.code+'</small></td><td>'+row.lot+'</td><td>'+row.expire+'<small><span class="table-status '+cls+'">'+(row.days<=0?'已到期':row.days+' 天')+'</span></small></td><td><b>'+fmt(row.qty)+' 件</b></td><td><span class="table-status '+shelfClass+'">'+shelfLabel+'</span><small class="rule-mini">效期≥'+state.rule.shelfMonths+'月 · 同批'+(state.rule.sameLotMonths||0)+'月</small></td><td>'+handling+'</td><td><button class="row-action" data-allocation-edit="'+row.lot+'">编辑</button><button class="row-action danger-action" data-allocation-delete="'+row.lot+'">删除</button></td></tr>'}
function renderAllocation(){renderAllocationBase();document.querySelectorAll('#allocation-exception-table [data-allocation-edit]').forEach(button=>{if(button.nextElementSibling?.dataset?.allocationDelete)return;const del=document.createElement('button');del.className='row-action danger-action';del.textContent='删除';del.dataset.allocationDelete=button.dataset.allocationEdit;button.parentElement.appendChild(del)})}

function renderPush(){
  const hospital=document.querySelector('#push-hospital').value;
  const department=document.querySelector('#push-department').value;
  const status=document.querySelector('#push-status').value;
  const query=document.querySelector('#push-search').value.trim().toLowerCase();
  const rows=pushRows.filter(r=>(hospital==='all'||r.hospital===hospital)&&(department==='all'||r.department===department)&&(status==='all'||r.status===status)&&(!query||`${r.code}${r.name}${r.hospital}${r.department}`.toLowerCase().includes(query)));
  const grouped=new Map();
  rows.forEach(r=>{
    const key=`${r.hospital}||${r.department}`;
    if(!grouped.has(key))grouped.set(key,{key,hospital:r.hospital,department:r.department,details:[],products:new Set(),status:'已审核'});
    const g=grouped.get(key);g.details.push(r);g.products.add(r.code);
    if(r.status==='需调整')g.status='需调整';else if(r.status==='待库管审核'&&g.status!=='需调整')g.status='待库管审核';
  });
  const groups=[...grouped.values()];
  document.querySelector('#push-product-count').textContent=new Set(rows.map(r=>r.code)).size;
  document.querySelector('#push-target-count').textContent=groups.length;
  document.querySelector('#push-pending-count').textContent=groups.filter(g=>g.status==='待库管审核').length;
  document.querySelector('#push-review-count').textContent=groups.filter(g=>g.status==='需调整').length;
  document.querySelector('#push-table tbody').innerHTML=groups.map((g,index)=>{
    const detailId=`push-detail-${index}`;const riskCount=g.details.filter(r=>r.shelfRisk!=='无').length;const expanded=pushExpandedGroups.has(g.key);
    return `<tr class="task-group-row" data-push-group="${g.key}"><td><span class="table-status ${g.status==='需调整'?'red':g.status==='待库管审核'?'orange':'green'}">${g.status}</span></td><td><b>${g.hospital}</b><small>${g.department}</small></td><td><b>${g.products.size} 种</b><small>${g.details.length} 条建议</small></td><td><b>${g.products.size} 种</b><small>每种耗材数量见明细</small></td><td><span class="table-status ${riskCount?'orange':'green'}">${riskCount?`${riskCount} 项风险`:'无风险'}</span></td><td>前三个月科室用量 + 趋势修正</td><td><button class="row-action" data-push-detail="${detailId}" data-push-group="${g.key}">${expanded?'收起耗材明细':'查看耗材明细'}</button></td></tr><tr class="task-detail-row" id="${detailId}" data-push-group="${g.key}" ${expanded?'':'hidden'}><td colspan="7"><div class="task-detail-box"><div class="detail-title"><b>${g.hospital} / ${g.department} · 下月耗材明细</b><span>${g.details.length} 条建议</span></div><table class="nested-table"><thead><tr><th>耗材</th><th>近 3 月均量</th><th>预估下月用量</th><th>建议推送量</th><th>依据</th><th>风险</th><th>操作</th></tr></thead><tbody>${g.details.map(r=>`<tr><td><b>${r.name}</b><small class="lot">${r.code}</small></td><td>${fmt(r.recentAvg)} 件</td><td>${fmt(r.forecast)} 件</td><td><b>${fmt(r.qty)} 件</b></td><td>${r.basis}</td><td><span class="table-status ${r.shelfRisk==='无'?'green':'orange'}">${r.shelfRisk}</span></td><td><button class="row-action" data-push-edit="${r.code}-${r.hospital}">复核</button></td></tr>`).join('')}</tbody></table></div></td></tr>`;
  }).join('')||'<tr><td colspan="7" style="text-align:center;color:#8d9aa6;padding:28px">没有匹配的科室需求计划</td></tr>';
}

function renderReplenishmentLegacy(){
  const lead=Number(document.querySelector('#lead-days').value)||0;
  const cover=Number(document.querySelector('#cover-days').value)||0;
  const safety=Number(document.querySelector('#safety-days').value)||0;
  const totalDays=lead+cover+safety;
  const rows=replenishmentRows.map(r=>{const calculated=Math.max(0,Math.ceil(r.daily*totalDays-r.stock-r.transit));if(r.finalQty===undefined)r.finalQty=calculated;return {...r,calculated,finalQty:r.finalQty}});
  const total=rows.reduce((s,r)=>s+Number(r.finalQty||0),0);
  const riskCount=rows.filter(r=>r.stock===0).length;
  document.querySelector('#purchase-product-count').textContent=rows.length;
  document.querySelector('#purchase-total-qty').textContent=`${fmt(total)} 件`;
  document.querySelector('#purchase-risk-count').textContent=riskCount;
  document.querySelector('#replenishment-table tbody').innerHTML=rows.map(r=>{
    const cls=r.calculated>0?'orange':'gray'; const conclusion=r.calculated>0?r.conclusion:'库存已覆盖'; const basis=`前三月销量 ${fmt(r.m3)} 件 · 库存 ${fmt(r.stock)} · 在途 ${fmt(r.transit)}${r.stock===0?' · 当前库存为 0':''}`;
    return `<tr><td><b>${r.name}</b><small class="lot">${r.code}</small></td><td>全部医院 / 科室汇总</td><td>${fmt(r.m3)} 件</td><td>${fmt(r.avg)}</td><td>${fmt(r.stock)}</td><td>${fmt(r.transit)}</td><td>${totalDays} 天</td><td><b>${fmt(r.calculated)} 件</b></td><td><input class="plan-qty-input" data-plan-code="${r.code}" value="${r.finalQty}" type="number" min="0" step="1" /> 件</td><td><span class="table-status ${cls}">${conclusion}</span><small class="rule-mini">${basis}</small></td></tr>`;
  }).join('');
  const oldTotal=document.querySelector('#order-total');if(oldTotal)oldTotal.textContent=fmt(total);const oldKpi=document.querySelector('#kpi-order');if(oldKpi)oldKpi.innerHTML=`${fmt(total)} <em>件</em>`;
}

function openPurchaseEditor(record){
  editingPurchasePlanId=record?.planId||'';const row=record||{name:'',code:'',planMonth:'2026-11',finalQty:0,planStatus:'草案',note:''};
  document.querySelector('#purchase-editor-title').textContent=editingPurchasePlanId?'编辑采购计划':'新增采购计划';document.querySelector('#purchase-form-name').value=row.name||'';document.querySelector('#purchase-form-code').value=row.code||'';document.querySelector('#purchase-form-month').value=row.planMonth||'2026-11';document.querySelector('#purchase-form-qty').value=row.finalQty??0;document.querySelector('#purchase-form-status').value=row.planStatus||'草案';document.querySelector('#purchase-form-note').value=row.note||'';document.querySelector('#purchase-editor').hidden=false;document.querySelector('#purchase-form-name').focus();
}
function closePurchaseEditor(){editingPurchasePlanId='';document.querySelector('#purchase-editor').hidden=true}
function savePurchaseEditor(){
  const name=document.querySelector('#purchase-form-name').value.trim();const code=document.querySelector('#purchase-form-code').value.trim();const planMonth=document.querySelector('#purchase-form-month').value;const finalQty=Number(document.querySelector('#purchase-form-qty').value);const planStatus=document.querySelector('#purchase-form-status').value;const note=document.querySelector('#purchase-form-note').value.trim();
  if(!name||!code||!planMonth||!Number.isFinite(finalQty)||finalQty<0){toast('请补全耗材名称、编码、计划月份和有效订货量');return}
  const base=purchasePlanRows.find(r=>r.code===code)||replenishmentRows.find(r=>r.code===code)||{code,name,m3:0,avg:0,daily:0,stock:0,transit:0,suggested:0,conclusion:'人工维护'};
  if(editingPurchasePlanId){const row=purchasePlanRows.find(r=>r.planId===editingPurchasePlanId);if(row)Object.assign(row,{name,code,planMonth,finalQty,planStatus,note});toast('采购计划已修改')}else{purchaseSequence+=1;purchasePlanRows.push({...base,name,code,planMonth,finalQty,planStatus,note,planId:'PP-'+planMonth.replace('-','')+'-'+String(purchaseSequence).padStart(3,'0')});toast('采购计划已新增')}
  persistPurchasePlans();closePurchaseEditor();renderReplenishment();
}

function addDays(date,days){const value=new Date(date+'T00:00:00');value.setDate(value.getDate()+days);const pad=n=>String(n).padStart(2,'0');return value.getFullYear()+'-'+pad(value.getMonth()+1)+'-'+pad(value.getDate())}
function flowHistory(row){const warehouse=row.source==='医院退回'?'医院退回区':'本公司仓库';return [{date:row.date,title:row.source==='医院退回'?'医院退回入库':'采购入库',from:row.source==='医院退回'?row.sourceHospital:'上游厂家',to:warehouse,location:row.location,status:row.source==='医院退回'?'待复核':'已入库',note:row.note},{date:addDays(row.date,1),title:'库房处理',from:warehouse,to:row.location,location:row.location,status:row.status==='待复核'?'待复核':'已分配',note:'库管确认批号、数量和当前库位'},{date:addDays(row.date,2),title:'分配/送货去向',from:row.location,to:row.finalHospital==='待分配'?'待分配':row.finalHospital+' / '+row.department,location:row.finalHospital==='待分配'?'待分配':row.finalHospital,status:row.status,note:row.finalHospital==='待分配'?'等待替代批次或人工处理':row.note}]}
function openFlowRecord(row){
  document.querySelector('#flow-record-title').textContent=row.name+' · 批号 '+row.lot;document.querySelector('#flow-record-summary').innerHTML='<b>'+row.code+'</b><span>'+fmt(row.qty)+' 件</span><span>当前状态：'+row.status+'</span>';
  document.querySelector('#flow-record-tree').innerHTML=flowHistory(row).map((node,index)=>'<div class="flow-tree-node"><div class="flow-tree-dot">'+(index+1)+'</div><div class="flow-tree-content"><div class="flow-tree-meta"><b>'+node.date+'</b><span>'+node.title+'</span></div><div class="flow-tree-route"><strong>'+node.from+'</strong><i>→</i><strong>'+node.to+'</strong></div><small>库位：'+node.location+' · 状态：'+node.status+' · '+node.note+'</small></div></div>').join('');document.querySelector('#flow-record-modal').hidden=false;
}
function closeFlowRecord(){document.querySelector('#flow-record-modal').hidden=true}

function openDeliveryCorrectionEditor(record){
  correctionDraft=record;const correctionItems=record.details.map((detail,index)=>({detail,index})).filter(item=>allocationRuleState(item.detail).exception);document.querySelector('#delivery-correction-title').textContent='修正送货单异常 · '+record.deliveryNo;document.querySelector('#delivery-correction-summary').innerHTML='<b>'+record.hospital+' / '+record.department+'</b><span>'+correctionItems.length+' 项异常</span><span>当前状态：'+record.deliveryStatus+'</span>';
  document.querySelector('#delivery-correction-table tbody').innerHTML=correctionItems.map(item=>{const detail=item.detail;const index=item.index;const alternatives=catalogBatches.filter(b=>b.code===detail.code&&b.lot!==detail.lot);const options=[{lot:detail.lot,expire:detail.expire},...alternatives].map(b=>'<option value="'+b.lot+'" data-expire="'+b.expire+'" '+(b.lot===detail.lot?'selected':'')+'>'+b.lot+' · 有效期 '+b.expire+'</option>').join('');return '<tr><td><b>'+detail.name+'</b><small class="lot">'+detail.code+'</small></td><td>'+detail.lot+'<small>'+detail.expire+'</small></td><td><select data-correction-lot="'+index+'">'+options+'</select></td><td><input data-correction-reason="'+index+'" value="'+(detail.reason||'替换为可满足规则的批次')+'" /></td></tr>'}).join('');document.querySelector('#delivery-correction-editor').hidden=false;
}
function closeDeliveryCorrectionEditor(){correctionDraft=null;document.querySelector('#delivery-correction-editor').hidden=true}
function saveDeliveryCorrection(){
  if(!correctionDraft)return;const deliveryNo=correctionDraft.deliveryNo;correctionDraft.details.forEach((detail,index)=>{const select=document.querySelector('[data-correction-lot="'+index+'"]');if(!select)return;const reasonInput=document.querySelector('[data-correction-reason="'+index+'"]');const selectedLot=select.value;const replacement=catalogBatches.find(b=>b.code===detail.code&&b.lot===selectedLot);if(replacement&&replacement.lot!==detail.lot){detail.lot=replacement.lot;detail.expire=replacement.expire}detail.reason=reasonInput?.value.trim()||'已完成异常修正'});correctionDraft.deliveryStatus='待配送';persistDeliveryRecords();closeDeliveryCorrectionEditor();renderDelivery();toast(deliveryNo+' 已保存修正');
}

function renderReplenishment(){
  const lead=Number(document.querySelector('#lead-days').value)||0;const cover=Number(document.querySelector('#cover-days').value)||0;const safety=Number(document.querySelector('#safety-days').value)||0;const totalDays=lead+cover+safety;const query=document.querySelector('#purchase-search')?.value.trim().toLowerCase()||'';const status=document.querySelector('#purchase-status')?.value||'all';
  const sourceRows=purchasePlanRows.length?purchasePlanRows:replenishmentRows;const rows=sourceRows.filter(r=>(status==='all'||r.planStatus===status)&&(!query||(String(r.code)+String(r.name)).toLowerCase().includes(query))).map(r=>{const calculated=Math.max(0,Math.ceil(r.daily*totalDays-r.stock-r.transit));if(r.finalQty===undefined)r.finalQty=calculated;return {...r,calculated,finalQty:r.finalQty}});
  const total=rows.reduce((s,r)=>s+Number(r.finalQty||0),0);const riskCount=rows.filter(r=>r.stock===0).length;document.querySelector('#purchase-product-count').textContent=rows.length;document.querySelector('#purchase-total-qty').textContent=fmt(total)+' 件';document.querySelector('#purchase-risk-count').textContent=riskCount;
  document.querySelector('#replenishment-table tbody').innerHTML=rows.map(r=>{const cls=r.calculated>0?'orange':'gray';const conclusion=r.calculated>0?r.conclusion:'库存已覆盖';const basis='前三月销量 '+fmt(r.m3)+' 件 · 库存 '+fmt(r.stock)+' · 在途 '+fmt(r.transit)+(r.stock===0?' · 当前库存为 0':'');return '<tr><td><b>'+r.name+'</b><small class="lot">'+r.code+'</small><small class="plan-mini">'+r.planId+' · '+r.planMonth+'</small></td><td>全部医院 / 科室汇总</td><td>'+fmt(r.m3)+' 件</td><td>'+fmt(r.avg)+'</td><td>'+fmt(r.stock)+'</td><td>'+fmt(r.transit)+'</td><td>'+totalDays+' 天</td><td><b>'+fmt(r.calculated)+' 件</b></td><td><input class="plan-qty-input" data-plan-code="'+r.code+'" data-plan-id="'+r.planId+'" value="'+r.finalQty+'" type="number" min="0" step="1" /> 件</td><td><span class="table-status '+(r.planStatus==='已复核'?'green':r.planStatus==='已导出'?'gray':'orange')+'">'+(r.planStatus||'草案')+'</span></td><td><span class="table-status '+cls+'">'+conclusion+'</span><small class="rule-mini">'+basis+'</small></td><td><button class="row-action" data-purchase-edit="'+r.planId+'">编辑</button><button class="row-action danger-action" data-purchase-delete="'+r.planId+'">删除</button></td></tr>'}).join('')||'<tr><td colspan="12" style="text-align:center;color:#8d9aa6;padding:28px">没有匹配的采购计划</td></tr>';
  const oldTotal=document.querySelector('#order-total');if(oldTotal)oldTotal.textContent=fmt(total);const oldKpi=document.querySelector('#kpi-order');if(oldKpi)oldKpi.innerHTML=fmt(total)+' <em>件</em>';
}

function deltaText(value){const percent=value*100;return `${percent>=0?'+':''}${percent.toFixed(1)}%`}
function deltaClass(value){return value>0.01?'delta-up':value<-0.01?'delta-down':'delta-flat'}
function trendStats(row){const currentAvg=row.months.reduce((s,n)=>s+n,0)/row.months.length;return {currentAvg,yoy:(currentAvg-row.samePeriodLastYearAvg)/row.samePeriodLastYearAvg,mom:(row.lastMonth-row.previousMonth)/row.previousMonth,qoq:(currentAvg-row.previousQuarterAvg)/row.previousQuarterAvg,total:row.months.reduce((s,n)=>s+n,0)}}
function renderTrendCharts(rows,focus){
  const chartRows=focus?[focus]:rows.slice(0,6);const max=Math.max(...chartRows.flatMap(r=>{const s=trendStats(r);return [s.currentAvg,r.samePeriodLastYearAvg,r.previousQuarterAvg]}),1);
  document.querySelector('#trend-bars').innerHTML=chartRows.map(r=>{const s=trendStats(r);const values=[['当前3月均',s.currentAvg,'blue'],['去年同期',r.samePeriodLastYearAvg,'purple'],['上季度',r.previousQuarterAvg,'orange']];return `<div class="trend-bar-group"><b>${r.name}</b><small>${r.code}</small><div class="bar-stack">${values.map(v=>`<div class="chart-bar-row"><span>${v[0]}</span><div class="chart-track"><i class="${v[2]}" style="width:${Math.max(4,v[1]/max*100)}%"></i></div><strong>${fmt(v[1])}</strong></div>`).join('')}</div></div>`}).join('');
  const monthMax=Math.max(...chartRows.flatMap(r=>r.months),1);document.querySelector('#monthly-bars').innerHTML=chartRows.map(r=>`<div class="monthly-group"><b>${r.name}</b><div class="month-columns">${r.months.map((value,i)=>`<div class="month-column"><div class="month-value">${fmt(value)}</div><i style="height:${Math.max(8,value/monthMax*100)}%"></i><span>${['7月','8月','9月'][i]}</span></div>`).join('')}</div></div>`).join('');
}
function renderTrendAnalysis(){
  const code=document.querySelector('#trend-product').value;const direction=document.querySelector('#trend-direction').value;const query=document.querySelector('#trend-search').value.trim().toLowerCase();
  const rows=trendRows.filter(r=>{const s=trendStats(r);const dir=s.yoy>0.01||s.mom>0.01||s.qoq>0.01?'up':s.yoy<-0.01||s.mom<-0.01||s.qoq<-0.01?'down':'flat';return (code==='all'||r.code===code)&&(direction==='all'||dir===direction)&&(!query||`${r.code}${r.name}`.toLowerCase().includes(query))});
  const focus=code==='all'?null:trendRows.find(r=>r.code===code);const focusStats=focus&&trendStats(focus);document.querySelector('#trend-current-avg').textContent=focusStats?`${fmt(focusStats.currentAvg)} 件`:'选择耗材';document.querySelector('#trend-yoy-value').textContent=focusStats?deltaText(focusStats.yoy):'选择耗材';document.querySelector('#trend-mom-value').textContent=focusStats?deltaText(focusStats.mom):'选择耗材';document.querySelector('#trend-qoq-value').textContent=focusStats?deltaText(focusStats.qoq):'选择耗材';
  ['trend-yoy-value','trend-mom-value','trend-qoq-value'].forEach((id,i)=>{const value=focusStats?[focusStats.yoy,focusStats.mom,focusStats.qoq][i]:0;document.querySelector(`#${id}`).className=focusStats?deltaClass(value):''});
  renderTrendCharts(rows.length?rows:trendRows,focus);
  document.querySelector('#trend-table tbody').innerHTML=rows.map(r=>{const s=trendStats(r);return `<tr><td><b>${r.name}</b><small class="lot">${r.code} · ${r.unit}</small></td><td>${fmt(s.total)} 件</td><td>${fmt(s.currentAvg)} 件</td><td>${fmt(r.samePeriodLastYearAvg)} 件</td><td class="${deltaClass(s.yoy)}"><b>${deltaText(s.yoy)}</b></td><td class="${deltaClass(s.mom)}"><b>${deltaText(s.mom)}</b></td><td class="${deltaClass(s.qoq)}"><b>${deltaText(s.qoq)}</b></td><td><b>${fmt(r.forecast)} 件</b></td><td>${r.coverageDays===0?'<span class="table-status red">0 天</span>':`${r.coverageDays} 天`}</td><td>${r.returnRate.toFixed(1)}%</td><td>${r.sameLotRate}%</td><td>${r.risk}</td></tr>`}).join('')||'<tr><td colspan="12" style="text-align:center;color:#8d9aa6;padding:28px">没有匹配的趋势数据</td></tr>';
}

function renderFlow(){
  const source=document.querySelector('#flow-source').value;const status=document.querySelector('#flow-status').value;const destination=document.querySelector('#flow-destination').value;const query=document.querySelector('#flow-search').value.trim().toLowerCase();
  const rows=flowRows.filter(r=>(source==='all'||r.source===source)&&(status==='all'||r.status===status)&&(destination==='all'||r.finalHospital===destination)&&(!query||`${r.code}${r.name}${r.lot}${r.sourceHospital}${r.finalHospital}${r.department}`.toLowerCase().includes(query)));
  document.querySelector('#flow-count').textContent=rows.length;document.querySelector('#flow-reserved-count').textContent=rows.filter(r=>r.source==='仓库自留').length;document.querySelector('#flow-return-count').textContent=rows.filter(r=>r.source==='医院退回').length;document.querySelector('#flow-review-count').textContent=rows.filter(r=>r.status==='待复核').length;document.querySelector('#flow-risk-count').textContent=rows.filter(r=>r.status==='异常').length;
  const statusClass=statusValue=>statusValue==='异常'?'red':statusValue==='已送达'?'green':statusValue==='送货中'||statusValue==='待复核'?'orange':'gray';
  const nextAction=r=>r.status==='待复核'?'复核退回批次':r.status==='异常'?'处理异常':r.status==='已分配'?'进入送货清单':r.status==='送货中'?'跟进医院签收':'已完成';
  document.querySelector('#flow-table tbody').innerHTML=rows.map(r=>`<tr><td><b>${r.name}</b><small class="lot">${r.code} · 批号 ${r.lot}</small><small>${r.id}</small></td><td><span class="table-status ${r.source==='医院退回'?'orange':'green'}">${r.source}</span><small>${r.date}</small></td><td>${r.location}</td><td><span class="table-status ${statusClass(r.status)}">${r.status}</span></td><td><b>${r.sourceHospital}</b><small>${r.source==='医院退回'?'医院退回':'库房入库'}</small></td><td><b>${r.finalHospital}</b><small>${r.department}</small></td><td>${fmt(r.qty)} 件</td><td><span class="table-status ${r.status==='异常'||r.status==='待复核'?'orange':'gray'}">${nextAction(r)}</span></td><td><button class="row-action" data-flow-detail="${r.id}">查看记录</button></td></tr>`).join('')||'<tr><td colspan="9" style="text-align:center;color:#8d9aa6;padding:28px">没有匹配的批次流转记录</td></tr>';
}

function buildDeliveryOrders(rows){
  const grouped=new Map();
  rows.filter(r=>r.qty>0&&r.hospital!=='未能分配完').forEach(r=>{const meta=allocationMeta(r);const key=`${r.hospital}||${meta.departmentName}||2026-11-07`;if(!grouped.has(key))grouped.set(key,{hospital:r.hospital,department:meta.departmentName,deliveryDate:'2026-11-07',deliveryStatus:'待配送',details:[]});const order=grouped.get(key);order.details.push({...r,department:meta.departmentName})});
  const orders=[...grouped.values()];orders.forEach((order,index)=>{const hasException=order.details.some(detail=>allocationRuleState(detail).exception);order.deliveryStatus=hasException?'异常':index===0?'待配送':index===1?'送货中':'送货完成';order.deliveryNo=`DL-202611-${String(index+1).padStart(3,'0')}`});return orders;
}
function seedDeliveryRecords(){
  try{const saved=JSON.parse(localStorage.getItem(DELIVERY_STORAGE_KEY)||'null');if(Array.isArray(saved)&&saved.length&&saved.every(r=>Array.isArray(r.details))){deliveryRecords=saved;deliverySequence=Math.max(...saved.map(r=>Number(String(r.deliveryNo||'').split('-').pop())||0),0);return}}catch(error){localStorage.removeItem(DELIVERY_STORAGE_KEY)}
  deliveryRecords=buildDeliveryOrders(allocationRows);deliverySequence=deliveryRecords.length;persistDeliveryRecords();
}
function persistDeliveryRecords(){localStorage.setItem(DELIVERY_STORAGE_KEY,JSON.stringify(deliveryRecords))}
function renderDeliveryDetailEditor(){
  const details=deliveryDraft?.details||[];document.querySelector('#delivery-detail-count').textContent=`${details.length} 条`;
  document.querySelector('#delivery-detail-editor-table tbody').innerHTML=details.map((detail,index)=>`<tr><td><b>${detail.name}</b><small class="lot">${detail.code}</small></td><td>${detail.lot}</td><td>${fmt(detail.qty)} 件</td><td>${detail.expire}</td><td><button class="row-action" data-delivery-detail-edit="${index}">编辑</button><button class="row-action danger-action" data-delivery-detail-delete="${index}">删除</button></td></tr>`).join('')||'<tr><td colspan="5" style="text-align:center;color:#8d9aa6;padding:18px">尚未添加产品明细</td></tr>';
}
function clearDeliveryDetailForm(){editingDeliveryDetailIndex=-1;document.querySelector('#delivery-detail-form-title').textContent='新增产品明细';document.querySelector('#delivery-detail-save').textContent='新增产品明细';document.querySelector('#delivery-form-name').value='';document.querySelector('#delivery-form-code').value='';document.querySelector('#delivery-form-lot').value='';document.querySelector('#delivery-form-qty').value='1';document.querySelector('#delivery-form-expire').value='2027-03-31';document.querySelector('#delivery-form-reason').value='人工维护送货单'}
function openDeliveryDetailEditor(index=-1){if(!deliveryDraft)return;if(index>=0)loadDeliveryDetailForm(index);else clearDeliveryDetailForm();document.querySelector('#delivery-detail-editor').hidden=false;document.querySelector('#delivery-form-name').focus()}
function closeDeliveryDetailEditor(){document.querySelector('#delivery-detail-editor').hidden=true;editingDeliveryDetailIndex=-1}
function loadDeliveryDetailForm(index){const detail=deliveryDraft.details[index];if(!detail)return;editingDeliveryDetailIndex=index;document.querySelector('#delivery-detail-form-title').textContent=`编辑产品明细 ${index+1}`;document.querySelector('#delivery-detail-save').textContent='保存产品明细';document.querySelector('#delivery-form-name').value=detail.name;document.querySelector('#delivery-form-code').value=detail.code;document.querySelector('#delivery-form-lot').value=detail.lot;document.querySelector('#delivery-form-qty').value=detail.qty;document.querySelector('#delivery-form-expire').value=detail.expire;document.querySelector('#delivery-form-reason').value=detail.reason||''}
function saveDeliveryDetailDraft(){
  const name=document.querySelector('#delivery-form-name').value.trim();const code=document.querySelector('#delivery-form-code').value.trim();const lot=document.querySelector('#delivery-form-lot').value.trim();const qty=Number(document.querySelector('#delivery-form-qty').value);const expire=document.querySelector('#delivery-form-expire').value;const reason=document.querySelector('#delivery-form-reason').value.trim();
  const product=matchCatalogProduct(code)||matchCatalogProduct(name);const batch=catalogBatches.find(b=>b.code===code&&b.lot===lot);if(!name||!code||!lot||!Number.isFinite(qty)||qty<=0){toast('请补全商品、批号和有效数量，数量必须大于 0');return}if(!product||product.code!==code){toast('耗材名称或编码未匹配商品库，请选择系统推荐商品');return}if(!batch){toast('当前批号未匹配库存批次，请选择推荐批号');return}
  const detail={name:product.name,code,lot,qty,expire:batch.expire,reason:reason||'人工维护送货单',hospital:deliveryDraft.hospital,department:deliveryDraft.department};if(editingDeliveryDetailIndex>=0)deliveryDraft.details[editingDeliveryDetailIndex]=detail;else deliveryDraft.details.push(detail);renderDeliveryDetailEditor();closeDeliveryDetailEditor();toast('产品明细已加入本张送货单');
}
function openDeliveryEditor(record){
  editingDeliveryNo=record?.deliveryNo||'';deliveryDraft=record?{...record,details:record.details.map(detail=>({...detail}))}:{deliveryNo:'',hospital:'中国人民解放军空军第九八六医院',department:'检验科',deliveryDate:'2026-11-07',deliveryStatus:'待配送',details:[]};
  document.querySelector('#delivery-editor-title').textContent=editingDeliveryNo?'编辑送货单':'新增送货单';document.querySelector('#delivery-form-hospital').value=deliveryDraft.hospital;document.querySelector('#delivery-form-department').value=deliveryDraft.department;document.querySelector('#delivery-form-date').value=deliveryDraft.deliveryDate;document.querySelector('#delivery-form-status').value=deliveryDraft.deliveryStatus;clearDeliveryDetailForm();renderDeliveryDetailEditor();document.querySelector('#delivery-editor').hidden=false;
}
function closeDeliveryEditor(){closeDeliveryDetailEditor();editingDeliveryNo='';deliveryDraft=null;editingDeliveryDetailIndex=-1;document.querySelector('#delivery-editor').hidden=true}
function saveDeliveryEditor(){
  const hospital=document.querySelector('#delivery-form-hospital').value;const department=document.querySelector('#delivery-form-department').value.trim();const deliveryDate=document.querySelector('#delivery-form-date').value;const deliveryStatus=document.querySelector('#delivery-form-status').value;
  if(!hospital||!department||!deliveryDate||!deliveryDraft?.details.length){toast('请补全送货单信息，并至少添加一个产品明细');return}
  const details=deliveryDraft.details.map(detail=>({...detail,hospital,department}));
  if(editingDeliveryNo){const record=deliveryRecords.find(r=>r.deliveryNo===editingDeliveryNo);if(record)Object.assign(record,{hospital,department,deliveryDate,deliveryStatus,details});toast(`送货单 ${editingDeliveryNo} 已修改，可继续纠正`)}else{deliverySequence+=1;deliveryRecords.push({deliveryNo:`DL-202611-${String(deliverySequence).padStart(3,'0')}`,hospital,department,deliveryDate,deliveryStatus,details});toast('已新增送货单，可继续编辑产品明细')}
  persistDeliveryRecords();closeDeliveryEditor();renderDelivery();
}
function renderDelivery(){
  const status=document.querySelector('#delivery-status').value;const hospital=document.querySelector('#delivery-hospital').value;const query=document.querySelector('#delivery-search').value.trim().toLowerCase();
  const groups=deliveryRecords.filter(order=>{const q=`${order.hospital}${order.department}${order.deliveryNo}${(order.details||[]).map(detail=>`${detail.name}${detail.code}${detail.lot}`).join('')}`.toLowerCase();return (status==='all'||order.deliveryStatus===status)&&(hospital==='all'||order.hospital===hospital)&&(!query||q.includes(query))}).map(order=>{const details=order.details||[];const exceptionCount=details.filter(detail=>allocationRuleState(detail).exception).length;return {...order,details,products:new Set(details.map(detail=>detail.code)),exceptionCount:order.deliveryStatus==='异常'?Math.max(exceptionCount,1):exceptionCount}});
  document.querySelector('#delivery-total-count').textContent=groups.length;document.querySelector('#delivery-pending-count').textContent=groups.filter(g=>g.deliveryStatus==='待配送').length;document.querySelector('#delivery-transit-count').textContent=groups.filter(g=>g.deliveryStatus==='送货中').length;document.querySelector('#delivery-completed-count').textContent=groups.filter(g=>g.deliveryStatus==='送货完成').length;document.querySelector('#delivery-exception-count').textContent=groups.filter(g=>g.deliveryStatus==='异常'||g.exceptionCount).length;document.querySelector('#delivery-task-state').textContent=groups.length?`已生成 ${groups.length} 张送货单`:'待生成送货单';
  const statusClass=value=>value==='异常'?'red':value==='送货完成'?'green':'orange';
  document.querySelector('#delivery-table tbody').innerHTML=groups.map((g,index)=>{const detailId=`delivery-detail-${index}`;const nextAction=g.deliveryStatus==='待配送'?'开始送货':g.deliveryStatus==='送货中'?'标记完成':g.deliveryStatus==='异常'?'修正数据':'查看记录';const nextButton=g.deliveryStatus==='异常'?`<button class="row-action" data-delivery-edit="${g.deliveryNo}">${nextAction}</button>`:`<button class="row-action" data-delivery-status="${g.deliveryNo}" data-next-status="${g.deliveryStatus==='待配送'?'送货中':g.deliveryStatus==='送货中'?'送货完成':g.deliveryStatus}">${nextAction}</button>`;return `<tr class="task-group-row"><td><span class="table-status ${statusClass(g.deliveryStatus)}">${g.deliveryStatus}</span></td><td><b>${g.deliveryNo}</b></td><td><b>${g.hospital}</b><small>${g.department}</small></td><td>${g.deliveryDate}</td><td><b>${g.products.size} 种</b></td><td>${g.details.length} 条批次明细</td><td><span class="table-status ${g.exceptionCount?'red':'green'}">${g.exceptionCount?`${g.exceptionCount} 项异常`:'无异常'}</span></td><td><button class="row-action" data-delivery-detail="${detailId}">查看明细</button><button class="row-action" data-delivery-edit="${g.deliveryNo}">编辑</button>${nextButton}</td></tr><tr class="task-detail-row" id="${detailId}" hidden><td colspan="8"><div class="task-detail-box"><div class="detail-title"><b>${g.hospital} / ${g.department} · 送货明细</b><span>${g.details.length} 条 · ${g.deliveryStatus}</span></div><table class="nested-table"><thead><tr><th>耗材</th><th>批号</th><th>数量</th><th>有效期至</th><th>分配原因</th></tr></thead><tbody>${g.details.map(r=>`<tr><td><b>${r.name}</b><small class="lot">${r.code}</small></td><td>${r.lot}</td><td>${fmt(r.qty)} 件</td><td>${r.expire}</td><td>${r.reason}</td></tr>`).join('')}</tbody></table></div></td></tr>`}).join('')||'<tr><td colspan="8" style="text-align:center;color:#8d9aa6;padding:28px">没有匹配的送货任务</td></tr>';
}

function exportPurchasePlan(){
  const escape=value=>String(value??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
  const lead=Number(document.querySelector('#lead-days').value)||0;const cover=Number(document.querySelector('#cover-days').value)||0;const safety=Number(document.querySelector('#safety-days').value)||0;const totalDays=lead+cover+safety;
  const headers=['耗材编码','耗材名称','下游需求范围','前三月销量','月均销量','可用库存','有效在途','计划需求天数','计算订货量','复核后订货量'];
  const body=(purchasePlanRows.length?purchasePlanRows:replenishmentRows).map(r=>{const calculated=Math.max(0,Math.ceil(r.daily*totalDays-r.stock-r.transit));return [r.code,r.name,'全部医院 / 科室汇总',r.m3,r.avg,r.stock,r.transit,totalDays,calculated,r.finalQty??calculated]});
  const table=`<html><head><meta charset="utf-8"></head><body><table border="1"><thead><tr>${headers.map(escape).map(v=>`<th>${v}</th>`).join('')}</tr></thead><tbody>${body.map(row=>`<tr>${row.map(v=>`<td>${escape(v)}</td>`).join('')}</tr>`).join('')}</tbody></table></body></html>`;
  const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([table],{type:'application/vnd.ms-excel;charset=utf-8'}));link.download='公司采购计划-2026-11.xls';link.click();URL.revokeObjectURL(link.href);toast('采购计划已导出为 Excel，可发送给上游公司');
}

document.querySelectorAll('.nav-item').forEach(btn=>btn.addEventListener('click',()=>showView(btn.dataset.view)));
document.querySelectorAll('[data-jump]').forEach(btn=>btn.addEventListener('click',()=>showView(btn.dataset.jump)));
document.querySelectorAll('[data-view]').forEach(btn=>btn.addEventListener('keydown',e=>{if(e.key==='Enter')btn.click()}));
document.querySelector('#allocation-hospital').addEventListener('change',renderAllocation);
document.querySelector('#allocation-department').addEventListener('change',renderAllocation);
document.querySelector('#allocation-status').addEventListener('change',renderAllocation);
document.querySelector('#allocation-sort').addEventListener('change',renderAllocation);
document.querySelector('#allocation-search').addEventListener('input',renderAllocation);
document.querySelector('#run-allocation').addEventListener('click',()=>{document.querySelector('#allocation-task-state').textContent='已生成 11 月库存分配';renderAllocation();toast('已按已审核需求和医院、科室规则生成库存分配任务')});
document.querySelector('#add-allocation').addEventListener('click',()=>openAllocationEditor());
document.querySelector('#allocation-editor-close').addEventListener('click',closeAllocationEditor);
document.querySelector('#allocation-editor-cancel').addEventListener('click',closeAllocationEditor);
document.querySelector('#allocation-editor-save').addEventListener('click',saveAllocationEditor);
document.querySelector('#allocation-form-name').addEventListener('input',()=>syncAllocationCatalog('name'));
document.querySelector('#allocation-form-code').addEventListener('input',()=>syncAllocationCatalog('code'));
document.querySelector('#allocation-form-lot').addEventListener('input',()=>syncAllocationCatalog('lot'));
document.querySelector('#allocation-table').addEventListener('click',e=>{const edit=e.target.closest('[data-allocation-edit]');const del=e.target.closest('[data-allocation-delete]');if(!edit&&!del)return;e.stopImmediatePropagation();const lot=(edit||del).dataset.allocationEdit||(edit||del).dataset.allocationDelete;const row=allocationRows.find(r=>r.lot===lot);if(del)deleteAllocationRow(row);else openAllocationEditor(row)},true);
document.querySelector('#allocation-exception-table').addEventListener('click',e=>{const edit=e.target.closest('[data-allocation-edit]');const del=e.target.closest('[data-allocation-delete]');if(!edit&&!del)return;e.stopImmediatePropagation();const lot=(edit||del).dataset.allocationEdit||(edit||del).dataset.allocationDelete;const row=allocationRows.find(r=>r.lot===lot);if(del)deleteAllocationRow(row);else openAllocationEditor(row)},true);
const editAllocationRow=e=>{const button=e.target.closest('[data-allocation-edit]');if(!button)return;const row=allocationRows.find(r=>r.lot===button.dataset.allocationEdit);if(!row)return;const value=window.prompt(`修改 ${row.name}（批号 ${row.lot}）的分配数量`,row.qty);if(value===null)return;const qty=Number(value);if(!Number.isFinite(qty)||qty<0){toast('请输入有效的非负数量');return}row.qty=qty;renderAllocation();toast('耗材明细已修改，并保留修改记录')};
document.querySelector('#allocation-table').addEventListener('click',e=>{const detailButton=e.target.closest('[data-allocation-detail]');if(detailButton){const detail=document.querySelector(`#${detailButton.dataset.allocationDetail}`);if(detail){detail.hidden=!detail.hidden;detailButton.textContent=detail.hidden?'查看耗材明细':'收起耗材明细'}return}editAllocationRow(e)});
document.querySelector('#allocation-exception-table').addEventListener('click',editAllocationRow);
document.querySelector('#push-hospital').addEventListener('change',renderPush);
document.querySelector('#push-department').addEventListener('change',renderPush);
document.querySelector('#push-status').addEventListener('change',renderPush);
document.querySelector('#push-search').addEventListener('input',renderPush);
document.querySelector('#generate-push').addEventListener('click',()=>{document.querySelector('#push-task-state').textContent='已生成 11 月需求计划草案';renderPush();toast('已按各科室近三个月用量生成下月需求计划')});
document.querySelector('#push-table').addEventListener('click',e=>{const detailButton=e.target.closest('[data-push-detail]');if(detailButton){const detail=document.querySelector(`#${detailButton.dataset.pushDetail}`);const groupKey=detailButton.dataset.pushGroup;if(detail){detail.hidden=!detail.hidden;detailButton.textContent=detail.hidden?'查看耗材明细':'收起耗材明细';if(detail.hidden)pushExpandedGroups.delete(groupKey);else pushExpandedGroups.add(groupKey)}return}const button=e.target.closest('[data-push-edit]');if(!button)return;const row=pushRows.find(r=>`${r.code}-${r.hospital}`===button.dataset.pushEdit);if(!row)return;const value=window.prompt(`复核 ${row.name} 的建议推送量`,row.qty);if(value===null)return;const qty=Number(value);if(!Number.isFinite(qty)||qty<0){toast('请输入有效的非负数量');return}const groupKey=`${row.hospital}||${row.department}`;pushExpandedGroups.add(groupKey);row.qty=qty;row.status='已审核';renderPush();toast(`${row.name} 已完成库管审核，已局部更新当前科室任务`) });
document.querySelector('#run-replenishment').addEventListener('click',()=>{renderReplenishment();toast('已按当前参数生成公司采购计划，可复核后导出')});
document.querySelector('#add-purchase-plan').addEventListener('click',()=>openPurchaseEditor());
document.querySelector('#purchase-editor-close').addEventListener('click',closePurchaseEditor);
document.querySelector('#purchase-editor-cancel').addEventListener('click',closePurchaseEditor);
document.querySelector('#purchase-editor-save').addEventListener('click',savePurchaseEditor);
document.querySelector('#purchase-form-name').addEventListener('input',()=>syncPurchaseCatalog('name'));
document.querySelector('#purchase-form-code').addEventListener('input',()=>syncPurchaseCatalog('code'));
document.querySelector('#purchase-status').addEventListener('change',renderReplenishment);
document.querySelector('#purchase-search').addEventListener('input',renderReplenishment);
document.querySelector('#replenishment-table').addEventListener('click',e=>{const edit=e.target.closest('[data-purchase-edit]');if(edit){const row=purchasePlanRows.find(r=>r.planId===edit.dataset.purchaseEdit);if(row)openPurchaseEditor(row);return}const del=e.target.closest('[data-purchase-delete]');if(del){if(!window.confirm('确定删除这条采购计划吗？删除后将无法在列表中恢复。'))return;purchasePlanRows=purchasePlanRows.filter(r=>r.planId!==del.dataset.purchaseDelete);persistPurchasePlans();renderReplenishment();toast('采购计划已删除')}});
document.querySelector('#replenishment-table').addEventListener('change',e=>{const id=e.target.dataset.planId;if(!id)return;e.stopImmediatePropagation();const row=purchasePlanRows.find(x=>x.planId===id);const qty=Number(e.target.value);if(row&&Number.isFinite(qty)&&qty>=0){row.finalQty=qty;row.planStatus='已复核';persistPurchasePlans();renderReplenishment();toast(row.name+' 的最终订货量已修改并标记为已复核')}} ,true);
document.querySelector('#replenishment-table').addEventListener('change',e=>{const code=e.target.dataset.planCode;if(!code)return;const row=replenishmentRows.find(x=>x.code===code);const qty=Number(e.target.value);if(row&&Number.isFinite(qty)&&qty>=0){row.finalQty=qty;renderReplenishment();toast(`${row.name} 的最终订货量已修改`)}});
document.querySelector('#export-purchase-plan').addEventListener('click',exportPurchasePlan);
document.querySelector('#delivery-status').addEventListener('change',renderDelivery);
document.querySelector('#delivery-hospital').addEventListener('change',renderDelivery);
document.querySelector('#delivery-search').addEventListener('input',renderDelivery);
document.querySelector('#add-delivery').addEventListener('click',()=>openDeliveryEditor());
document.querySelector('#delivery-editor-close').addEventListener('click',closeDeliveryEditor);
document.querySelector('#delivery-editor-cancel').addEventListener('click',closeDeliveryEditor);
document.querySelector('#delivery-editor-save').addEventListener('click',saveDeliveryEditor);
document.querySelector('#delivery-detail-add-top').addEventListener('click',()=>openDeliveryDetailEditor());
document.querySelector('#delivery-detail-close').addEventListener('click',closeDeliveryDetailEditor);
document.querySelector('#delivery-detail-save').addEventListener('click',saveDeliveryDetailDraft);
document.querySelector('#delivery-detail-clear').addEventListener('click',clearDeliveryDetailForm);
document.querySelector('#delivery-detail-editor-table').addEventListener('click',e=>{const editButton=e.target.closest('[data-delivery-detail-edit]');if(editButton){openDeliveryDetailEditor(Number(editButton.dataset.deliveryDetailEdit));return}const deleteButton=e.target.closest('[data-delivery-detail-delete]');if(!deleteButton)return;const index=Number(deleteButton.dataset.deliveryDetailDelete);if(!deliveryDraft?.details[index])return;if(!window.confirm('确定删除这条产品明细吗？删除后保存送货单才会正式生效。'))return;deliveryDraft.details.splice(index,1);renderDeliveryDetailEditor();toast('产品明细已删除，可继续补充或保存送货单')});
document.querySelector('#delivery-form-name').addEventListener('input',()=>syncDeliveryDetailCatalog('name'));
document.querySelector('#delivery-form-code').addEventListener('input',()=>syncDeliveryDetailCatalog('code'));
document.querySelector('#delivery-form-lot').addEventListener('input',()=>syncDeliveryDetailCatalog('lot'));
document.querySelector('#delivery-table').addEventListener('click',e=>{const button=e.target.closest('[data-delivery-edit]');if(button&&button.textContent.includes('修正数据')){e.stopImmediatePropagation();const record=deliveryRecords.find(r=>r.deliveryNo===button.dataset.deliveryEdit);if(record)openDeliveryCorrectionEditor(record)}},true);
document.querySelector('#delivery-correction-close').addEventListener('click',closeDeliveryCorrectionEditor);
document.querySelector('#delivery-correction-cancel').addEventListener('click',closeDeliveryCorrectionEditor);
document.querySelector('#delivery-correction-save').addEventListener('click',saveDeliveryCorrection);
document.querySelector('#create-delivery').addEventListener('click',()=>{showView('delivery');renderDelivery();toast('已按当前分配任务生成送货清单')});
document.querySelector('#delivery-table').addEventListener('click',e=>{const detailButton=e.target.closest('[data-delivery-detail]');if(detailButton){const detail=document.querySelector(`#${detailButton.dataset.deliveryDetail}`);if(detail){detail.hidden=!detail.hidden;detailButton.textContent=detail.hidden?'查看明细':'收起明细'}return}const editButton=e.target.closest('[data-delivery-edit]');if(editButton){const record=deliveryRecords.find(r=>r.deliveryNo===editButton.dataset.deliveryEdit);if(record)openDeliveryEditor(record);return}const statusButton=e.target.closest('[data-delivery-status]');if(statusButton){const record=deliveryRecords.find(r=>r.deliveryNo===statusButton.dataset.deliveryStatus);if(record){record.deliveryStatus=statusButton.dataset.nextStatus;persistDeliveryRecords();renderDelivery();toast(`${record.deliveryNo} 已更新为“${record.deliveryStatus}”`)}return}});
document.querySelector('#flow-source').addEventListener('change',renderFlow);
document.querySelector('#flow-status').addEventListener('change',renderFlow);
document.querySelector('#flow-destination').addEventListener('change',renderFlow);
document.querySelector('#flow-search').addEventListener('input',renderFlow);
document.querySelector('#flow-table').addEventListener('click',e=>{const button=e.target.closest('[data-flow-detail]');if(!button)return;e.stopImmediatePropagation();const row=flowRows.find(r=>r.id===button.dataset.flowDetail);if(row)openFlowRecord(row)},true);
document.querySelector('#flow-record-close').addEventListener('click',closeFlowRecord);
document.querySelector('#flow-record-cancel').addEventListener('click',closeFlowRecord);
document.querySelector('#flow-table').addEventListener('click',e=>{const button=e.target.closest('[data-flow-detail]');if(!button)return;const row=flowRows.find(r=>r.id===button.dataset.flowDetail);if(row)toast(`${row.id}：${row.name} 批号 ${row.lot} 当前状态为“${row.status}”，最终去向为 ${row.finalHospital} / ${row.department}`)});
document.querySelector('#trend-product').innerHTML+=trendRows.map(r=>`<option value="${r.code}">${r.name}</option>`).join('');
document.querySelector('#trend-product').addEventListener('change',renderTrendAnalysis);
document.querySelector('#trend-direction').addEventListener('change',renderTrendAnalysis);
document.querySelector('#trend-search').addEventListener('input',renderTrendAnalysis);
document.querySelector('#refresh-trends').addEventListener('click',()=>{renderTrendAnalysis();toast('趋势分析已按当前周期刷新')});
document.querySelector('#refresh-btn').addEventListener('click',()=>{renderAllocation();renderPush();renderDelivery();renderFlow();renderTrendAnalysis();renderReplenishment();checkMockApi();toast('数据视图已刷新，当前仍为 Mock 快照')});
document.querySelector('#add-shelf').addEventListener('click',()=>{showView('replenishment');setTimeout(()=>document.querySelector('#replenishment-table input')?.focus(),250);toast('已打开厂家最新效期维护入口')});
document.querySelector('#automation-toggle').addEventListener('change',e=>toast(e.target.checked?'自动任务已启用':'自动任务已暂停'));
document.querySelector('#rule-product').addEventListener('change',e=>{selectedProductCode=e.target.value;renderConfig()});
document.querySelector('#save-config').addEventListener('click',saveCurrentRule);
document.querySelector('#save-config-top').addEventListener('click',saveCurrentRule);
document.querySelector('#add-department').addEventListener('click',()=>{const name=window.prompt('请输入新科室名称');if(!name)return;const hospital=selectedHospital();const code=`${hospital.code}-D${hospital.departments.length+1}`;hospital.departments.push({code,name,rule:{...hospital.rule},productRules:[]});selectedDepartmentCode=code;selectedProductCode='';renderConfig();toast(`已新增科室：${name}`)});
document.querySelector('#add-hospital').addEventListener('click',()=>{const name=window.prompt('请输入新医院名称');if(!name)return;const code=`MOCK-${hospitalRuleData.length+1}`;hospitalRuleData.push({code,name,type:'待维护',rule:{...ruleDefaults},departments:[]});selectedHospitalCode=code;selectedDepartmentCode='';selectedProductCode='';renderConfig();toast(`已新增医院：${name}`)});
document.querySelector('#test-config').addEventListener('click',()=>{const h=selectedHospital();const d=selectedDepartment();const rule=editableRule();renderAllocation();showView('allocation');toast(`模拟建议已刷新：${h.name} / ${d?.name||'医院默认'} 按效期 ${rule.shelfMonths} 个月、同批次 ${rule.sameLotMonths||0} 个月执行`)});
document.querySelector('#system-refresh').addEventListener('click',()=>{checkMockApi();toast('接口和自动任务状态已刷新')});
 populateCatalogOptions();seedPurchasePlans();seedDeliveryRecords();renderAllocation();renderPush();renderDelivery();renderFlow();renderTrendAnalysis();renderReplenishment();checkMockApi();
renderConfig();
