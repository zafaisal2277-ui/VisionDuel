const API='https://zain3333-visionduel.static.hf.space';
const remote=document.createElement('iframe');
remote.hidden=true;remote.title='VisionDuel inference';
const readySpace=new Promise(resolve=>remote.onload=resolve);
remote.src=API+'/';document.body.append(remote);
async function predictImage(image){
 const id=crypto.randomUUID();
 return new Promise((resolve,reject)=>{
  const clean=()=>{clearTimeout(timer);window.removeEventListener('message',receive)};
  const receive=e=>{
    if(e.origin!==API||e.source!==remote.contentWindow||e.data?.id!==id||e.data.type!=='visionduel.result')return;
    clean();e.data.output?resolve(e.data.output):reject(Error('Prediction failed'))
  };
  const timer=setTimeout(()=>{clean();reject(Error('Space timeout'))},120000);
  window.addEventListener('message',receive);
  readySpace.then(()=>remote.contentWindow.postMessage({type:'visionduel.predict',id,image},API));
 });
}
