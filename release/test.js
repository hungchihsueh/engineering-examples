import test from 'node:test'
import assert from 'node:assert/strict'
import {verify,digest} from './verify.js'

const html = path => '<h1>'+path+'</h1>'
const row = path => ({path,expected:digest(html(path))})
const reset = () => Object.assign(new Error('interrupted'),{code:'ECONNRESET'})

test('20,554 synthetic pages, 8 interruptions, stable manifest order',async()=>{
  const manifest=Array.from({length:20554},(_,i)=>row('/item/'+i))
  const interrupted=new Set(manifest.slice(0,8).map(x=>x.path))
  let inFlight=0,peak=0
  const result=await verify(manifest,async path=>{
    if (interrupted.delete(path)) throw reset()
    peak=Math.max(peak,++inFlight)
    await Promise.resolve()
    inFlight--
    return html(path)
  })
  assert.equal(peak,4)
  assert.equal(result.filter(x=>x.attempt===2).length,8)
  assert.deepEqual(result.map(x=>x.path),manifest.map(x=>x.path))
  assert.ok(result.every(x=>x.status==='match'))
})
test('changed bytes and persistent failures stay visible', async()=>{
  const rows=await verify(['changed','reset','missing'].map(row),async p=>{
    if(p==='reset') throw reset()
    if(p==='missing') throw Error('missing')
    return 'different'
  })
  assert.deepEqual(rows.map(x=>[x.status,x.attempt]),[['mismatch',1],['unavailable',2],['unavailable',1]])
  await assert.rejects(verify([],()=>'',0),RangeError)
})

test('a reset followed by a content mismatch must still fail verification', async()=>{
  const attempts=[]
  const rows=await verify([row('stale')],async path=>{
    attempts.push(path)
    if(attempts.length===1) throw reset()
    return html('previous-build')
  })
  assert.deepEqual(attempts,['stale','stale'])
  assert.deepEqual(rows,[{path:'stale',attempt:2,status:'mismatch'}])
})

test('do not retry non-transient failures or drop the next page',async()=>{
  const calls=[]
  const rows=await verify(['denied','ok'].map(row),async path=>{
    calls.push(path)
    if(path==='denied') throw Object.assign(new Error('denied'),{code:'EACCES'})
    return html(path)
  },1)
  assert.deepEqual(calls,['denied','ok'])
  assert.deepEqual(rows.map(x=>x.status),['unavailable','match'])
  for(const value of [-1,1.5,NaN,Infinity]) {
    await assert.rejects(verify([],()=>'',value),RangeError)
  }
})
