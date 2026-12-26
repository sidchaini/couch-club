'use strict'
const $=id=>document.getElementById(id)
const app=$('app'), modal=$('modal')
const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const hash=new URLSearchParams(location.hash.slice(1))
const invite=hash.get('join'), watch=hash.get('watch'), hostKey=hash.get('host')
const isOnline=!hostKey && !(invite||watch||'').match(/^[\w-]{22}$/)
const hosting=!invite&&!watch
let phone=!!invite
const sessionName='cc:'+invite
let key=phone?(sessionStorage.getItem(sessionName)||invite):watch||hostKey||'TV'
let room,send,stamp='',until=0,busy=false,queued=null,toastTimer,refreshTimer,connected=false
const games={
  buzz:['Buzz In','Four-button quiz','Pick one of four answers. Each hit earns 500 points plus up to 500 for speed.'],
  bluff:['Peer Review','Write a bluff','Invent a convincing answer to a real research question. Find the truth for 1,000 points. Each vote for your bluff earns 500.'],
  scale:['Ballpark','Guess the number','Estimate a number. Exact guesses earn 1,000. Points fall with the ratio between your guess and the answer, down to zero at 10× off.'],
  clue:['Hot Mic','Team clues','Describe the secret word without saying any part of it. Teammates guess aloud. Score one per hit in 45 seconds. Play together with 2–3 or in two teams with 4+.'],
  friend:['Mind Meld','Know your friends','One friend is picked at random for the whole game. They choose their favourite. Everyone else earns 1,000 points per match.'],
}
const color=g=>palette[Object.keys(games).indexOf(g)]||gold
const person=id=>room.players.find(p=>p.id===id)
const nameOf=id=>esc(person(id)?.name)
const control=()=>hosting||phone&&room.me===room.captain
const button=(act,label,cl='',val='',disabled=false)=>`<button class="${cl}" data-act="${act}" data-value="${esc(val)}" ${disabled?'disabled':''}>${label}</button>`
const tools=(act,label,symbol)=>`<button data-act="${act}" class="tool" aria-label="${label}" title="${label}">${icon(symbol)}</button>`
const title=(t)=>`<h1>${t}</h1>`
const label=t=>`<div class="label">${t}</div>`
const brand=`<div class="brand">${logo}Couch Club</div>`
function notice(t){
  $('notice').textContent=t
  clearTimeout(toastTimer)
  toastTimer=setTimeout(()=>$('notice').textContent='',3800)
}
function popup(body){
  modal.innerHTML=tools('close','Close','close')+body
  modal.showModal()
}
function help(){
  popup(`<h2>Game night</h2>
  <p>Pick <b>Host &amp; Play</b> to run the game and answer on one phone. For a separate shared screen, choose <b>TV mode</b> and join from your phone.</p>
  <p>Friends can scan the QR code, open the player link or enter the room code. The crown marks who has the remote.</p>
  <p>${isOnline?'Keep the host tab open and on screen. Reloading it ends the room. Use the spectator link for a TV so private answers stay hidden.':'Connect everyone to the same Wi-Fi and keep the Python server running.'} For Hot Mic, everyone needs to hear each other.</p>
  ${room?.game?'<h3>'+games[room.game][0]+'</h3><p>'+games[room.game][2]+'</p>':''}`)
}
function bar(){
  const choosing=room&&['lobby','setup'].includes(room.stage)
  $('bar').innerHTML=brand+'<nav>'+
    (phone&&room?`<span class="who">${room.me===room.captain?icon('crown'):''}<span>${nameOf(room.me)}</span></span>`:'')+
    (room&&control()&&!['lobby','setup','final'].includes(room.stage)?button('quit','End game','subtle'):'')+
    (hosting&&!phone&&choosing?button('playHere','Host &amp; Play','subtle'):'')+
    (hosting&&room&&(!phone||!choosing)?(phone?tools('share','Invite','share'):button('share',icon('share')+' Invite','subtle')):'')+
    tools('help','How to play','help')+
    (!phone&&document.fullscreenEnabled?tools('full','Full screen','full'):'')+'</nav>'
}
function qr(url){
  const qrCode=qrcode(0,'M')
  qrCode.addData(encodeURI(url))
  qrCode.make()
  return qrCode.createSvgTag({scalable:true,cellSize:4,margin:16})
}
const link=role=>Object.values(room.links)[0]+'#'+role+'='+(role==='join'?room.invite:room.watch)
function share(){
  popup(`<h2>Invite friends</h2><div class="bigqr">${qr(link('join'))}</div>
  ${label(isOnline?'Room '+room.invite:'Same Wi-Fi')}
  ${['join','watch'].map((k,i)=>`<div class="shareline"><b>${i?'Spectator':'Player'}</b>${button('copy','Copy','subtle',k)}<input readonly aria-label="${k} link" id="${k}" value="${esc(link(k))}"></div>`).join('')}
  ${navigator.share?button('nativeShare',icon('share')+' Share player link','primary'):''}
  <p>Use the spectator link on a TV. It keeps each player’s screen private.</p>`)
}
function joinStrip(){
  if(!hosting||phone)return ''
  const url=link('join')
  return `<div class="invite">
    <button class="qr" aria-label="Enlarge QR code" data-act="share">${qr(url)}</button>
    <div>${label('Scan to join')}
      <a href="${esc(url)}" target="_blank" rel="noopener" title="Open a controller in another tab">${isOnline?esc(room.invite):'Open controller'} ${icon('arrow')}</a>
      <small>${isOnline?'Room code':'Same Wi-Fi'}</small>
    </div>
  </div>`
}
function roster(){
  return `<footer>${joinStrip()}<div class="roster">${label('Players · '+room.players.length)}
  <div class="people">${room.players.map(p=>`<button class="person ${p.active?'':'away'}" style="--pc:${palette[(p.id-1)%5]}" data-act="manage" data-value="${p.id}" ${hosting?'':'disabled'}>
    ${p.id===room.captain?icon('crown'):'<i></i>'}${esc(p.name)}${p.active?'':' · away'}</button>`).join('')||'<span>Waiting for the first player…</span>'}</div>
  </div></footer>`
}
function roomStrip(){
  if(!hosting||!phone)return ''
  return `<button class="roomstrip" data-act="share"><span>${label(isOnline?'Room code':'Wi-Fi')}<b>${isOnline?esc(room.invite):'Scan to join'}</b></span><span>${icon('share')} Invite</span></button>`
}
function exitButton(){
  if(!phone)return ''
  if(!hosting)return button('leave','Leave room','subtle')
  return isOnline?button('closeRoom','End room','subtle'):''
}
function lobby(){
  return `<div class="home">${roomStrip()}${title('Pick a game'+svg(spark(18,25,1,gold)+spark(38,10,.52,milk),'0 0 48 48'))}
  <div class="covers">${Object.entries(games).map(([k,[name,desc]],i)=>
    `<button style="--box:${palette[i]}" class="cover" data-act="select" data-value="${k}" ${control()?'':'disabled'}>
    <div class="pic">${pictures[k]}</div><div class="boxcopy"><h2>${name}</h2><span>${desc}</span></div>${icon('arrow')}</button>`).join('')}</div>
  ${phone&&hosting&&isOnline?'<small>Keep this tab open and on screen to host.</small>':''}
  ${phone&&!hosting&&control()?'<p>You have the remote. Pick a game to start.</p>':''}
  ${phone&&!control()?'<p>'+nameOf(room.captain)+' has the remote.</p>':''}
  ${roster()}${exitButton()}</div>`
}
function setup(){
  const g=room.game, [heading,,desc]=games[g], [,min,counts]=room.games[g]
  function picks(title,act,choices,selected){
    return `<div class="setting">${label(title)}<div class="pills">${choices.map(v=>button(act,esc(v),selected===v?'chosen':'',v,!control())).join('')}</div></div>`
  }
  return `<div class="home">${roomStrip()}<section class="setup"><div class="poster">${pictures[g]}</div><div>
    ${control()?button('lobby',icon('back')+' Games','subtle'):''}
    ${title(heading)}<p>${desc}</p>
    ${g==='buzz'?picks('Deck','pack',room.packs,room.pack):''}
    ${picks(g==='clue'?'Turns':'Rounds','rounds',counts,room.rounds)}
    ${control()?button('start',room.players.length<min?'Need '+min+'+ players':'Start game '+icon('arrow'),'primary','',room.players.length<min):'<p>Waiting for the host…</p>'}
    </div></section>${roster()}${exitButton()}</div>`
}
function timer(){
  return room.duration?'<div class="time"><div class="rail"><i id="progress"></i></div><strong id="clock"></strong></div>':''
}
function tick(){
  if(!$('clock'))return
  const n=Math.max(0,(until-performance.now())/1000)
  $('clock').textContent=Math.ceil(n)+'s'
  $('progress').style.transform='scaleX('+Math.min(n/room.duration,1)+')'
}
function roundHeader(){
  return `<div class="roundtop">${label(games[room.game][0]+' &nbsp; / &nbsp; '+room.round+' of '+room.rounds)}${timer()}</div>`
}
function locked(){
  const done=room.players.filter(p=>p.locked)
  return `<div class="lock" id="lock">${done.length} / ${room.players.length} locked in</div>`
}
function play(){
  const {game:g,star,stage,options,me,prompt,mine}=room
  let hint=({write:'Write a believable fake',vote:'Find the real study'})[stage]||
    (g==='friend'?(me===star?'Your pick':`What would ${nameOf(star)} choose?`):g==='scale'?'Enter your estimate':'Pick one answer')
  let input=''
  if(options.length){
    input=`<div class="opts ${g}">${options.map((o,i)=>{
      const blocked=room.blocked.includes(i)
      return `<button data-act="answer" data-value="${i}" class="opt ${i===mine?'marked':''}" style="--fill:${[coral,'#60bafe',gold,mint][i%4]}" ${!phone||mine!=null||blocked?'disabled':''}>
        <b>${phone&&g==='friend'?(i?'→':'←'):String.fromCharCode(65+i%26)}</b><span>${esc(o)}${blocked?' (yours)':''}</span>${i===mine?icon('check'):''}</button>`
    }).join('')}</div>`
  }else if(phone){
    input=mine!=null?'<h2>'+esc(mine)+'</h2>':
      `<form id="answer"><input aria-label="Your answer" maxlength="54" required autocomplete="off" ${g==='scale'?'inputmode="decimal" placeholder="Your number"':'placeholder="Your bluff"'}><button class="primary">Lock in ${icon('check')}</button></form>`
  }
  return `<section class="stage">${roundHeader()}${label(hint)}${title(esc(prompt))}${input}
    ${phone&&g==='friend'&&mine==null?'<small>Swipe left or right, or tap a choice</small>':''}
    ${phone&&mine!=null?'<p class="accepted">Locked in '+icon('check')+'</p>':''}
    ${locked()}${hosting&&(!phone||mine!=null)?button('end','Close answers','subtle'):''}</section>`
}
function teamRows(){
  return Object.entries(room.teams).map(([k,ids])=>`<div class="row"><div><b>${k}</b><small>${ids.map(nameOf).filter(Boolean).join(', ')}</small></div><strong>${room.points[k]}</strong></div>`).join('')
}
function clue(){
  const ready=room.stage==='ready', giving=room.speaker===room.me
  const who=room.teams[room.team].includes(room.me)?'Guess out loud!':'Listen for slips.'
  return `<section class="stage">${roundHeader()}${label(room.team+' · '+(ready?'45 seconds':room.count+' correct'))}
  ${title(giving?(ready?'You give the clues':esc(room.word)):esc(room.prompt))}
  ${ready?`<div class="rows">${teamRows()}</div><p>Describe the word without saying any part of it.</p>
    ${giving||control()?button('go','Start clock','primary'):'<p>Waiting for '+nameOf(room.speaker)+'…</p>'}`:
    giving?button('got','Got it +1','primary')+button('pass','Pass','outline'):'<p>'+(phone?who:'Guess out loud. Only the speaker sees the word.')+'</p>'}
  ${!ready&&hosting?button('end','End turn','subtle'):''}</section>`
}
function reveal(){
  const g=room.game
  return `<section class="stage reveal">${roundHeader()}
    ${label(g==='friend'?nameOf(room.star)+' picked':g==='clue'?'Time’s up':g==='bluff'?'Published answer · Ig Nobel '+room.year:'The answer')}
    ${title(esc(room.feedback))}
    ${room.note?'<p>'+esc(room.note)+'</p>':''}
    ${g!=='clue'?'<p class="recap">'+esc(room.prompt)+'</p>':''}
    ${phone&&g!=='clue'&&room.me!==room.star?'<h3>+'+person(room.me).gain+' points</h3>':''}
    <div class="rows">${room.summary.map(r=>`<div class="row ${r.correct?'correct':''}"><div><b>${esc(r.label)}</b>${r.authors?'<small>Bluff by '+esc(r.authors)+'</small>':''}</div><span>${esc(r.detail)}</span></div>`).join('')}</div>
    ${control()?button('next',(room.round===room.rounds?'Final scores':'Next round')+' '+icon('arrow'),'primary'):'<p>Waiting for the host…</p>'}
    ${g!=='clue'?'<div class="scores">'+ranking().map(p=>`<span>${esc(p.name)} <b>${p.score}</b>${p.gain?' +'+p.gain:''}</span>`).join('')+'</div>':''}</section>`
}
function ranking(){return room.players.filter(p=>p.id!==room.star).sort((a,b)=>b.score-a.score)}
function final(){
  const clue=room.game==='clue'
  const list=clue?Object.entries(room.points).map(([name,score])=>({name,score})).sort((a,b)=>b.score-a.score):ranking()
  const top=list[0],tie=top&&list[1]?.score===top.score
  const friend=room.game==='friend'
  const heading=friend&&list.length===1?top.score/1000+' of '+room.scored+' matched':!top?'Game over':list.length===1?(clue?top.score+' correct':top.score+' points'):tie?'It’s a tie!':esc(top.name)+' wins!'
  return `<section class="stage">${label(games[room.game][0]+' · Final scores')}${title(heading)}
    ${friend?'<p>How well do you know '+nameOf(room.star)+'?</p>':''}
    <div class="rows">${clue?teamRows():list.map(p=>`<div class="row"><b>${esc(p.name)}</b><strong>${friend?p.score/1000+' / '+room.scored:p.score}</strong></div>`).join('')}</div>
    ${control()?button('select','Play again','primary',room.game)+button('lobby','Pick another game','outline'):'<p>Waiting for the host…</p>'}</section>`
}
function render(){
  const {left,players,...steady}=room
  until=performance.now()+1000*left
  const state=JSON.stringify([steady,players.map(({locked,...p})=>p)])
  if(stamp===state){
    if($('lock')&&$('lock').outerHTML!==locked())$('lock').outerHTML=locked()
    return
  }
  stamp=state
  const input=$('answer')?.querySelector('input')
  const draft=input?.value,wasFocused=input===document.activeElement
  document.body.style.setProperty('--accent',color(room.game))
  bar()
  const pages={lobby,setup,ready:clue,describe:clue,final,reveal}
  app.innerHTML=(pages[room.stage]||play)()
  if(phone&&room.stage==='play'&&room.game==='friend'&&room.mine==null)swipe()
  if(draft&&$('answer')){
    const el=$('answer').querySelector('input')
    el.value=draft
    if(wasFocused)el.focus()
  }
  tick()
}
function swipe(){
  const zone=app.querySelector('.friend')
  let start
  zone.onpointerdown=e=>{
    if(!e.isPrimary)return
    start=e.clientX
    e.target.setPointerCapture(e.pointerId)
  }
  zone.onpointercancel=()=>{
    start=null
    zone.style.transform=''
  }
  zone.onpointermove=e=>{
    if(start==null||!e.isPrimary)return
    const dx=e.clientX-start
    zone.style.transform='translateX('+Math.max(-16,Math.min(16,dx/4))+'px)'
  }
  zone.onpointerup=e=>{
    if(start==null||!e.isPrimary)return
    const dx=e.clientX-start
    zone.onpointercancel()
    if(Math.abs(dx)<12)return
    const suppress=event=>event.stopPropagation()
    zone.addEventListener('click',suppress,{capture:true,once:true})
    setTimeout(()=>zone.removeEventListener('click',suppress,true),350)
    if(Math.abs(dx)>=48)request('answer',Number(dx>0))
  }
}
function hostName(){
  popup(`<h2>Host &amp; Play</h2><p>Keep this tab open and on screen. You’ll play here and run the room.</p>
    <form id="hostForm"><input required maxlength="18" aria-label="Nickname" placeholder="Your nickname" autocomplete="off">
    <button class="primary">${room?'Join as host':'Create room'} ${icon('arrow')}</button></form>`)
  modal.querySelector('input').focus()
}
function registration(){
  app.innerHTML=`<section class="signin">${logo}${title('Who’s playing?')}
    <form id="joinForm"><input required maxlength="18" aria-label="Nickname" placeholder="Nickname" autocomplete="off"><button class="primary">Join room ${icon('arrow')}</button></form>
    ${isOnline?button('code','Change room','subtle'):''}</section>`
}
function enterCode(){
  popup(`<h2>Join a room</h2><form id="codeForm"><input placeholder="Room code" aria-label="Room code" required pattern="[a-zA-Z0-9]{6}" maxlength="6" autocomplete="off"><button class="primary">Join</button></form>`)
}
document.addEventListener('submit',e=>{
  e.preventDefault()
  const form=e.target, value=form.querySelector('input').value.trim()
  if(form.id==='codeForm'){
    location.hash='join='+value.toUpperCase()
    location.reload()
    return
  }
  if(!value){
    const field=form.querySelector('input')
    field.value=''
    return field.reportValidity()
  }
  if(form.id==='hostForm'){
    modal.close()
    if(send)return request('host_play',value)
    return boot(value)
  }
  request(form.id==='joinForm'?'join':'answer',room?.game==='scale'?value.replaceAll(',',''):value)
})
document.addEventListener('click',async e=>{
  const b=e.target.closest('button[data-act]')
  if(!b||b.disabled)return
  const a=b.dataset.act,v=b.dataset.value
  if(a==='help')return help()
  if(a==='playHere')return hostName()
  if(a==='closeRoom')return popup('<h2>End the room?</h2><p>Everyone will disconnect. You’ll need a new room code to play again.</p>'+button('shutdown','End for everyone','primary'))
  if(a==='shutdown'){
    window.removeEventListener('beforeunload',warnOnExit)
    return location.reload()
  }
  if(a==='nativeShare'){
    try{await navigator.share({title:'Couch Club',url:link('join')})}
    catch(err){if(err.name!=='AbortError')b.textContent='Use Copy above'}
    return
  }
  if(a==='close')return modal.close()
  if(a==='code')return enterCode()
  if(a==='full')return document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
  if(a==='share')return share()
  if(a==='retry')return location.reload()
  if(a==='copy'){
    const el=$(v)
    el.select()
    try{await navigator.clipboard.writeText(el.value);b.textContent='Copied'}
    catch{b.textContent='Selected'}
    return
  }
  if(a==='manage'){
    const self=v===room.me
    popup(`<h2>${nameOf(v)}</h2>${button('captain',self?'Take remote':'Give remote','primary',v,v===room.captain)}${self?'':button('remove','Remove player','outline',v)}`)
    return
  }
  if(a==='quit')return popup('<h2>End this game?</h2><p>Scores will reset. Everyone stays in the room.</p>'+button('lobby','End game','primary'))
  if(a==='new')return boot()
  if(modal.open)modal.close()
  request(a,['answer','rounds'].includes(a)?Number(v):v)
})
async function local(data){
  const r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),signal:AbortSignal.timeout(6000)})
  return r.json()
}
async function request(action='poll',value,turn=room?.turn){
  if(busy){
    if(action!=='poll'&&!queued)queued=[action,value,turn]
    return
  }
  clearTimeout(refreshTimer)
  busy=true
  try{
    const result=await send({key,action,value,turn})
    if((action==='leave'&&!result.error)||(result.error?.includes('expired')&&phone)){
      sessionStorage.removeItem(sessionName)
      key=invite;room=null;stamp='';bar();registration()
      if(result.error)notice(result.error)
      return
    }
    if(result.error){
      notice(result.error)
      if(!room&&!phone)app.innerHTML='<section class="signin"><h2>'+esc(result.error)+'</h2></section>'
      return
    }
    if(result.session){
      key=result.session
      sessionStorage.setItem(sessionName,key)
      delete result.session
    }
    if(hosting&&result.me!=='host'&&!phone){
      phone=true
      document.body.className='phone'
      modal.close()
      window.scrollTo(0,0)
    }
    if(room?.turn!==result.turn){modal.close();window.scrollTo(0,0)}
    if(!room&&hosting&&isOnline){
      keepAwake()
      window.addEventListener('beforeunload',warnOnExit)
    }
    room=result
    connected=true
    render()
  }catch(err){
    console.error(err)
    connected=false
    notice('Can’t reach the host. Check the room and connection.')
  }finally{
    busy=false
    if(queued){
      const args=queued
      queued=null
      if(args[2]===room?.turn)request(...args)
      else request()
    }else if(!phone||key!==invite){
      refreshTimer=setTimeout(request,connected?(room?.duration?320:700):2000)
    }
  }
}
function warnOnExit(event){
  if(!room?.players.length)return
  event.preventDefault()
  event.returnValue=true
}
let wakeLock
async function keepAwake(){
  if(!navigator.wakeLock||document.hidden||wakeLock&&!wakeLock.released)return
  try{wakeLock=await navigator.wakeLock.request('screen')}catch{/* Optional on mobile. */}
}
async function boot(nickname){
  document.body.className=phone||nickname?'phone':'tv'
  bar()
  if(location.protocol==='file:'){
    app.innerHTML='<section class="signin"><h2>Open on GitHub Pages</h2><p>Or run <code>python3 server.py</code> in this folder to play over Wi-Fi.</p></section>'
    return
  }
  app.innerHTML=`<section class="signin">${logo}${title(hosting?'Opening a room…':'Connecting…')}<p>${isOnline&&hosting?'Loading the game engine. The first visit can take a moment.':''}</p></section>`
  try{
    send=isOnline?await (hosting?online.host():online.guest((invite||watch).split('.')[0])):local
    if(nickname)request('host_play',nickname)
    else if(phone&&key===invite)registration()
    else request()
  }catch(err){
    console.error(err)
    app.innerHTML=`<section class="signin"><h2>Couldn’t open the room</h2><p>Check your connection and reload, or use the Wi-Fi server.</p>${button('retry','Try again','primary')}</section>`
  }
}
setInterval(tick,100)
document.addEventListener('visibilitychange',()=>{
  if(!document.hidden&&room){
    if(hosting&&isOnline)keepAwake()
    request()
  }
})
if(hosting&&isOnline&&matchMedia('(max-width:720px), (pointer:coarse) and (max-width:1024px)').matches){
  document.body.className='phone landing'
  bar()
  app.innerHTML=`<section class="signin">
    <div class="lineup">${pictures.bluff}${pictures.buzz}${pictures.friend}</div>
    ${title('Couch Club')}
    ${button('playHere','Host &amp; Play '+icon('arrow'),'primary')}
    ${button('code','Join a room','outline')}
    ${button('new',logo+' TV mode','tvlink')}
    </section>`
}else boot()
