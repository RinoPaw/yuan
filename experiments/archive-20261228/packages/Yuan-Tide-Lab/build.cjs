// Run from this directory with a new destination path. Existing files are preserved.
const fs=require('node:fs'),path=require('node:path');
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8');
let data=read('shell.html');
for(const [key,file] of Object.entries({CSS:'style.css',CORE:'model.js',ART:'ocean.js',UI:'ui.js',RESULTS:'bench.json'})){
 if(!data.includes('/*'+key+'*/'))throw new Error(key);
 data=data.replace('/*'+key+'*/',()=>read(file));
}
fs.writeFileSync(process.argv[2]||'Yuan-Tide-rebuilt.html',data,{flag:'wx'});
