const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const code = fs.readFileSync(require('node:path').join(__dirname,'../language.js'),'utf8');
function run({browser='en-US',html='en',url='https://pulsastart.es/',saved=null,blocked=false}={}) {
  let redirect, assigned, listener;
  const storage = new Map(saved ? [['pulsastart.language',saved]] : []);
  const selector = {value:'',addEventListener:(_,fn)=>listener=fn};
  const context = { URL, navigator:{language:browser}, localStorage:{getItem:k=>{if(blocked)throw Error();return storage.get(k);},setItem:(k,v)=>{if(blocked)throw Error();storage.set(k,v);}}, document:{documentElement:{lang:html},getElementById:()=>selector,querySelectorAll:()=>[]},location:{href:url,replace:u=>redirect=u,assign:u=>assigned=u}};
  vm.runInNewContext(code,context);
  return {redirect,selector,storage,choose(value){selector.value=value;listener();return assigned;}};
}
assert.equal(run({browser:'es-ES'}).redirect,'https://pulsastart.es/es/?lang=auto');
assert.equal(run({browser:'es-MX'}).redirect,'https://pulsastart.es/es/?lang=auto');
assert.equal(run({browser:'en-GB'}).redirect,undefined);
assert.equal(run({browser:'fr-FR'}).redirect,undefined);
assert.equal(run({browser:'es',saved:'en'}).redirect,undefined);
assert.equal(run({browser:'en',html:'es',url:'https://pulsastart.es/es/tanques/t-34/?a=1#section',saved:'en'}).redirect,'https://pulsastart.es/tanques/t-34/?a=1&lang=en#section');
assert.equal(run({browser:'en',html:'es',saved:'es'}).redirect,undefined);
assert.equal(run({browser:'es',saved:'invalid'}).redirect,'https://pulsastart.es/es/?lang=auto');
assert.equal(run({browser:'es',blocked:true}).redirect,'https://pulsastart.es/es/?lang=auto');
assert.equal(run({browser:'es',url:'https://pulsastart.es/?lang=en',blocked:true}).redirect,undefined);
const manual=run({browser:'en'});
assert.equal(manual.choose('es'),'https://pulsastart.es/es/?lang=es');
assert.equal(manual.storage.get('pulsastart.language'),'es');
assert.equal(manual.choose('auto'),'https://pulsastart.es/?lang=auto');
assert.equal(run({browser:'es',html:'en',url:'https://pulsastart.es/es/missing/'}).redirect,undefined);
console.log('Language detection: 14 assertions passed (regional locales, overrides, storage failure, paths, query/hash preservation and missing-page loop protection).');
