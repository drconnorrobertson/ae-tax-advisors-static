const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const h=fs.readFileSync(process.argv[2],'utf8'),code=h.match(/<script>\s*\(\(\) => \{\s*const form = document.getElementById\('project-cost-form'\);[\s\S]*?<\/script>/)[0].replace(/^<script>|<\/script>$/g,'');
const fields=['business','personal','amended','scheduleC','scheduleCProperties','scheduleE','inboundK1','outboundK1','newScheduleE','disposedProperties','partnerChanges','payrollSetups','rdCreditYears','bookkeepingCleanup','bookkeepingMonths'];
const events={},elements={advisory:{value:'7800',addEventListener:(e,f)=>events.advisory=f}};
fields.forEach(k=>elements[k]={value:'0'});const result={textContent:''};let valid=true;
const form={elements,addEventListener:(e,f)=>events[e]=f,reportValidity:()=>valid};
vm.runInNewContext(code,{document:{getElementById:id=>id==='project-cost-form'?form:result},Intl,Number});
const submit=()=>events.submit({preventDefault(){}});
submit();assert.match(result.textContent,/\$7,800/);
elements.business.value='2';elements.personal.value='1';elements.scheduleE.value='2';events.input();assert.match(result.textContent,/Calculate again/);submit();assert.match(result.textContent,/\$12,300/);
elements.advisory.value='0';events.advisory();events.change();assert.equal(elements.personal.disabled,true);assert.equal(elements.personal.value,0);assert.match(result.textContent,/Calculate again/);submit();assert.match(result.textContent,/\$3,500/);
elements.advisory.value='9800';events.advisory();assert.equal(elements.personal.disabled,false);fields.forEach(k=>elements[k].value='100');submit();assert.match(result.textContent,/\$1,974,800/);
valid=false;events.input();submit();assert.match(result.textContent,/Calculate again/);
console.log('PASS: default, independent mixed arithmetic, edit invalidation, advisory scope reset, upper boundary, invalid form');

// Independently reconcile the quote a rental owner sees with the advisory schedule.
valid = true;
fields.forEach(k => elements[k].value = '0');
elements.advisory.value = '7800';
events.advisory();
elements.scheduleE.value = '2';
submit();
assert.ok(result.textContent.includes('Preliminary budget: $8,300.'));
assert.ok(result.textContent.includes('two payments of $3,900 each'));
assert.ok(result.textContent.includes('Schedule E rental base fees: 2 × $250 = $500'));
assert.ok(result.textContent.includes('Fees outside the two advisory payments: $500.'));
assert.doesNotMatch(result.textContent, /New Schedule E properties/);

elements.newScheduleE.value = '1';
events.input();
assert.doesNotMatch(result.textContent, /\$/);
submit();
assert.ok(result.textContent.includes('New Schedule E properties: 1 × $250 = $250'));
assert.ok(result.textContent.includes('Fees outside the two advisory payments: $750.'));
assert.ok(result.textContent.includes('Preliminary budget: $8,550.'));

elements.newScheduleE.value = '3';
events.input();
submit();
assert.match(result.textContent, /Count each new rental/);
assert.doesNotMatch(result.textContent, /\$/);
elements.scheduleE.value = '3';
submit();
assert.ok(result.textContent.includes('Preliminary budget: $9,300.'));

elements.advisory.value = '0';
events.advisory();
submit();
assert.ok(result.textContent.includes('Preliminary budget: $1,500.'));
assert.doesNotMatch(result.textContent, /payments/);
fields.forEach(k => elements[k].value = '0');
submit();
assert.match(result.textContent, /Select at least one service/);
assert.doesNotMatch(result.textContent, /\$0/);
console.log('PASS: advisory installments, annual rental fees, new properties, correction and empty scope');
