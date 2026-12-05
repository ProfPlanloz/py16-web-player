(()=>{
 const report=(message)=>{try{window.parent.py16Bridge.report(message);}catch(e){}};
 window.addEventListener('error',e=>{const target=e.target;report(e.message||('Ressource konnte nicht geladen werden: '+(target?.src||target?.href||'unbekannt')));},true);
 window.addEventListener('unhandledrejection',e=>report('Promise-Fehler: '+String(e.reason?.stack||e.reason)));
 const original=console.error.bind(console);console.error=(...args)=>{report(args.map(String).join(' '));original(...args);};
 report('Browser-Loader initialisiert.');
})();
