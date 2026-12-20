// Read and aggregate known C11 reports in memory. Never send PDF data to a URL.
const STATES=['J','JA','AR','ARM','NE','MOD'];
const ROW=/^(E\d+|EP\d+|A\d+|P\d+|S\d+Q\d+)\s+(.+?)\s+([A-Z/]+)\s+(J|JA|AR|ARM|NE|MOD)\s+(\d+)\s+([01])\s+([01])$/u;
const normalize=value=>value.normalize('NFC').replace(/\s+/gu,' ').trim();
export class ReportError extends Error{}

// Text positions keep the two tables separate even when PDF item order differs.
function lines(items,left=-Infinity,right=Infinity){
  const groups=[];
  for(const item of items.filter(i=>i.str?.trim()&&i.transform[4]>=left&&i.transform[4]<right)
      .sort((a,b)=>b.transform[5]-a.transform[5]||a.transform[4]-b.transform[4])){
    const y=item.transform[5];
    let group=groups.find(g=>Math.abs(g.y-y)<1);
    if(!group){group={y,items:[]};groups.push(group);}group.items.push(item);
  }
  return groups.sort((a,b)=>b.y-a.y).map(group=>{
    let text='',end=-Infinity;
    for(const item of group.items.sort((a,b)=>a.transform[4]-b.transform[4])){
      const x=item.transform[4];if(text&&x-end>.75)text+=' ';
      text+=item.str;end=x+item.width;
    }
    return normalize(text);
  });
}

function dateKey(match){
  const [year,month,day]=match[1].split('-').map(Number),h=Number(match[2]),m=Number(match[3]),s=Number(match[4]);
  const date=new Date(Date.UTC(year,month-1,day,h,m,s));
  if(date.getUTCFullYear()!==year||date.getUTCMonth()!==month-1||date.getUTCDate()!==day||h>23||m>59||s>59)
    throw new ReportError('L’horodatage du rapport est invalide.');
  return date.getTime();
}

