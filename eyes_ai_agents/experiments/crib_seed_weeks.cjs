const fs=require('node:fs'),path=require('node:path');
const {promisify}=require('node:util');
const exec=promisify(require('node:child_process').execFile);
const filename=path.join(__dirname,'crib_seed_loops.cjs');
async function run(){
 const jobs=Array.from({length:14},(_,day)=>exec(process.execPath,[filename,String(day)],{windowsHide:true}));
 const days=(await Promise.all(jobs)).map(r=>JSON.parse(r.stdout));
 console.log(JSON.stringify(days,null,2));
}
run().catch(e=>{console.error(e);process.exitCode=1});
