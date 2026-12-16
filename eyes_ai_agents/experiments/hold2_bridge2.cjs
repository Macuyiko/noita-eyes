const fs=require("fs")
let src=fs.readFileSync(__dirname+'/hold2_verify.cjs','utf8')
src=src.split('console.log(hist')[0].replace('let table=',fs.readFileSync(__dirname+'/hold2_bridge2.inc','utf8')+'\nlet table=').replace('all[word]++','all[word]++;assess(pair,i,word,n)')
eval(src+'\nconsole.log(stats);fs.writeFileSync(__dirname+"/hold2_bridge2.json",JSON.stringify({stats,winners}))')

