(async()=>{
 const checks=[],report={checks,width:innerWidth,ua:navigator.userAgent}
 function ok(x,k){if(!x)throw Error(k);checks.push(k)}
 const wait=ms=>new Promise(r=>setTimeout(r,ms))
 const shot=async k=>{await wait(200);document.title='shot-'+k;await wait(600)}
 const hit=k=>$(k).click(),fits=()=>document.documentElement.scrollWidth<=innerWidth
 try{
  ok(fits()&&document.documentElement.lang==='en'&&$('headline').textContent.includes('freeze'),'English fits')
  ok($('clock').textContent.includes('11')&&$('edge').textContent==='Display → Lock → Logger'&&$('glyph').textContent==='.|..','stall')
  ok($('pc').textContent.includes('compute.S')&&$('pc').textContent.includes('bnez'),'source from PC')
  await shot('stall')
  hit('pi');ok(t===11&&$('glyph').textContent==='..|.'&&$('outcome').textContent==='On time','paired policy')
  hit('prev');hit('prev');ok($('running').textContent.includes('1 / 3'),'donation')
  hit('next');ok($('running').textContent.includes('Compute'),'resumed')
  hit('jump');await shot('inherit')
  hit('fixed');$('frames').children[3].click()
  ok(t===15&&$('outcome').textContent==='Late by 4','second missed frame')
  document.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowLeft'}));ok(t===14,'keyboard')
  hit('play');await wait(590);hit('play');ok(t>14&&!timer,'clock play pause')
  $('trace').value=0;$('trace').dispatchEvent(new Event('change'))
  ok($('inspect').textContent.includes('intruder.S'),'fault source')
  for(const k of [1,30,31]){
   $('work').value=k;$('work').dispatchEvent(new Event('change'))
   let a=run().rows;hit('pi')
   if(k===31)ok(JSON.stringify(a)===JSON.stringify(run().rows),'control')
   hit('fixed')
  }
  const out=await (await fetch($('save').href)).json()
  ok(out.id===31&&out.pair[0].traps.length===out.pair[0].rows.length&&$('save').download==='aurora-31.json','pair download')
  hit('reset');hit('lang')
  ok(t===11&&policy===0&&id===0&&$('edge').textContent.includes('互斥锁')&&fits(),'reset and Chinese fits')
  await shot('zh')
  ok([...document.querySelectorAll('button,input,a,select')].every(e=>e.textContent.trim()||e.getAttribute('aria-label')),'accessible names')
 }catch(e){report.error=e.message+' '+e.stack}
 await fetch('./result',{method:'POST',body:JSON.stringify(report)})
})()
