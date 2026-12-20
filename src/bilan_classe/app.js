import {ReportError,parseReport,aggregate,markdown} from './analyse.js?v=2';

const input=document.querySelector('#reports'),status=document.querySelector('#status'),action=document.querySelector('#analyse'),result=document.querySelector('#result');
let selected=[],output='',busy=false,downloadUrl,engine,outputName='Bilan-classe-C11.md';
function resetResult(){output='';result.hidden=true;document.querySelector('#preview').textContent='';if(downloadUrl){URL.revokeObjectURL(downloadUrl);downloadUrl=undefined;}}
function choose(files){if(busy)return;selected=[...files];resetResult();status.textContent='';status.className='';const list=document.querySelector('#files');list.replaceChildren();for(const file of selected){const item=document.createElement('li');item.textContent=file.name;list.append(item);}action.disabled=!selected.length;}
input.addEventListener('change',()=>choose(input.files));
const drop=document.querySelector('#drop');
drop.addEventListener('dragover',event=>{event.preventDefault();drop.classList.add('over');});
drop.addEventListener('dragleave',()=>drop.classList.remove('over'));
drop.addEventListener('drop',event=>{event.preventDefault();drop.classList.remove('over');choose(event.dataTransfer.files);});
document.querySelector('#clear').addEventListener('click',()=>{if(busy)return;input.value='';choose([]);});

async function loadEngine(){
  if(!engine)engine=Promise.all([import('./vendor/pdfjs-6.5.438.min.mjs'),fetch(new URL('catalogues.json?v=2',import.meta.url)).then(response=>{
    if(!response.ok)throw Error('Catalogue indisponible');return response.json();
  })]).then(([pdfjs,catalog])=>{
    pdfjs.GlobalWorkerOptions.workerSrc=new URL('vendor/pdfjs-worker-6.5.438.min.mjs',import.meta.url).href;
    return {pdfjs,catalog};
  }).catch(()=>{engine=undefined;throw new ReportError('Les fichiers de l’outil n’ont pas pu être chargés. Vérifie la connexion, puis réessaie.');});
  return engine;
}
action.addEventListener('click',async()=>{
  resetResult();busy=true;action.disabled=true;input.disabled=true;document.querySelector('#clear').disabled=true;status.className='';
  try{
    if(!selected.length||selected.length>200||selected.reduce((n,f)=>n+f.size,0)>50*1024*1024)
      throw new ReportError('Choisis de 1 à 200 rapports, pour un total de moins de 50 Mo.');
    status.textContent='Préparation du lecteur PDF…';
    const {pdfjs,catalog}=await loadEngine(),reports=[],errors=[];
    for(const [i,file]of selected.entries()){
      status.textContent=`Lecture du rapport ${i+1} sur ${selected.length}, dans ce navigateur…`;
      try{
        if(file.size>15*1024*1024)throw new ReportError('Le fichier dépasse 15 Mo.');
        reports.push(await parseReport(await file.arrayBuffer(),catalog,pdfjs));
      }catch(error){errors.push(`Fichier ${i+1} : ${error instanceof ReportError?error.message:'Le PDF n’a pas pu être lu.'}`);}
    }
    if(errors.length)throw new ReportError('Le bilan n’a pas été créé. Retire ou remplace les fichiers indiqués.\n'+errors.join('\n'));
    const data=aggregate(reports,catalog);output=markdown(data,catalog);
    outputName=data.sections.length===1?'Bilan-classe-'+catalog.sections[data.sections[0].slug].section.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^A-Za-z0-9]+/g,'-')+'.md':'Bilan-classe-C11.md';
    document.querySelector('#preview').textContent=output;result.hidden=false;
    status.textContent=`Rapports distincts regroupés : ${data.rapports}. Exports en double écartés : ${data.doublons}. Le bilan est prêt.`;
  }catch(error){status.className='error';status.textContent=error instanceof ReportError?error.message:'Le bilan n’a pas pu être créé. Utilise les PDF originaux du site C11.';}
  finally{busy=false;action.disabled=!selected.length;input.disabled=false;document.querySelector('#clear').disabled=false;}
});
document.querySelector('#download').addEventListener('click',()=>{if(!output)return;if(downloadUrl)URL.revokeObjectURL(downloadUrl);downloadUrl=URL.createObjectURL(new Blob([output],{type:'text/markdown;charset=utf-8'}));const a=document.createElement('a');a.href=downloadUrl;a.download=outputName;a.click();});
