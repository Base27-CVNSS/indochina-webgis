/* Thin-plate spline interpolation of the published Allmaps controls.
   Project to normalized Web Mercator only after interpolation in lon/lat. */
(function(scope){
  const rad = Math.PI/180;
  function project([x,y]){return [(x+180)/360,(1-Math.asinh(Math.tan(y*rad))/Math.PI)/2]}
  function unproject([x,y]){return [x*360-180,Math.atan(Math.sinh(Math.PI*(1-2*y)))/rad]}
  function kernel(x,y){
    const d=x*x+y*y;
    return d ? .5*d*Math.log(d) : 0;
  }
  function tps(points){
    const n=points.length, k=n+3;
    const rows=points.map(([x,y,a,b])=>[...points.map(([u,v])=>kernel(x-u,y-v)),1,x,y,a,b]);
    for(let j=n;j<k;j++)rows.push([...rows.slice(0,n).map(p=>p[j]),0,0,0,0,0]);
    for(let i=0;i<k;i++){
      let best=i;
      for(let j=i+1;j<k;j++)if(Math.abs(rows[j][i])>Math.abs(rows[best][i]))best=j;
      [rows[i],rows[best]]=[rows[best],rows[i]];
      const div=rows[i][i];
      if(Math.abs(div)<1e-13)throw new Error('Điểm khống chế suy biến');
      for(let p=i;p<k+2;p++)rows[i][p]/=div;
      for(let j=0;j<k;j++)if(j!==i){
        const scale=rows[j][i];
        for(let p=i;p<k+2;p++)rows[j][p]-=scale*rows[i][p]
      }
    }
    return (x,y)=>{
      let a=rows[n][k]+x*rows[n+1][k]+y*rows[n+2][k];
      let b=rows[n][k+1]+x*rows[n+1][k+1]+y*rows[n+2][k+1];
      for(let i=0;i<n;i++){
        const f=kernel(x-points[i][0],y-points[i][1]);
        a+=f*rows[i][k]; b+=f*rows[i][k+1];
      }
      return [a,b]
    }
  }
  function geometry(r,printed=false){
    const unit=Math.max(r.w,r.h);
    const control=r.g.map(([x,y,u,v])=>{
      // Reverse the published correction only for the optional printed-origin view.
      if(printed){v+=13/110574;u-=505/(111320*Math.cos(v*rad))}
      return [x/unit,y/unit,u,v]
    });
    const warp=tps(control);
    const lonlat=(x,y)=>warp(x/unit,y/unit);
    const world=(x,y)=>project(lonlat(x,y));
    const polygon=[];
    for(let i=0;i<r.mask.length;i++){
      const [x,y]=r.mask[i], [a,b]=r.mask[(i+1)%r.mask.length];
      const steps=Math.ceil(Math.hypot(a-x,b-y)/900);
      for(let t=0;t<steps;t++)polygon.push(lonlat(x+(a-x)*t/steps,y+(b-y)*t/steps))
    }
    const ring=polygon.map(project), xs=ring.map(p=>p[0]),ys=ring.map(p=>p[1]);
    return {lonlat,world,polygon,ring,box:[Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)]}
  }
  function contains(ring,[x,y]){
    let hit=false;
    for(let i=0,j=ring.length-1;i<ring.length;j=i++){
      const [a,b]=ring[i], [c,d]=ring[j];
      if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)hit=!hit
    }
    return hit
  }
  const band=r=>r.error===null?'unknown':r.error<=200?'near':r.error<=400?'mid':r.error<=600?'high':'far';
  const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').replace(/[^a-z0-9]/g,'');
  const api={project,unproject,geometry,contains,band,norm};
  if(typeof module!=='undefined')module.exports=api;else scope.Geo=api;
})(globalThis);
