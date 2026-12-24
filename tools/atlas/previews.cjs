// node tools/atlas/previews.cjs <folder of IIIF full/200,/0/default.jpg files, named UUID.jpg>
const sharp = require("sharp"), fs=require("node:fs"), path=require("node:path");
const dir=path.resolve(__dirname,"../../atlas/data");
const rows=JSON.parse(fs.readFileSync(path.join(dir,"sheets.json")));
async function run(){
  for(let start=0; start<rows.length; start+=64){
    let overlays=[];
    for (const [i,row] of rows.slice(start,start+64).entries()){
      const file=path.join(process.argv[2],row.id+".jpg");
      const img=sharp(file), info=await img.metadata();
      if(Math.abs(info.height/info.width-row.h/row.w)>.012)throw new Error("Aspect mismatch: "+row.id);
      const input=await img.resize(136,256,{fit:"fill"}).png().toBuffer();
      overlays.push({input,left:(i%8)*136,top:Math.floor(i/8)*256});
    }
    await sharp({create:{width:136*8,height:256*Math.ceil(overlays.length/8),channels:3,background:"#fff"}})
      .composite(overlays).webp({quality:83,effort:5}).toFile(path.join(dir,"scans-"+start/64+".webp"));
  }
}
run().catch(e=>{console.error(e);process.exitCode=1;});
