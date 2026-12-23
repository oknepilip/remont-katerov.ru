/* Проверка поиска кибермеханика: node tools/kiber/test.js — реальные запросы и номер ответа, который должен найтись */
const K=require('../../assets/kiber/engine.js'),fs=require('fs'),D=__dirname+'/../../assets/kiber/';
const qa=JSON.parse(fs.readFileSync(D+'qa.json')).qa.map(x=>({...x,p:x.p||[]})),ix=K.build(qa);let bad=0;const L=fs.readFileSync(__dirname+'/test.txt','utf8').split('\n').filter(x=>x&&x[0]!=='#');
for(const r of L){const [q,id]=r.split('|');const sy=K.sys(q),s=sy?K.sysfind(ix,q,sy):K.search(ix,q).filter(x=>!K.SYS.some(y=>y[0]===x.e.cat)),g=s[0]&&s[0].s>=(sy?.4:K.OK)?s[0].e.id:sy?sy[1]:'—';if(!id.split(',').includes(g)){bad++;console.log('✗',q,'→',g,'(',s.slice(0,2).map(x=>x.e.id+' '+x.s.toFixed(2)).join(', '),') ждали',id,'|',K.tokens(q).join(' '))}}
console.log(L.length-bad+' из '+L.length);process.exitCode=bad?1:0;
