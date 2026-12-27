const { chromium } = require('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/playwright');
const fs = require('node:fs');
const path = require('node:path');
(async () => {
  const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
  for (const [name, viewport] of [['desktop', {width:1440,height:900}], ['mobile', {width:390,height:844}]]) {
    const page = await browser.newPage({viewport});
    const rooms = [
      {id:1, number:'101', floor:1, capacity:3, occupants:[{id:1, name:'Asha Rao', bed:1},{id:2,name:'Meera Shah',bed:2}]},
      {id:2, number:'102', floor:1, capacity:2, occupants:[{id:3,name:'Riya Patil',bed:1}]},
      {id:3, number:'103', floor:1, capacity:2, occupants:[]},
      {id:4, number:'201', floor:2, capacity:3, occupants:[]}
    ];
    const fixtures = {
      'auth/me/': {user:{role:'owner',name:'Shivaraj Patil',first_name:'Shivaraj',last_name:'Patil',email:'owner@example.test'}, property:'Haven PG',timezone:'Asia/Kolkata'},
      'auth/csrf/': {}, 'rooms/': rooms, 'residents/': [{id:1},{id:2},{id:3}],
      'announcements/': [{id:1,title:'Water maintenance',message:'Water supply will be paused on Sunday from 10 AM to noon.'}],
      'complaints/': [], 'notifications/': [], 'cooks/': [], 'managers/': [], 'rent/': [], 'food-menu/': []
    };
    await page.route('**/*', route => {
      const pathname = new URL(route.request().url()).pathname;
      if (pathname.startsWith('/api/v1/')) return route.fulfill({json: fixtures[pathname.replace('/api/v1/','')] ?? []});
      const file = path.resolve('frontend/dist', '.' + (pathname === '/' ? '/index.html' : pathname));
      const types = {'.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.svg':'image/svg+xml'};
      if (!fs.existsSync(file)) return route.fulfill({status:404,body:''});
      return route.fulfill({path:file, contentType:types[path.extname(file)] || 'application/octet-stream'});
    });
    await page.goto('http://haven-preview.test/');
    await page.getByText('Property overview').waitFor();
    await page.waitForTimeout(400);
    await page.screenshot({path:'tmp/soft-' + name + '.png'});
    await page.close();
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
