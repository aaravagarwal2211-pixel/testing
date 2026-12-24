// node print_pdf.js : BUILD_GUIDE.html and foam_templates.html to PDF, wiring.svg to PNG (needs playwright)
const {chromium}=require('playwright');const d=__dirname;(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:990}});
for(const n of ['BUILD_GUIDE','foam_templates']){await p.goto('file://'+d+'/'+n+'.html');await p.pdf({path:d+'/'+n+'.pdf',preferCSSPageSize:true,printBackground:true})}
await p.goto('file://'+d+'/wiring.svg');await p.screenshot({path:d+'/wiring.png'});await b.close()})()
