document.getElementById("demo").addEventListener("click",()=>{
 const form=document.getElementById("profile-form");
 const sample={citizenship:"Россия",city:"Москва",birth_date:"2005-05-15",education:"Среднее образование",field:"ИТ и аналитика",score:85,budget:12000,climate:"Умеренный",city_size:"Крупный"};
 for(const [key,value] of Object.entries(sample))form.elements[key].value=value;
 form.querySelectorAll('select[name^="lang_"]').forEach((el,i)=>el.value=i===0?"C1":"");
 form.querySelectorAll('input[name="countries"]').forEach(el=>el.checked=false);
});