export async function parseReport(content,catalog,pdfjs){
  if(content.byteLength>15*1024*1024||new TextDecoder().decode(content.slice(0,5))!=='%PDF-')
    throw new ReportError('Le fichier doit être un rapport PDF C11 de moins de 15 Mo.');
  let task;
  try{
    task=pdfjs.getDocument({data:new Uint8Array(content),isEvalSupported:false,useWasm:false,disableFontFace:true,useSystemFonts:false,stopAtErrors:true,verbosity:0});
    // No password prompt or encrypted-document processing is needed for C11.
    task.onPassword=()=>{task.destroy();};
    const pdf=await task.promise;
    if(pdf.numPages!==2)throw new ReportError('Le rapport doit contenir les deux pages du bilan C11 actuel.');
    const firstPage=await pdf.getPage(1),first=lines((await firstPage.getTextContent()).items).join(' ');
    if(!first.startsWith('Abréviations, bilan sommatif')||!first.includes('Rapport v3'))
      throw new ReportError('Format non pris en charge. Télécharge de nouveau le rapport depuis Abréviations.');
    const dossier=first.match(/Dossier : ([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\b/u);
    const stamp=first.match(/Date : (\d{4}-\d{2}-\d{2}) (\d{1,2}) h (\d{1,2}) min (\d{1,2}) s/u);
    const total=first.match(/\bTOTAL (\d+) (\d+) (\d+) (\d+) (\d+)\b/u);
    const unaided=first.match(/bonnes réponses : (\d+) sans aide/u),correction=first.match(/Corrigé affiché pour (\d+) questions/u);
    if(!dossier||!stamp||!total||!unaided||!correction)throw new ReportError('Les informations du sommaire sont incomplètes ou illisibles.');
    const page=await pdf.getPage(2),items=(await page.getTextContent()).items,mid=(page.view[0]+page.view[2])/2;
    const rows=Object.create(null);
    for(const line of [...lines(items,-Infinity,mid),...lines(items,mid,Infinity)]){
      const match=line.match(ROW);if(!match)continue;
      const [,code,cue,tags,state,attempts,hint,shown]=match,expected=catalog.questions[code];
      if(!expected||Object.hasOwn(rows,code))throw new ReportError('Une question est inconnue ou répétée dans le rapport.');
      if(normalize(cue)!==normalize(expected.repere)||tags!==expected.notions.join('/'))
        throw new ReportError('Les questions diffèrent du catalogue actuel. Ne mélange pas les versions des exercices.');
      const entry={state,attempts:Number(attempts),hint:Number(hint),correction:Number(shown)};
      if(!Number.isSafeInteger(entry.attempts)||entry.attempts>100000||(['J','JA','AR','ARM'].includes(state)&&entry.attempts===0))
        throw new ReportError('Un compteur d’essais est incohérent.');
      rows[code]=entry;
    }
    if(Object.keys(rows).length!==Object.keys(catalog.questions).length)
      throw new ReportError('Les 62 questions n’ont pas pu être lues. Utilise le PDF original téléchargé, sans le réimprimer.');
    const count=state=>Object.values(rows).filter(r=>r.state===state).length;
    const sum=key=>Object.values(rows).reduce((n,r)=>n+r[key],0);
    const totals=[count('J')+count('JA'),count('AR')+count('ARM'),count('NE')+count('MOD'),sum('hint'),sum('attempts')];
    if(totals.some((n,i)=>n!==Number(total[i+1]))||count('J')!==Number(unaided[1])||sum('correction')!==Number(correction[1]))
      throw new ReportError('Les résultats par question ne correspondent pas au sommaire.');
    return {dossier:dossier[1],date:dateKey(stamp),rows};
  }catch(error){
    if(error instanceof ReportError)throw error;
    throw new ReportError('Le PDF est illisible ou protégé. Utilise le rapport original téléchargé depuis le site C11.');
  }finally{if(task)await task.destroy();}
}

export function aggregate(reports,catalog){
  const kept=new Map();
  for(const report of reports){
    const old=kept.get(report.dossier);
    const signature=r=>JSON.stringify(Object.keys(catalog.questions).map(code=>r.rows[code]));
    if(old&&old.date===report.date&&signature(old)!==signature(report))
      throw new ReportError('Deux versions différentes d’un même dossier ont le même horodatage. Garde seulement la bonne version.');
    if(!old||report.date>old.date)kept.set(report.dossier,report);
  }
  if(!kept.size)throw new ReportError('Ajoute au moins un rapport PDF.');
  const questions=Object.entries(catalog.questions).map(([question,definition])=>{
    const entries=[...kept.values()].map(r=>r.rows[question]);
    const counts=Object.fromEntries(STATES.map(state=>[state,entries.filter(e=>e.state===state).length]));
    return {question,...definition,...counts,evaluees:counts.J+counts.JA+counts.AR+counts.ARM,
      indices:entries.reduce((n,e)=>n+e.hint,0),corriges:entries.reduce((n,e)=>n+e.correction,0),essais:entries.reduce((n,e)=>n+e.attempts,0)};
  });
  // The returned object contains only public labels and aggregated numbers.
  return {rapports:kept.size,doublons:reports.length-kept.size,questions};
}

export function markdown(result,catalog){
  const rows=result.questions,sum=(rows,key)=>rows.reduce((n,r)=>n+r[key],0);
  const lines=['# Bilan de classe, Abréviations','',`Rapports distincts retenus : ${result.rapports}. Exports en double écartés : ${result.doublons}.`,
    'Un rapport par élève doit avoir été sélectionné. Un dossier de navigateur ne prouve pas une identité.','',
    'Ce document contient uniquement des statistiques de groupe et les repères publics des exercices.',
    'Aucun nom, nom de fichier, identifiant de dossier, horodatage de remise ou détail individuel n’est inclus.','',
    '## Résumé','','| Justes sans aide | Justes après aide | À revoir | Marge seule | Non évaluées | Modifiées | Indices | Corrigés | Essais |',
    '|---:|---:|---:|---:|---:|---:|---:|---:|---:|',
    '| '+[...STATES,'indices','corriges','essais'].map(k=>sum(rows,k)).join(' | ')+' |','',
    'Les totaux portent sur les réponses aux questions, pas sur des nombres d’élèves différents.','',
    '## Analyse par notion','','| Notion | Évaluées | Sans aide | Après aide | Erreurs hors marge | Marge seule | Non évaluées ou modifiées |','|---|---:|---:|---:|---:|---:|---:|'];
  for(const [tag,label]of Object.entries(catalog.notions)){
    const related=rows.filter(r=>r.notions.includes(tag));
    lines.push('| '+label+' | '+['evaluees','J','JA','AR','ARM'].map(k=>sum(related,k)).join(' | ')+' | '+(sum(related,'NE')+sum(related,'MOD'))+' |');
  }
  lines.push('','Une question à plusieurs notions est présente dans chacune des notions concernées. Ne pas additionner ces lignes pour obtenir le total de classe.','',
    '## Résultats par question','','| Question | Repère | Notions | J | JA | AR | ARM | NE | MOD | Évaluées | Réussite % | Sans aide % | Indices | Corrigés | Essais |',
    '|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|');
  for(const r of rows){
    const rates=r.evaluees?[(100*(r.J+r.JA)/r.evaluees).toFixed(1),(100*r.J/r.evaluees).toFixed(1)]:['s.o.','s.o.'];
    lines.push('| '+[r.question,r.repere,r.notions.join('/'),...STATES.map(s=>r[s]),r.evaluees,...rates,r.indices,r.corriges,r.essais].join(' | ')+' |');
  }
  lines.push('','## Consignes pour le LLM','',
    'Analyse uniquement les statistiques ci-dessus. Repère les questions les plus difficiles et les notions à reprendre. Propose des activités de révision et cite les codes des questions.',
    'J = juste sans aide; JA = juste après aide; AR = à revoir hors problème de marge seule; ARM = marge seule à revoir; NE = non évaluée; MOD = modifiée et non vérifiée.',
    'Pour les taux, le dénominateur est J + JA + AR + ARM. Exclure NE et MOD et signaler les questions trop peu essayées. Ne pas interpréter les questions non faites comme des échecs.',
    'Distinguer la réussite après aide de la réussite sans aide, et les erreurs de marge des difficultés sur les règles. Indices et corrigés comptent les questions aidées; les essais comptent les réponses différentes vérifiées.',
    'Une erreur sur une question à plusieurs notions ne permet pas à elle seule de localiser la règle difficile. Les résultats sont formatifs, pas une preuve de maîtrise ou d’identité.',
    'Ne pas tenter de reconnaître un élève. Les statistiques sans noms ne garantissent pas à elles seules l’anonymat, surtout avec un petit groupe. Relire le bilan avant de le partager.','');
  return lines.join('\n');
}
