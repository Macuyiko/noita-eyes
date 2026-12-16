const fs=require("fs")
let src=fs.readFileSync(__dirname+'/hold2_verify.cjs','utf8')
let fn1=fs.readFileSync(__dirname+'/hold2_bridge.inc','utf8').split('function assess')[0]
let fn2=fs.readFileSync(__dirname+'/hold2_bridge2.inc','utf8')
fn2=fn2.slice(fn2.indexOf('function assess')).replace('const opts=[]','const orig=H.slice();let r=check(pair,n,41,false,2500);H.set(orig);if(!r){stats.rejected=(stats.rejected||0)+1;return};const opts=[]').replace('best=83','best=42').replace("best==83?'impossible'","best==42?'above41'")
src=src.split('console.log(hist')[0].replace('let table=',fn1+fn2+'\nlet table=').replace('all[word]++','all[word]++;assess(pair,i,word,n)')
eval(src+'\nconsole.log(stats);fs.writeFileSync(__dirname+"/hold2_bridge3.json",JSON.stringify({stats,winners}))')
