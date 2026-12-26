// Static hosting only. The host runs the same Python room as server.py in WebAssembly.
// Phones just send JSON to the host. Nothing is published to a shared database.
const online=(()=>{
  const peerUrl='https://cdn.jsdelivr.net/npm/peerjs@1.5.5/dist/peerjs.min.js'
  const runtime='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'
  const prefix='couchclub-v1-'
  function load(src){
    return new Promise((resolve,reject)=>{
      const tag=document.createElement('script')
      tag.src=src
      tag.onload=resolve
      tag.onerror=()=>reject(new Error('Could not download the online room tools. Check your connection.'))
      document.head.append(tag)
    })
  }
  function open(id){
    return new Promise((resolve,reject)=>{
      const p=id?new Peer(prefix+id):new Peer()
      const t=setTimeout(()=>{p.destroy();reject(new Error('Could not reach the room service.'))},18000)
      p.on('open',()=>{clearTimeout(t);resolve(p)})
      p.on('disconnected',()=>{if(!p.destroyed)setTimeout(()=>{if(p.disconnected&&!p.destroyed)p.reconnect()},1500)})
      p.on('error',e=>{clearTimeout(t);reject(e)})
    })
  }
  async function host(){
    const code=Array.from(crypto.getRandomValues(new Uint8Array(6)),v=>'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'[v%32]).join('')
    const [py]=await Promise.all([
      load(runtime+'pyodide.js').then(()=>loadPyodide({indexURL:runtime})),load(peerUrl)
    ])
    await Promise.all(['game.py','friends.txt','decks.py'].map(async name=>{
      const res=await fetch(name)
      if(!res.ok)throw Error('Missing '+name)
      py.FS.writeFile(name,await res.text())
    }))
    py.globals.set('room_code',code)
    py.globals.set('base_url',location.href.split('#')[0])
    const handle=py.runPython(`
import game, json
show = game.Room()
show.invite = room_code
show.watch = room_code + '.' + show.watch
def handle(raw, local):
    try:
        data = json.loads(raw)
        if local:
            data['key'] = show.host
        elif data.get('key') == show.host:
            raise game.Refused("Private host only.")
        return json.dumps(game.process(show, data, {'Internet': base_url}))
    except game.Refused as err:
        return json.dumps({'error': str(err)})
    except (TypeError, ValueError, AttributeError, RecursionError, OverflowError):
        return '{"error":"Invalid request."}'
handle`)
    const peer=await open(code)
    peer.on('connection',c=>{
      c.on('data',raw=>{
        if(typeof raw!=='string'||raw.length>4096)return
        if(c.open)c.send(handle(raw,false))
      })
    })
    return data=>JSON.parse(handle(JSON.stringify(data),true))
  }
  async function guest(code){
    await load(peerUrl)
    const peer=await open()
    let conn
    // Serialize requests so a poll can never consume the response to a button press.
    return data=>new Promise((resolve,reject)=>{
      if(!conn||(!conn.open&&!conn.connecting)){
        conn=peer.connect(prefix+code,{reliable:true})
        conn.connecting=true
      }
      const c=conn
      const fail=()=>{clean();conn=null;c.close();reject(Error('Connecting to the host…'))}
      const received=raw=>{clean();resolve(JSON.parse(raw))}
      const send=()=>{c.connecting=false;c.send(JSON.stringify(data))}
      const clean=()=>{
        clearTimeout(timer)
        c.off('open',send);c.off('data',received);c.off('close',fail);c.off('error',fail)
      }
      const timer=setTimeout(fail,7000)
      c.on('data',received);c.on('close',fail);c.on('error',fail)
      if(c.open)send()
      else c.on('open',send)
    })
  }
  return {host,guest}
})()
