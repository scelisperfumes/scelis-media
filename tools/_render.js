const {chromium}=require('playwright');const [d,...ns]=process.argv.slice(2);
(async()=>{const b=await chromium.launch();const p=await b.newPage();
for(const n of ns){const h=n==='story'?1920:1440;await p.setViewportSize({width:1080,height:h});await p.goto('file://'+d+'/'+n+'.html');await p.waitForTimeout(250);await p.screenshot({path:d+'/'+n+'.jpg',type:'jpeg',quality:92});}
await b.close();})();