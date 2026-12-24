/** Run with node tools/atlas/check.cjs from the repository root. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const Geo=require('../../atlas/geo.js');
const sheets=require('../../atlas/data/sheets.json');
const count=fn=>sheets.filter(fn).length;
assert.equal(sheets.length,579);
assert.equal(new Set(sheets.map(r=>r.id)).size,579);
assert.deepEqual([1,2].map(n=>count(r=>r.ed===n)),[219,360]);
assert.deepEqual(['single','double','odd'].map(k=>count(r=>r.edge===k)),[235,339,5]);
assert.equal(count(r=>r.layout==='open'),195);
assert.equal(count(r=>r.manual),46);
assert.equal(count(r=>r.misplaced),17);
assert.equal(count(r=>r.misplaced&&r.manual),10);
assert.equal(sheets.find(r=>r.name==='Khong (W)'&&r.ed===2).misplaced.km,75);
assert.equal(count(r=>r.check!==null),395);
assert.deepEqual(['auto','hand','unsettled','none'].map(k=>count(r=>r.method===k)),[472,47,37,23]);
assert.deepEqual(['near','mid','high','far','unknown'].map(k=>count(r=>Geo.band(r)===k)),[414,60,12,33,60]);
assert.equal(count(r=>r.error>600&&r.method==='auto'),31);
assert.equal(count(r=>r.error>600&&r.ed===2),33);
const auto=sheets.filter(r=>r.method==='auto').map(r=>r.error).sort((a,b)=>a-b);
assert.equal(Math.round((auto[235]+auto[236])/2),112);
let n=0;
for(const r of sheets){
  const ann=JSON.parse(fs.readFileSync('results/annotations/'+r.id+'.json')).items[0];
  const coords=ann.body.features.map(f=>[...f.properties.resourceCoords,...f.geometry.coordinates]);
  assert.deepEqual(coords,r.g);
  const current=Geo.geometry(r),before=Geo.geometry(r,true);
  assert(Geo.contains(current.ring,Geo.project(r.g[4].slice(2))),r.id);
  for(const [u,v] of current.polygon)assert(u>99&&u<112&&v>8&&v<25,r.id);
  for(const [x,y,u,v] of coords){
    const [a,b]=Geo.unproject(current.world(x,y)),[p,q]=before.lonlat(x,y);
    assert(Math.hypot(a-u,b-v)<1e-8);
    assert(Math.abs((a-p)*111320*Math.cos(q*Math.PI/180)-505)<.001);
    assert(Math.abs((b-q)*110574+13)<.001);
    n++;
  }
  if(r.direction)assert(r.error>600&&Math.hypot(...r.direction)>r.error/2);
}
for(let i=0;i<10;i++){
  const blob=fs.readFileSync('atlas/data/scans-'+i+'.webp');
  assert.equal(blob.toString('ascii',8,12),'WEBP');
  assert.equal((blob.readUInt16LE(26)&16383),8*136);
  assert.equal((blob.readUInt16LE(28)&16383),(i===9?1:8)*256)
}
for(let i=1;i<=8;i++)assert(fs.statSync('atlas/fig/'+i+'.webp').size>10000);
assert.equal(Geo.norm('Đà Nẵng'),'danang');
console.log('OK · 579 tờ · '+n+' điểm khống chế · 10 tập ảnh · 8 hình · ngưỡng và phân nhóm đúng');
