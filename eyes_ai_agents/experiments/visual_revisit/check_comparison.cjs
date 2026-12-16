const {chromium}=require('C:/Users/Seppe/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('fs');
const path=require('path');
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:'C:/Users/Seppe/AppData/Local/ms-playwright/chromium_headless_shell-1200/chrome-headless-shell-win64/chrome-headless-shell.exe'});
  const page=await browser.newPage({viewport:{width:780,height:800}});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/visual_revisit/comparison-preview.html');
  const frame=page.frameLocator('iframe');
  const root=frame.locator('#eyes-compare-live');
  await root.waitFor();
  const corpus=JSON.parse(fs.readFileSync(path.join(__dirname,'../../data/corpus.json'),'utf8'));
  const expect=(condition,msg)=>{if(!condition)throw new Error(msg);};
  const checks=[];
  async function inspect(){
    const state=await root.evaluate(el=>({
      a:el.querySelector('[data-field="panelA"]').value,
      b:el.querySelector('[data-field="panelB"]').value,
      startA:+el.querySelector('[data-field="startA"]').value,
      startB:+el.querySelector('[data-field="startB"]').value,
      length:+el.querySelector('[data-field="length"]').value,
      conflict:+el.dataset.conflict,
      buttons:el.querySelectorAll('[data-role="comparison"] button').length,
      overflow:el.scrollWidth>el.clientWidth+1,
      selection:el.querySelector('[data-role="detail"]').textContent
    }));
    const a=corpus.full[state.a].slice(state.startA,state.startA+state.length);
    const b=corpus.full[state.b].slice(state.startB,state.startB+state.length);
    let earliest=-1;
    for(let j=0;j<a.length;j++){
      for(let i=0;i<j;i++)if((a[i]===a[j])!==(b[i]===b[j])){earliest=j;break;}
      if(earliest>=0)break;
    }
    expect(state.conflict===earliest,'pairwise relation audit disagrees');
    expect(a.length===state.length&&b.length===state.length,'window truncated');
    expect(state.buttons===2*state.length,'missing cells');
    expect(!state.overflow,'horizontal overflow');
    checks.push(state);return state;
  }
  let s=await inspect();expect(s.length===32&&s.conflict===-1,'bad default');
  await frame.locator('[data-field="length"]').fill('44');
  await frame.locator('[data-field="length"]').dispatchEvent('input');
  s=await inspect();expect(s.length===44,'length interaction failed');
  await frame.locator('[data-field="display"]').selectOption('values');
  const value=await frame.locator('[data-side="A"][data-index="5"]').textContent();
  expect(+value===corpus.full.E2[44],'values display failed');
  await frame.locator('[data-field="display"]').selectOption('digits');
  expect(await frame.locator('[data-side="A"][data-index="0"]').textContent()==='031','quinary display failed');
  await frame.locator('[data-side="A"][data-index="5"]').click();
  s=await inspect();expect(s.selection.includes('Selected +5:'),'selection failed');
  await frame.locator('[data-side="A"][data-index="32"]').click();
  s=await inspect();expect(s.selection.includes('B value 54 pairs with A values 60 and 4'),'conflict witness failed');
  for(const preset of ['east','west','opening']){
    await frame.locator('[data-field="preset"]').selectOption(preset);await inspect();
  }
  await frame.locator('summary').click();
  for(const name of corpus.names){
    await frame.locator('[data-field="panelA"]').selectOption(name);
    await frame.locator('[data-field="panelB"]').selectOption(name);
    for(const key of ['startA','startB']){
      await frame.locator(`[data-field="${key}"]`).fill('0');
      await frame.locator(`[data-field="${key}"]`).dispatchEvent('change');
    }
    await frame.locator('[data-field="length"]').fill(String(corpus.full[name].length));
    await frame.locator('[data-field="length"]').dispatchEvent('input');
    s=await inspect();expect(s.length===corpus.full[name].length,'full panel inaccessible');
  }
  await frame.locator('summary').click();
  await frame.locator('[data-field="preset"]').selectOption('repeat');
  await frame.locator('[data-field="display"]').selectOption('pattern');
  await page.screenshot({path:path.join(__dirname,'comparison-desktop.png'),fullPage:true});
  await page.setViewportSize({width:360,height:900});
  await page.waitForTimeout(200);await inspect();
  await page.screenshot({path:path.join(__dirname,'comparison-mobile.png'),fullPage:true});
  expect(errors.length===0,'browser runtime errors: '+errors.join(';'));
  fs.writeFileSync(path.join(__dirname,'comparison-qa.json'),JSON.stringify({errors,checks},null,2));
  console.log('PASS: default/presets/extension/selection/display, all 1036 panel cells accessible, pairwise pattern audit and mobile width.');
  await browser.close();
})().catch(e=>{console.error(e);process.exit(1);});
