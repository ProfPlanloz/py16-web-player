/* Convert a standalone PY-16 Python source into a blank in-memory cartridge.
 * No Python code is executed here; the existing player runs init/update/draw. */
(function(root){
 'use strict';
 const MAX=32*1024*1024;
 function wrapPython(bytes){
  if(!(bytes instanceof Uint8Array)||!bytes.length)throw new Error('The Python file is empty.');
  if(bytes.length>MAX)throw new Error('Python file exceeds 32 MiB.');
  let code;
  try{code=new TextDecoder('utf-8',{fatal:true}).decode(bytes);}catch(e){throw new Error('Save Python files as UTF-8.');}
  if(!code.trim())throw new Error('The Python file contains no code.');
  if(code.includes('\0'))throw new Error('Invalid null character in Python file.');
  const cart={version:3,engine:'py-16',width:256,height:256,
   sheet:'A'.repeat(87382)+'==',
   map:Array.from({length:128},()=>Array(128).fill(0)),
   map_layers:[null,null,null],flags:Array(1024).fill(0),code,meta:{}};
  const raw=new TextEncoder().encode(JSON.stringify(cart));
  if(raw.length>MAX)throw new Error('The generated cartridge exceeds 32 MiB.');
  return raw;
 }
 root.py16WrapPython=wrapPython;
})(globalThis);
