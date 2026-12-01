const header=document.querySelector('#header'),menu=document.querySelector('.menu-toggle'),nav=document.querySelector('#nav');
const setHeader=()=>header.classList.toggle('scrolled',scrollY>24);addEventListener('scroll',setHeader,{passive:true});setHeader();
menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')==='true';menu.setAttribute('aria-expanded',String(!open));nav.classList.toggle('open',!open)});
nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{nav.classList.remove('open');menu.setAttribute('aria-expanded','false')}));
document.querySelector('#year').textContent=new Date().getFullYear();
const form = document.querySelector('#lead-form');
const context = document.querySelector('#request-context');
const topic = document.querySelector('#request-topic');

function selectTopic(text) {
  topic.textContent = text;
  context.hidden = false;
  location.hash = 'contact';
  form.elements.message.focus({ preventScroll: true });
}

document.querySelector('#clear-topic').addEventListener('click', () => {
  context.hidden = true;
  topic.textContent = '';
  form.elements.message.focus();
});

form.addEventListener('submit', event => {
  event.preventDefault();
  const data = new FormData(form);
  const lines = [
    'Здравствуйте!',
    data.get('name') && 'Имя: ' + data.get('name'),
    'Телефон: ' + data.get('phone'),
    topic.textContent,
    data.get('message')
  ];
  location.href = 'https://wa.me/79217727177?text=' + encodeURIComponent(lines.filter(Boolean).join('\n'));
});

document.querySelectorAll('[data-service-request]').forEach(link => {
  link.addEventListener('click', event => {
    event.preventDefault();
    const row = link.closest('details');
    const service = row.querySelector('summary strong').textContent;
    const task = row.querySelector('select').value;
    const detail = row.querySelector('input').value.trim();
    selectTopic([service, task, detail].filter(Boolean).join(' — '));
  });
});

document.querySelectorAll('[data-product]').forEach(button => {
  button.addEventListener('click', () => selectTopic('Подбор оборудования: ' + button.dataset.product));
});

const manuals=[
  {title:"Force 9.9 / 15 — руководство по ремонту",meta:"№ 855906 · на английском · по запросу",type:"repair",q:"force 9.9 15 855906"},
  {title:'Suzuki DF40A / DF60A — инструкция по эксплуатации',meta:'Для владельца',type:'manual',q:'suzuki df40a df50a df60a df50av df60av 99011-88l40-059',url:'/preview/manuals/df40a-df60a-tehpasport.pdf'},
  {title:'Suzuki DF40A / DF60A — каталог деталей',meta:'Каталог деталей',type:'catalog',q:'suzuki df40a df50a df60a 9900b-45236',url:'/preview/manuals/df40a-df60a-katalog.pdf'},
  {title:'Suzuki DF70A / DF100B — технический паспорт',meta:'Для владельца',type:'manual',q:'suzuki df70a df80a df90a df100b',url:'/preview/manuals/df70a-df100b-tehpasport.pdf'},
  {title:'Suzuki DF200AP — инструкция по эксплуатации',meta:'Для владельца',type:'manual',q:'suzuki df200ap 99011-96l10-059',url:'/preview/manuals/df200ap-tehpasport.pdf'},
  {title:'Suzuki DF200AP — каталог деталей',meta:'Каталог деталей',type:'catalog',q:'suzuki df200ap',url:'/preview/manuals/df200ap-katalog.pdf'},
  {title:'Suzuki DF250AP / DF300AP — инструкция по эксплуатации',meta:'Для владельца',type:'manual',q:'suzuki df250ap df300ap 99011-98j40-059',url:'/preview/manuals/df300ap-df250ap-tehpasport.pdf'},
  {title:'Suzuki DF250AP / DF300AP — каталог деталей',meta:'Каталог деталей',type:'catalog',q:'suzuki df250ap df300ap',url:'/preview/manuals/df300ap-df250ap-katalog.pdf'},
  {title:'Suzuki DF325A / DF350A — технический паспорт',meta:'Для владельца',type:'manual',q:'suzuki df325a df350a',url:'/preview/manuals/df325a-df350a-tehpasport.pdf'},
  {title:'Suzuki DT9.9A / DT15A — инструкция по эксплуатации',meta:'Для владельца',type:'manual',q:'suzuki dt9.9a dt15a 99011-90l60-063',url:'/preview/manuals/dt9.9a-dt15a-tehpasport.pdf'},
  {title:'ГОСТ 228-79 — якорные цепи',meta:'Судовое снабжение · стандарт',type:'standard',q:'гост 228 79 якорные цепи',url:'/preview/manuals/gost-228-79-yakornye-cepi.pdf'},
  {title:'ГОСТ Р 51722-2001 — судовое снабжение',meta:'Судовое снабжение · стандарт',type:'standard',q:'гост 51722 2001 снабжение',url:'/preview/manuals/gost-r-51722-2001-snabzhenie.pdf'}
];
const queryInput = document.querySelector('#manual-query');
const typeInput = document.querySelector('#manual-type');
const results = document.querySelector('#manual-results');
const count = document.querySelector('#manual-count');
const request = document.querySelector('#document-request');

function renderDocuments(showAll = false) {
  const query = queryInput.value.trim().toLowerCase();
  const category = typeInput.value;
  const matches = manuals.filter(item =>
    (!category || category === item.type) &&
    query.split(/\s+/).every(word => (item.title + ' ' + item.q).toLowerCase().includes(word))
  );
  results.replaceChildren();
  count.textContent = matches.length ? 'Найдено документов: ' + matches.length : 'Совпадений нет';
  const compact = !query && !category && showAll !== true;
  for (const item of compact ? matches.slice(0, 3) : matches) {
    const row = document.createElement('div');
    row.className = 'document-row';
    const title = document.createElement('strong');
    title.textContent = item.title;
    const meta = document.createElement('small');
    meta.textContent = item.meta;
    row.append(title, meta);
    if (item.url) {
      const open = document.createElement('a');
      open.href = item.url;
      open.target = '_blank';
      open.rel = 'noopener';
      open.textContent = 'Открыть документ';
      row.append(open);
    }
    const ask = document.createElement('button');
    ask.type = 'button';
    ask.textContent = item.url ? 'Задать вопрос' : 'Запросить руководство';
    ask.addEventListener('click', () => selectTopic((item.url ? 'Вопрос по документу: ' : 'Запрос документа: ') + item.title));
    row.append(ask);
    results.append(row);
  }
  if (compact && matches.length > 3) {
    const expand = document.createElement('button');
    expand.type = 'button';
    expand.className = 'document-action';
    expand.textContent = 'Показать все документы (' + matches.length + ')';
    expand.addEventListener('click', () => renderDocuments(true));
    results.append(expand);
  }
  request.hidden = matches.length > 0;
}

request.addEventListener('click', () => {
  const category = typeInput.value ? typeInput.selectedOptions[0].textContent : '';
  selectTopic(['Запрос документа', category, queryInput.value.trim()].filter(Boolean).join(' — '));
});
queryInput.addEventListener('input', renderDocuments);
typeInput.addEventListener('change', renderDocuments);
window.addEventListener('pageshow', renderDocuments);
renderDocuments();
