const form=$('#match-form');initProfile(form);
let result=null, revision=0;
const plural=new Intl.PluralRules("ru-RU");
const variantCount=n=>n+" "+({one:"вариант",few:"варианта",many:"вариантов",other:"варианта"}[plural.select(n)]);
const euro=v=>new Intl.NumberFormat('ru-RU',{style:'currency',currency:'EUR',maximumFractionDigits:0}).format(v);
function element(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;}
function render(data){
 result=data;const box=$('#cards');box.replaceChildren();const count=data.recommendations.length;$('#count').textContent=variantCount(count);$('#result-state').hidden=count>0;
 if(!count){$('#result-state').replaceChildren(element('strong','Подходящие вузы не найдены'),element('div','Попробуй изменить страны, бюджет, направление или языковые параметры'));}
 for(const item of data.recommendations){
  const card=element('article',undefined,'result-card'),top=element('div',undefined,'card-top'),title=element('div');
  title.append(element('h3',item.name),element('div',item.program+' · '+(opts.countries.find(c=>c[0]===item.country)?.[1]||item.country),'sub'));
  top.append(title,element('div',item.match+'%','score'));card.append(top);
  const pills=element('div',undefined,'pills');pills.append(element('span',euro(item.annual_cost_eur)+' / год','pill'),element('span','Балл от '+item.min_score,'pill'),element('span','Язык '+item.min_language_level,'pill'));card.append(pills);
  const details=element('details'),summary=element('summary','Почему этот вариант подходит?'),ul=element('ul');item.reasons.forEach(reason=>ul.append(element('li',reason)));details.append(summary,ul);card.append(details);box.append(card);
 }
}
function showPending(){
 $('#cards').replaceChildren();$('#count').textContent='';$('#result-state').hidden=false;
 $('#result-state').replaceChildren(element('strong','Параметры изменились'),element('div','Выполни подбор заново, чтобы увидеть актуальные рекомендации'));
}
function stale(){
 revision++;
 if(result || $('#run').disabled || $('#count').textContent==='Нужно обновить'){
  result=null;showPending();$('#count').textContent='Нужно обновить';
  notice('#message','Параметры изменились — выполни подбор заново');
 }
}
form.addEventListener('input',stale);$('#add-language').addEventListener('click',stale);
$('#demo').addEventListener('click',()=>{applyProfile(form,{...demo,preferred_countries:[]});stale();});
$('#import').addEventListener('click',()=>$('#file').click());
$('#file').addEventListener('change',async e=>{try{const file=e.target.files[0];if(!file)return;if(file.size>65536)throw Error('Файл слишком большой.');const p=JSON.parse(await file.text());if(!p||typeof p!=='object'||Array.isArray(p)||p.schema_version!==1)throw Error('Ожидается JSON анкеты версии 1.');if(!Array.isArray(p.languages)||p.languages.some(x=>!x||typeof x!=='object')||!Array.isArray(p.preferred_countries))throw Error('Неверная структура анкеты.');applyProfile(form,p);stale();if(!result)notice('#message','Анкета импортирована. Проверь параметры и запусти подбор.','good');}catch(err){notice('#message',err.message,'bad');}finally{e.target.value='';}});
form.addEventListener('submit',async e=>{e.preventDefault();clearErrors(form);const requestRevision=++revision;$('#run').disabled=true;notice('#message','Выполняется подбор…');
 try{const data=await api('/api/match',profileData(form));if(requestRevision!==revision)return;render(data);notice('#message',data.recommendations.length?'Результат сохранён локально.':'Нет вузов, удовлетворяющих минимальным критериям.',data.recommendations.length?'good':'');}
 catch(err){if(requestRevision!==revision)return;showErrors(form,err.fields);notice('#message',err.message,'bad');if(result)$('#count').textContent='Предыдущий результат';}
 finally{$('#run').disabled=false;}
});
Promise.all([api('/api/catalog'),api('/api/match/last')]).then(([catalog,last])=>{$('#catalog-info').textContent=catalog.count+' учебных программ · '+catalog.countries+' стран';if(last.result && revision===0){applyProfile(form,last.result.profile);render(last.result);notice('#message','Загружен последний сохранённый результат.','good');}}).catch(err=>notice('#message',err.message,'bad'));
