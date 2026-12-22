const {chromium}=require('playwright');const [d,w,h,...ns]=process.argv.slice(2);
(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.setViewportSize({width:+w,height:+h});
for(const n of ns){await p.goto('file://'+d+'/'+n+'.html');await p.waitForTimeout(200);await p.screenshot({path:d+'/'+n+'.jpg',type:'jpeg',quality:92});}
await b.close();})();