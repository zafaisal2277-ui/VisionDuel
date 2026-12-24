const $=s=>document.querySelector(s),box=$('#scene'),msg=$('#status'),menu=$('#examples'),names=['RepViT','SHViT'];
let update=()=>{},file,version=0,preview,samples=[];
const pct=n=>(100*n).toFixed(2)+'%';
function graph(){
 const T=THREE, scene=new T.Scene(), camera=new T.PerspectiveCamera(33,1,.1,100);
 const renderer=new T.WebGLRenderer({alpha:true,antialias:true});
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));box.append(renderer.domElement);
 scene.add(new T.HemisphereLight(0xffffff,0x8899aa,2));
 const light=new T.DirectionalLight(0xffffff,2);light.position.set(4,8,5);scene.add(light);
 const grid=new T.GridHelper(12,12,0x536681,0x384b65);grid.scale.z=.35;scene.add(grid);
 const bars=[];
 for(let i=0;i<5;i++){
  const c=document.createElement('canvas');c.width=c.height=96;
  const g=c.getContext('2d');g.fillStyle='#eef5ff';g.font='bold 70px Arial';g.textAlign='center';g.fillText(i+1,48,74);
  const label=new T.Sprite(new T.SpriteMaterial({map:new T.CanvasTexture(c)}));
  label.scale.set(.62,.62,1);label.position.set((i-2)*2,0,1.2);scene.add(label);
  [0x59ead4,0xffaf70].forEach((color,j)=>{
   const bar=new T.Mesh(new T.BoxGeometry(.70,1,.82),new T.MeshStandardMaterial({color}));
   bar.position.x=(i-2)*2+(j-.5)*.78;scene.add(bar);bars.push(bar);
  });
 }
 let yaw,zoom,drag;
 function render(){
  camera.aspect=box.clientWidth/box.clientHeight;
  const r=Math.max(8.6,20/camera.aspect)*zoom;
  camera.position.set(r*Math.sin(yaw),1.65+r*.34,r*Math.cos(yaw));
  camera.lookAt(0,1.65,0);camera.updateProjectionMatrix();renderer.render(scene,camera);
 }
 function resize(){renderer.setSize(box.clientWidth,box.clientHeight);render()}
 function reset(){yaw=-.16;zoom=1;resize()}
 $('#reset').onclick=reset;
 box.onpointerdown=e=>{box.setPointerCapture(e.pointerId);drag=e.clientX};
 box.onpointermove=e=>{if(drag!=null){yaw+=(e.clientX-drag)/170;drag=e.clientX;render()}};
 box.onlostpointercapture=()=>drag=null;
 box.onwheel=e=>{e.preventDefault();zoom=Math.min(2,Math.max(.65,zoom+e.deltaY*.001));render()};
 new ResizeObserver(resize).observe(box);
 update=data=>{bars.forEach((b,i)=>{b.scale.y=.025+3.7*(data?data[names[i%2]][i>>1].score:0);b.position.y=b.scale.y/2});render()};
 reset();update();
}
try{graph()}catch(e){box.textContent='Enable WebGL for the 3D chart. The ranked labels are available below.'; $('details').open=true}
function clear(){
 version++;update(null);$('#ranks').replaceChildren();$('#run').disabled=false;
 document.querySelectorAll('.score').forEach(el=>{el.querySelector('strong').textContent='—';el.querySelector('span').textContent='No score'});
 file=null;if(preview)URL.revokeObjectURL(preview);$('#preview').removeAttribute('src');
 msg.textContent='Choose a photo to compare.';
}
function choose(blob){
 if(!blob)return;
 if(blob.size>8000000){msg.textContent='Choose a file no larger than 8 MB.';return}
 file=blob;preview=URL.createObjectURL(blob);$('#preview').src=preview;msg.textContent='Ready to compare.';
}
$('#photo').onchange=e=>{menu.value='';clear();choose(e.target.files[0])};
menu.onchange=async()=>{
 clear();$('#photo').value='';if(!menu.value)return;
 const id=version;
 try{
  const res=await fetch('samples/'+samples[+menu.value].file);if(!res.ok)throw Error();
  const blob=await res.blob();if(id!==version)return;choose(blob);compare()
 }catch(e){if(id===version)msg.textContent='Example unavailable. Upload your own photo.'}
};
async function compare(){
 if(!file){msg.textContent='Choose a photo first.';return}
 const id=++version;$('#run').disabled=true;msg.textContent='Running both models…';
 const form=new FormData();form.append('file',file,'input.jpg');
 try{
  const response=await fetch(API+'/predict',{method:'POST',body:form,signal:AbortSignal.timeout(90000)});
  if(!response.ok)throw Error(response.status===422?'Unsupported image. Try another JPG, PNG or WebP.':response.status===413?'Image too large. Try a smaller file.':'API unavailable. Retry after the server starts.');
  const data=await response.json();if(id!==version)return;
  $('#ranks').replaceChildren();
  names.forEach((n,i)=>{
    const first=data[n][0],el=document.querySelectorAll('.score')[i];
    el.querySelector('strong').textContent=first.label;el.querySelector('span').textContent=pct(first.score);
    const col=document.createElement('div');col.className=i?'b':'a';col.textContent=n;
    data[n].forEach((v,j)=>{const line=document.createElement('div');line.textContent=(j+1)+'. '+v.label+' · '+pct(v.score);col.append(line)});$('#ranks').append(col)
  });
  msg.textContent=(data.RepViT[0].id===data.SHViT[0].id?'Same first choice':'Different first choices')+(menu.value?'  ·  True label = '+samples[+menu.value].label:'  ·  Your photo');
  update(data)
 }catch(e){if(id===version){update(null);$('#ranks').replaceChildren();document.querySelectorAll('.score strong,.score span').forEach(el=>el.textContent='—');msg.textContent=/^(Unsupported|Image too|API unavailable)/.test(e.message)?e.message:'Could not reach the API. Check the connection and retry.'}}
 finally{if(id===version)$('#run').disabled=false}
}
$('#run').onclick=compare;
fetch('results.json').then(r=>r.json()).then(m=>names.forEach((n,i)=>{
 const v=m[n],row=$('tbody').insertRow();row.className=i?'b':'a';
 [n,pct(v.top1/m.n),pct(v.top5/m.n),v.median+' ms',(v.bytes/1e6).toFixed(2)+' MB'].forEach(s=>row.insertCell().textContent=s)
})).catch(()=> $('tbody').textContent='Benchmark unavailable.');
fetch('samples.json').then(r=>r.json()).then(s=>{
 samples=s;s.forEach((v,i)=>menu.add(new Option('Example '+(i+1)+' · '+v.label,i)));
 if(!s.length){menu.hidden=true;return}
 if(!version){menu.value='0';menu.onchange()}
}).catch(()=>menu.hidden=true)
