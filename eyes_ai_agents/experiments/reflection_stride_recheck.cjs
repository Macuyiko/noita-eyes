const fs=require('node:fs'),path=require('node:path');
const {solve}=require('./reflection_stride_domain.cjs');
const {hash,raw,actual}=require('./reflection_stride.cjs');
const out={codeSHA256:hash(fs.readFileSync(__filename)),domainSHA256:hash(fs.readFileSync(path.join(__dirname,'reflection_stride_domain.cjs'))),corpusSHA256:hash(raw),tests:{}};
for(const trim of [0,1]){
 const rs=actual.slice(0,8).map(r=>r.slice(trim)),tests=[];
 for(let s=0;s<83;s++)tests.push(solve(rs,s,300));
 out.tests[trim]=tests;
 console.log(trim,tests.reduce((d,r)=>(d[r.status]=(d[r.status]||0)+1,d),{}));
}
fs.writeFileSync(path.join(__dirname,'reflection_stride_recheck.json'),JSON.stringify(out));
