// Downloadable working copy for this individually reviewed page only.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
module.exports=function(root){
const target=path.join(root,"compare/tax-advisor-training-networks-vs-client-services/index.html");let s=fs.readFileSync(target,'utf8');const link="<p class=\"working-copy-download\"><a href=\"/assets/advisor-engagement-comparison.csv\" download> Download the advisor engagement comparison worksheet (CSV)</a></p>";
if(!s.includes(link)){const pos=s.indexOf("Choose a proposal using deliverables</h2>");assert(pos>=0,'Missing reviewed heading');const end=s.indexOf('</section>',pos);assert(end>pos,'Missing reviewed section');s=s.slice(0,end)+link+s.slice(end);fs.writeFileSync(target,s);}
const csv="Decision task,Product or service,Contracting entity,Assigned professional,Included deliverable,Separate fee or exclusion,Evidence reference,Open question\r\nIdentify the product purchased,,,,,,,\r\nConfirm the contracting entity,,,,,,,\r\nAssign record review and implementation,,,,,,,\r\nConfirm filing and continuing support,,,,,,,\r\n";
fs.mkdirSync(path.join(root,'assets'),{recursive:true});fs.writeFileSync(path.join(root,'assets',"advisor-engagement-comparison.csv"),csv);
const rows=csv.trimEnd().split(/\r?\n/).map(r=>r.split(','));assert.equal(rows.length,5);for(const row of rows){assert.equal(row.length,8);for(const cell of row)assert(!/^[=+@-]/.test(cell),'Unsafe spreadsheet cell');}assert.equal(s.split(link).length-1,1,'Duplicate worksheet link');console.log('Verified working-copy download: '+"advisor-engagement-comparison.csv");
};
