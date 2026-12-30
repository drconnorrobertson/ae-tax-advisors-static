const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
function run(removeIndex,slug){
 let focused=-1,handler;const rs=[];
 function row(id){return {id,querySelector:s=>s==='legend'?{set textContent(v){}}:s==='textarea'?{focus(){focused=id;}}:{hidden:false},remove(){rs.splice(rs.indexOf(this),1);},cloneNode(){return row(99);}};}
 rs.push(row(0),row(1),row(2));const rows={querySelector:s=>rs[0],querySelectorAll:()=>rs,children:rs};
 const workbook={querySelector:s=>s==='[data-rows]'?rows:{textContent:''},addEventListener:(e,f)=>{if(e==='click')handler=f;},contains:()=>true,getAttribute:()=>slug};
 vm.runInNewContext(fs.readFileSync(process.argv[2],'utf8'),{document:{getElementById:()=>null,querySelector:()=>workbook},Array,String,Math});
 const chosen=rs[removeIndex];handler({target:{closest:()=>({hasAttribute:k=>k==='data-remove',closest:()=>chosen})}});
 assert.equal(rs.length,2);return focused;
}
assert.equal(run(0,'tax-advisor-document-request-tracker'),1);assert.equal(run(1,'tax-advisor-document-request-tracker'),2);assert.equal(run(2,'tax-advisor-document-request-tracker'),1);assert.equal(run(0,'tax-advisor-proposal-assumption-register'),1);assert.equal(run(1,'tax-advisor-proposal-assumption-register'),2);assert.equal(run(2,'tax-advisor-proposal-assumption-register'),1);assert.equal(run(1,'other-workbook'),-1);console.log('PASS: first/middle/last-row focus in document and proposal worksheets; unchanged other workbook behavior');
