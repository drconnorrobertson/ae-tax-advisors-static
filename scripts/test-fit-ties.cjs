const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8');const code=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]).find(x=>x.includes("getElementById('advisor-fit-form')"));assert.ok(code,'Missing fit assessment');
const ids=['fit-need','fit-profile','fit-implementation','fit-budget','fit-wealth'],keys=['ae','peter','prime','rainwater','neil'],nodes={},box={hidden:true,innerHTML:'',scrollIntoView(){}};let submit;
ids.forEach(id=>nodes[id]={value:''});nodes['advisor-fit-result']=box;nodes['advisor-fit-form']={addEventListener:(type,fn)=>{assert.equal(type,'submit');submit=fn}};
vm.runInNewContext(code,{document:{getElementById:id=>nodes[id]},Object,Math});
const urls={ae:'/tax-advisor-for-businesses-under-5-million-profit/',peter:'/compare/peter-holtz-cpa-vs-ae-tax/',prime:'/compare/prime-path-advisory-vs-ae-tax/',rainwater:'/compare/rainwater-cpa-vs-ae-tax/',neil:'/compare/neil-jesani-advisors-vs-ae-tax/'};
let count=0;for(const a of keys)for(const b of keys)for(const c of keys)for(const d of keys)for(const e of ['neutral','neil']){
 const values=[a,b,c,d,e];ids.forEach((id,i)=>nodes[id].value=values[i]);submit({preventDefault(){}});
 const counts=keys.map(k=>values.filter(v=>v===k).length),expected=keys.filter((k,i)=>counts[i]===Math.max(...counts)).map(k=>urls[k]).sort();const actual=[...box.innerHTML.matchAll(/href="([^"]+)"/g)].map(x=>x[1]).sort();assert.deepEqual(actual,expected,values.join(','));assert.equal(box.hidden,false);count++;
}
console.log('PASS: '+count+' valid answer combinations, including unique winners and every possible top tie');
