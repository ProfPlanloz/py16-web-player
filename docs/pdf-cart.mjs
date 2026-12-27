// Read the named file attachment, not the visible PDF pages.
// Local PDF.js is preferred; direct version-pinned CDN modules are a fallback.
const VERSION='4.10.38';
const CDN=`https://cdn.jsdelivr.net/npm/pdfjs-dist@${VERSION}/build/`;
const MAX=32*1024*1024;
let library;
async function loadLibrary(){
 if(!library){library=(async()=>{
  for(const base of [new URL('./vendor/',import.meta.url).href,CDN]){
   try{
    const lib=await import(base+'pdf.min.mjs');
    if(lib.version!==VERSION)throw new Error('PDF.js version mismatch.');
    lib.GlobalWorkerOptions.workerSrc=base+'pdf.worker.min.mjs';
    return lib;
   }catch(e){console.warn('PY-16 PDF.js:',e);}
  }
  throw new Error('PDF library could not load. Check internet access or install PDF.js locally.');
 })().catch(e=>{library=undefined;throw e;});}
 return library;
}
export function selectCart(attachments){
 const entries=attachments instanceof Map?[...attachments]:Object.entries(attachments||{});
 const candidates=entries.filter(([key,item])=>/\.p16$/i.test(key)||/\.p16$/i.test(item?.filename||''));
 const picked=candidates.find(([key,item])=>[key,item?.filename].some(v=>typeof v==='string'&&v.toLowerCase()==='cart.p16'))||candidates[0];
 if(!picked)throw new Error('No embedded .p16 cartridge found in the PDF.');
 const raw=picked[1]?.content;
 if(!(raw instanceof Uint8Array)||!raw.length)throw new Error('Cartridge attachment is empty or unreadable.');
 if(raw.length>MAX)throw new Error('Embedded cartridge exceeds 32 MiB.');
 // The complete schema and Python code are validated in the existing player.
 try{const parsed=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw));if(!parsed||typeof parsed.code!=='string'||typeof parsed.sheet!=='string')throw new Error('invalid');}
 catch(e){throw new Error('PDF attachment is not a valid PY-16 cartridge.');}
 return raw;
}
export async function extractCart(bytes,providedLibrary){
 const lib=providedLibrary||await loadLibrary();
 const task=lib.getDocument({data:bytes,isEvalSupported:false,enableXfa:false,stopAtErrors:true});
 try{const doc=await task.promise;return selectCart(await doc.getAttachments());}
 catch(e){if(e.name==='PasswordException')throw new Error('Password-protected PDFs are not supported.');throw e;}
 finally{await task.destroy().catch(()=>{});}
}
