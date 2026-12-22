/* Проверка в конце статьи. Разметку собирает tools/pages.py (quiz_block). */
(function(){
  function each(l,f){[].forEach.call(l,f)}
  function word(n,a,b,c){var d=n%10,h=n%100;return h>10&&h<15?c:d===1?a:d>1&&d<5?b:c}
  each(document.querySelectorAll('.quiz'),function(z){
    var qs=[].slice.call(z.querySelectorAll('.qz-q')),bar=z.querySelector('.qz-bar'),go=z.querySelector('.qz-go'),again=z.querySelector('.qz-again'),
        n=z.querySelector('.qz-n'),res=z.querySelector('.qz-result'),warned='';
    bar.hidden=false;
    function empty(){return qs.filter(function(q){return !q.querySelector('input:checked')})}
    function count(){n.textContent='Отвечено: '+(qs.length-empty().length)+' из '+qs.length}
    function reset(){
      each(z.querySelectorAll('input'),function(i){i.checked=false;i.disabled=false});
      each(z.querySelectorAll('.qz-o'),function(o){o.classList.remove('good','bad','miss');o.querySelector('.qz-m').textContent=''});
      qs.forEach(function(q){q.classList.remove('ok','part','no');q.querySelector('.qz-why').hidden=true});
      res.hidden=true;go.hidden=false;again.hidden=true;warned='';count();
    }
    z.addEventListener('change',function(){warned='';count()});
    go.addEventListener('click',function(){
      var e=empty().map(function(q){return qs.indexOf(q)+1}).join(', ');
      if(e&&warned!==e){warned=e;n.textContent='Без ответа: '+e+'. Ответьте или нажмите ещё раз, чтобы увидеть результат.';return}
      var full=0,part=0,refs=[];
      qs.forEach(function(q){
        var hit=0,wrong=0,need=0;
        each(q.querySelectorAll('.qz-o'),function(o){
          var ok=o.dataset.ok==='1',i=o.querySelector('input'),m=o.querySelector('.qz-m');i.disabled=true;
          if(ok)need++;
          if(ok&&i.checked){hit++;o.classList.add('good');m.textContent='✓ верно'}
          else if(ok){o.classList.add('miss');m.textContent='верный ответ, не отмечен'}
          else if(i.checked){wrong++;o.classList.add('bad');m.textContent='✕ неверно'}
        });
        var st=hit===need&&!wrong?'ok':hit&&!wrong?'part':'no';
        if(st==='ok')full++;else{if(st==='part')part++;if(!refs.some(function(r){return r[0]===q.dataset.ref}))refs.push([q.dataset.ref,q.dataset.title])}
        q.classList.add(st);q.querySelector('.qz-v').textContent=st==='ok'?'Верно.':st==='part'?'Верно частично.':'Неверно.';
        q.querySelector('.qz-why').hidden=false;
      });
      var pc=Math.round((full+part/2)/qs.length*100),
          t=pc===100?['Всё верно','Вы усвоили статью полностью.']:pc>=80?['Материал усвоен','Остались мелочи, их видно в ответах ниже.']:pc>=50?['Основное понятно, но есть пробелы','Вернитесь к разделам из списка и пройдите проверку ещё раз.']:['Стоит перечитать статью','Начните с разделов из списка, на них пришлись ошибки.'];
      res.textContent='';
      function add(tag,txt,cls,to){var x=document.createElement(tag);if(txt)x.textContent=txt;if(cls)x.className=cls;(to||res).appendChild(x);return x}
      add('p',pc+'%','qz-pc');var b=add('div','','qz-tx');add('h3',t[0],'',b);
      add('p','Верных ответов: '+full+' из '+qs.length+(part?', ещё '+part+' '+word(part,'верный','верны','верных')+' частично':'')+'. '+t[1],'',b);
      if(refs.length){add('p','Что перечитать:','qz-rt',b);var u=add('ul','','',b);refs.forEach(function(r){var a=add('a',r[1],'',add('li','','',u));a.href='#'+r[0]})}
      var g=add('div','','qz-line');add('i','','',g).style.width=pc+'%';
      res.hidden=false;go.hidden=true;again.hidden=false;n.textContent='';
      res.focus({preventScroll:true});res.scrollIntoView({block:'center'});
    });
    again.addEventListener('click',function(){reset();z.scrollIntoView()});
    reset();
  });
})();
