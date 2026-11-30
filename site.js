const header=document.querySelector('#header'),menu=document.querySelector('.menu-toggle'),nav=document.querySelector('#nav');
const setHeader=()=>header.classList.toggle('scrolled',scrollY>24);addEventListener('scroll',setHeader,{passive:true});setHeader();
menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')==='true';menu.setAttribute('aria-expanded',String(!open));nav.classList.toggle('open',!open)});
nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{nav.classList.remove('open');menu.setAttribute('aria-expanded','false')}));
document.querySelector('#year').textContent=new Date().getFullYear();
document.querySelector('#lead-form').addEventListener('submit',e=>{e.preventDefault();const data=new FormData(e.currentTarget);const text=[`Здравствуйте! Меня зовут ${data.get('name')||'—'}.`,`Телефон: ${data.get('phone')}.`,`Задача: ${data.get('message')||'Нужна консультация.'}`].join('\n');location.href=`https://wa.me/79217727177?text=${encodeURIComponent(text)}`});

const manuals=[
  {title:'Suzuki DF40A / DF60A — технический паспорт',meta:'Подвесные двигатели · руководство',type:'manual',q:'suzuki df40a df60a',url:'/preview/manuals/df40a-df60a-tehpasport.pdf'},
  {title:'Suzuki DF40A / DF60A — каталог деталей',meta:'Подвесные двигатели · запчасти',type:'catalog',q:'suzuki df40a df60a',url:'/preview/manuals/df40a-df60a-katalog.pdf'},
  {title:'Suzuki DF70A / DF100B — технический паспорт',meta:'Подвесные двигатели · руководство',type:'manual',q:'suzuki df70a df80a df90a df100b',url:'/preview/manuals/df70a-df100b-tehpasport.pdf'},
  {title:'Suzuki DF200AP — технический паспорт',meta:'Подвесные двигатели · руководство',type:'manual',q:'suzuki df200ap',url:'/preview/manuals/df200ap-tehpasport.pdf'},
  {title:'Suzuki DF200AP — каталог деталей',meta:'Подвесные двигатели · запчасти',type:'catalog',q:'suzuki df200ap',url:'/preview/manuals/df200ap-katalog.pdf'},
  {title:'Suzuki DF250AP / DF300AP — технический паспорт',meta:'Подвесные двигатели · руководство',type:'manual',q:'suzuki df250ap df300ap',url:'/preview/manuals/df300ap-df250ap-tehpasport.pdf'},
  {title:'Suzuki DF250AP / DF300AP — каталог деталей',meta:'Подвесные двигатели · запчасти',type:'catalog',q:'suzuki df250ap df300ap',url:'/preview/manuals/df300ap-df250ap-katalog.pdf'},
  {title:'Suzuki DF325A / DF350A — технический паспорт',meta:'Подвесные двигатели · руководство',type:'manual',q:'suzuki df325a df350a',url:'/preview/manuals/df325a-df350a-tehpasport.pdf'},
  {title:'Suzuki DT9.9A / DT15A — технический паспорт',meta:'Подвесные двигатели · руководство',type:'manual',q:'suzuki dt9.9a dt15a',url:'/preview/manuals/dt9.9a-dt15a-tehpasport.pdf'},
  {title:'ГОСТ 228-79 — якорные цепи',meta:'Судовое снабжение · стандарт',type:'standard',q:'гост 228 79 якорные цепи',url:'/preview/manuals/gost-228-79-yakornye-cepi.pdf'},
  {title:'ГОСТ Р 51722-2001 — судовое снабжение',meta:'Судовое снабжение · стандарт',type:'standard',q:'гост 51722 2001 снабжение',url:'/preview/manuals/gost-r-51722-2001-snabzhenie.pdf'}
];
const manualQuery=document.querySelector('#manual-query'),manualType=document.querySelector('#manual-type'),manualResults=document.querySelector('#manual-results'),manualCount=document.querySelector('#manual-count');
function renderManuals(){const query=manualQuery.value.trim().toLowerCase(),type=manualType.value;const found=manuals.filter(item=>(!type||item.type===type)&&(!query||`${item.title} ${item.q}`.toLowerCase().includes(query)));manualCount.textContent=found.length?`Найдено: ${found.length}`:'Совпадений нет';manualResults.innerHTML=found.length?found.slice(0,6).map(item=>`<a class="manual-result" href="${item.url}" target="_blank" rel="noopener"><span><b>${item.title}</b><span>${item.meta}</span></span><strong>Открыть PDF</strong></a>`).join(''):'<p class="manual-empty">Попробуйте указать только модель или мощность. Если документа ещё нет на сайте, напишите нам — проверим полный архив.</p>'}
manualQuery.addEventListener('input',renderManuals);manualType.addEventListener('change',renderManuals);renderManuals();
document.querySelectorAll('[data-product]').forEach(button=>button.addEventListener('click',()=>{document.querySelector('[name="message"]').value=`Нужен подбор: ${button.dataset.product}`;document.querySelector('#contact').scrollIntoView({behavior:'smooth'});document.querySelector('[name="phone"]').focus({preventScroll:true})}));
