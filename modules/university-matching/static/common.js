const $ = (sel, scope=document) => scope.querySelector(sel);
const $$ = (sel, scope=document) => [...scope.querySelectorAll(sel)];
const opts = {
 education_level:[['secondary','Среднее образование'],['bachelor','Бакалавриат'],['master','Магистратура']],
 field:[['it','ИТ и аналитика'],['business','Экономика и управление'],['engineering','Инженерия'],['humanities','Гуманитарные науки']],
 climate:[['any','Без предпочтений'],['mild','Умеренный'],['cool','Прохладный']],
 city_size:[['any','Любой'],['small','Небольшой'],['large','Крупный']],
 countries:[['DE','Германия'],['NL','Нидерланды'],['FI','Финляндия'],['PL','Польша'],['CZ','Чехия']],
 languages:[['en','Английский'],['de','Немецкий'],['nl','Нидерландский'],['fi','Финский'],['pl','Польский'],['cs','Чешский']],
 levels:[...['A1','A2','B1','B2','C1','C2'].map(x=>[x,x]),['native','Носитель']]
};
function options(el, values, placeholder=false) {
 el.replaceChildren();
 if(placeholder) el.add(new Option('Выберите значение',''));
 for(const [v,n] of values) el.add(new Option(n,v));
}
function uiText(message) {
 return typeof message==='string'?message.trim().replace(/\.$/,''):message;
}
function notice(id,message,kind='') {
 const e=$(id); e.textContent=uiText(message); e.className='notice '+kind;
}
async function api(url, data) {
 let response;
 try { response=await fetch(url,data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}); }
 catch(e){throw new Error('Нет соединения с локальным Flask-сервером. Проверьте запуск app.py.');}
 const body=await response.json().catch(()=>({message:'Сервер вернул некорректный ответ.'}));
 if(!response.ok){const error=new Error(body.message||'Ошибка запроса.'); error.fields=body.errors||{}; throw error;}
 return body;
}
function clearErrors(form) {
 $$('.error',form).forEach(e=>e.textContent='');
 $$('.invalid',form).forEach(e=>{e.classList.remove('invalid');e.removeAttribute('aria-invalid');});
}
function showErrors(form, errors={}) {
 clearErrors(form);
 for(const [name,message] of Object.entries(errors)){
  const e=$('[data-error="'+name+'"]',form); if(e)e.textContent=uiText(message);
  const input=form.elements.namedItem(name); if(input?.classList){input.classList.add('invalid');input.setAttribute('aria-invalid','true');}
 }
}
function initProfile(form) {
 for(const k of ['education_level','field','climate','city_size']) options(form.elements[k],opts[k],!['climate','city_size'].includes(k));
 const countries=$('#countries',form); countries.replaceChildren();
 for(const [v,n] of opts.countries){const label=document.createElement('label');label.className='chip';const c=document.createElement('input');c.type='checkbox';c.name='country';c.value=v;label.append(c,document.createTextNode(n));countries.append(label);}
 addLanguage(form,'en','B2');
 $('#add-language',form).addEventListener('click',()=>{if($$('.language-row',form).length<6)addLanguage(form);});
}
function addLanguage(form,lang='en',level='B2'){
 const wrap=document.createElement('div');wrap.className='language-row';
 const l=document.createElement('select'),v=document.createElement('select'),b=document.createElement('button');
 l.setAttribute('aria-label','Язык');v.setAttribute('aria-label','Уровень');options(l,opts.languages);options(v,opts.levels);
 l.value=lang;v.value=level;b.className='btn ghost';b.type='button';b.textContent='×';b.setAttribute('aria-label','Удалить язык');b.addEventListener('click',()=>{wrap.remove();form.dispatchEvent(new Event('input',{bubbles:true}));});
 wrap.append(l,v,b);$('#languages',form).append(wrap);
}
function profileData(form){
 const formData=new FormData(form);
 const p={schema_version:1,user_id:1,education_level:formData.get('education_level'),field:formData.get('field'),
 exam_score:formData.get('exam_score'),budget_eur:formData.get('budget_eur'),climate:formData.get('climate'),city_size:formData.get('city_size'),
 preferred_countries:formData.getAll('country'),languages:$$('.language-row',form).map(row=>{const [a,b]=$$('select',row);return {language:a.value,level:b.value};})};
 for(const name of ['citizenship','city','birth_date'])if(form.elements[name])p[name]=formData.get(name);
 return p;
}
function applyProfile(form,p) {
 for(const k of ['education_level','field','exam_score','budget_eur','climate','city_size','citizenship','city','birth_date'])
  if(form.elements[k]&&p[k]!==undefined) form.elements[k].value=p[k];
 $$('input[name=country]',form).forEach(e=>e.checked=(p.preferred_countries||[]).includes(e.value));
 if(Array.isArray(p.languages)){$('#languages',form).replaceChildren();p.languages.slice(0,6).forEach(x=>addLanguage(form,x.language,x.level));}
}
const demo={schema_version:1,user_id:1,citizenship:'Россия',city:'Москва',birth_date:'2005-05-15',education_level:'secondary',field:'it',exam_score:85,languages:[{language:'en',level:'C1'}],budget_eur:12000,preferred_countries:['DE','FI','PL'],climate:'mild',city_size:'large'};
