const header=document.querySelector('#header'),menu=document.querySelector('.menu-toggle'),nav=document.querySelector('#nav');
const setHeader=()=>header.classList.toggle('scrolled',scrollY>24);addEventListener('scroll',setHeader,{passive:true});setHeader();
menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')==='true';menu.setAttribute('aria-expanded',String(!open));nav.classList.toggle('open',!open)});
nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{nav.classList.remove('open');menu.setAttribute('aria-expanded','false')}));
document.querySelector('#year').textContent=new Date().getFullYear();
document.querySelector('#lead-form').addEventListener('submit',e=>{e.preventDefault();const data=new FormData(e.currentTarget);const text=[`Здравствуйте! Меня зовут ${data.get('name')||'—'}.`,`Телефон: ${data.get('phone')}.`,`Задача: ${data.get('message')||'Нужна консультация.'}`].join('\n');location.href=`https://wa.me/79217727177?text=${encodeURIComponent(text)}`});
