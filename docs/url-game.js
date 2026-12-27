/* URL loading for a static, embeddable player. No execution here. */
(function(root){
 'use strict';
 const MAX=32*1024*1024, BIG_MAX=64*1024*1024; // BIG_MAX: PDF and ZIP
 function parseGame(value,base){
  if(!value)throw new Error('Missing game URL.');
  const page=new URL(base), url=new URL(value,page);
  if(url.username||url.password||!(url.protocol==='https:'||(url.protocol==='http:'&&url.origin===page.origin)))throw new Error('Use an HTTPS game URL, or a relative URL on this server.');
  let name;try{name=decodeURIComponent(url.pathname.split('/').pop());}catch(e){throw new Error('Invalid game filename.');}
  if(!/\.(py|pdf|p16|zip)$/i.test(name)||/[\\/\x00-\x1f\x7f]/.test(name)||name.length>156)throw new Error('Game URL must end in a valid .py, .pdf, .p16 or .zip filename.');
  url.hash='';return {url,name,limit:/\.(pdf|zip)$/i.test(name)?BIG_MAX:MAX};
 }
 async function fetchGame(game,fetcher=root.fetch.bind(root)){
  const controller=new AbortController(), timer=setTimeout(()=>controller.abort(),45000);
  try{
   const response=await fetcher(game.url.href,{mode:'cors',credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',signal:controller.signal});
   if(!response.ok)throw new Error('HTTP '+response.status);
   if(Number(response.headers.get('content-length'))>game.limit)throw new Error('Game file exceeds the size limit.');
   if(!response.body)throw new Error('Streaming downloads are unavailable in this browser.');
   const reader=response.body.getReader(), chunks=[];let total=0;
   try{while(true){const {done,value}=await reader.read();if(done)break;total+=value.byteLength;if(total>game.limit)throw new Error('Game file exceeds the size limit.');chunks.push(value);}}
   catch(e){await reader.cancel().catch(()=>{});throw e;}finally{reader.releaseLock();}
   if(!total)throw new Error('The game file is empty.');
   const bytes=new Uint8Array(total);let offset=0;for(const chunk of chunks){bytes.set(chunk,offset);offset+=chunk.length;}return bytes;
  }finally{clearTimeout(timer);}
 }
 root.py16URLGame={parseGame,fetchGame};
})(globalThis);
