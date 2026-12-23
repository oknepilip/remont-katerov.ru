/* Проверка кибермеханика: node tools/kiber/test.js — реальные запросы и то, что на них должно открыться.
   Строка test.txt: «запрос|ответ,ответ». Ответ — id из qa.json, корень ветки (wb, inb…), код «Марка:13», «коды:Марка», «детали», «объём», «мотор», «то», «привет», «тема» (просим уточнить), «—» (не знаем). «[wb] запрос» — вопрос внутри раздела, «{Volvo Penta D4} запрос» — с сохранённым мотором. */
const K=require('../../assets/kiber/engine.js'),fs=require('fs'),D=__dirname+'/../../assets/kiber/';
const data=JSON.parse(fs.readFileSync(D+'qa.json')),qa=data.qa.map(x=>({...x,p:x.p||[]})),ix=K.build(qa),by={};qa.forEach(x=>by[x.id]=x);
const show=r=>r.do==='qa'?(by[r.id].st==='gap'?'—':r.id):r.do==='step'?r.id:r.do==='code'?r.b+':'+r.c:r.do==='codes'?'коды:'+r.b:{parts:'детали',spec:'объём',motor:'мотор',service:'то',hi:'привет',topic:'тема',ask:'—'}[r.do];
let bad=0;const L=fs.readFileSync(__dirname+'/test.txt','utf8').split('\n').filter(x=>x&&x[0]!=='#');
for(const r of L){let [q,id]=r.split('|'),at='',motor=null,m;if((m=q.match(/^\[(\w+)\] /))){at=m[1];q=q.slice(m[0].length)}if((m=q.match(/^\{(.+?) ([^ }]+)\} /))){motor={b:m[1],m:m[2]};q=q.slice(m[0].length)}
const x=K.decide(q,{ix,spec:data.specs,codes:data.codes,motor,at}),g=show(x);if(!id.split(',').some(z=>z===g||x.id&&by[x.id]&&by[x.id].go===z)){bad++;const s=K.search(ix,q);console.log('✗',r.split('|')[0],'→',g,'(',s.slice(0,2).map(x=>x.e.id+' '+x.s.toFixed(2)).join(', '),') ждали',id,'|',K.tokens(q).join(' '))}}
console.log(L.length-bad+' из '+L.length);process.exitCode=bad?1:0;
