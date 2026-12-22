const $ = selector => document.querySelector(selector);
const form = $('form'), steps = [...document.querySelectorAll('section')];
const tabs = [...document.querySelectorAll('li button')];
let index = 0;
function show(i) {
  index = i;
  steps.forEach((s, j) => {
    s.hidden = j !== i;
    tabs[j].setAttribute('aria-current', i === j ? 'step' : 'false');
  });
  $('#counter').textContent = 'ШАГ ' + (i + 1) + ' ИЗ 5';
  $('progress').value = i + 1;
  $('#back').disabled = i === 0;
  $('#next').textContent = i === 4 ? 'Сохранить анкету' : 'Далее →';
  form.hidden = false;
  $('#result').hidden = true;
  if ($('#saved')) $('#saved').hidden = false;
}
tabs.forEach((tab, i) => tab.onclick = () => show(i));
$('#back').onclick = () => show(index - 1);
$('#edit').onclick = () => show(0);
function clearErrors() {
  form.querySelectorAll('small').forEach(e => e.textContent = '');
  form.querySelectorAll('[aria-invalid]').forEach(e => e.removeAttribute('aria-invalid'));
  $('#alert').textContent = '';
}
form.oninput = e => {
  const hint = document.getElementById('e-' + e.target.name);
  if (hint) hint.textContent = '';
  e.target.removeAttribute('aria-invalid');
};
$('#demo').onclick = () => {
  const sample = {citizenship:'Россия', city:'Москва', birth_date:'2005-04-15',
    education:'Бакалавриат', field:'Информатика', score:85, lang_0:'B2', lang_4:'Носитель',
    lang_1:'', lang_2:'', lang_3:'', budget:12000, climate:'Умеренный', city_size:'Крупный'};
  for (const [k,v] of Object.entries(sample)) form.elements[k].value = v;
  for (const box of form.elements.countries) box.checked = ['Германия','Италия'].includes(box.value);
  clearErrors();
};
form.onsubmit = async event => {
  event.preventDefault();
  if (index < 4) return show(index + 1);
  clearErrors();
  const data = new FormData(form);
  $('#next').disabled = true;
  try {
    const response = await fetch('/api/profile', {method:'POST', body:data, headers:{'X-Profile':'form'}});
    const result = await response.json();
    if (!response.ok) {
      for (const [key, message] of Object.entries(result.errors)) {
        const input = form.querySelector('[name="' + key + '"]');
        if (!input) throw Error();
        input.setAttribute('aria-invalid', 'true');
        input.setAttribute('aria-describedby', 'e-' + key);
        document.getElementById('e-' + key).textContent = message;
      }
      const first = $('[aria-invalid]');
      show(steps.indexOf(first.closest('section')));
      $('#alert').textContent = 'Проверьте выделенные поля. Изменения не сохранены.';
      first.focus();
      return;
    }
    form.hidden = true;
    $('#result').hidden = false;
    if ($('#saved')) $('#saved').hidden = true;
    $('#summary').textContent = [data.get('field'), data.getAll('countries').join(', '),
      data.get('budget') + ' € в год'].join(' · ');
  } catch {
    $('#alert').textContent = 'Не удалось подтвердить сохранение. Проверьте запуск сервера.';
  } finally { $('#next').disabled = false; }
};
show(0);
