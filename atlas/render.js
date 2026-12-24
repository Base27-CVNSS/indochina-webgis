'use strict';
const Atlas = (() => {
  const {project,unproject,geometry,band,contains}=Geo;
  const colors={auto:'#30658c',manual:'#d66a22',near:'#a5d4e6',mid:'#4190c1',high:'#f2a645',far:'#ba3f32',unknown:'#d2d5d5'};
  const places=[
    ['Hà Nội',105.85,21.03],['Huế',107.586,16.464],['Sài Gòn',106.7,10.775],
    ['Viêng Chăn',102.611,17.97],['Phnom Penh',104.924,11.564],['Luang Prabang',102.135,19.885],
    ['Đà Nẵng',108.21,16.07,6.3],['Đà Lạt',108.443,11.94,6.1],['Hải Phòng',106.68,20.86,6.8],
    ['Nha Trang',109.19,12.24,6.8],['Cần Thơ',105.78,10.04,6.6],['Bến Tre',106.376,10.243,7.3],
    ['Mỹ Tho',106.36,10.36,8.9],['Pakse',105.8,15.12,6.2],['Siem Reap',103.856,13.36,6.2],
    ['Vinh',105.68,18.68,6.4],['Đồng Hới',106.62,17.47,6.8],['Kon Tum',108.01,14.35,6.7],
    ['Hà Giang',104.98,22.82,6.6],['Lạng Sơn',106.76,21.85,7.2],['Cao Bằng',106.25,22.67,7.3],
    ['Quy Nhơn',109.22,13.77,6.9],['Hội An',108.328,15.88,8.3],['Băng Cốc',100.5,13.75,6],
    ['Buôn Ma Thuột',108.04,12.68,7.3],['Điện Biên Phủ',103.014,21.39,7],['Nam Định',106.16,20.42,7.5],
    ['Savannakhet',104.75,16.55,7.2],['Long Xuyên',105.44,10.38,7.6],['Cà Mau',105.15,9.18,7],
    ['Tây Ninh',106.1,11.31,7.6],['Rạch Giá',105.08,10.01,7.6],['Vũng Tàu',107.08,10.35,7.7]
  ];
  const iiif=r=>'https://iiif.maparchive.vn/iiif/'+r.id;
  const getImage=src=>new Promise((ok,fail)=>{const im=new Image();im.onload=()=>ok(im);im.onerror=()=>fail(new Error(src));im.src=src});
  const get=async name=>{const res=await fetch('atlas/data/'+name+'.json');if(!res.ok)throw Error(name);return res.json()};
  const data={},sprites=[],views=[],cache=new Map(),failed=new Map();
  let frame,loading=0,water=[],queue=[],active=0;
  const side=(state,r)=>state.mode==='error'&&state.by==='edge'?(r.edge==='single'?2:1):r.ed;
  const draw=()=>{
    if(!frame)frame=requestAnimationFrame(()=>{
      frame=0;queue=[];
      for(const v of views)if(v.el.clientWidth)v.paint();
      pump();
    });
  };
  function pump(){
    while(queue.length && loading<5){
      const url=queue.shift();
      if(cache.has(url)||failed.get(url)>Date.now())continue;
      cache.set(url,null);loading++;
      getImage(url).then(img=>{
        cache.delete(url);cache.set(url,img);
        if(cache.size>180)for(const [k,v] of cache)if(v){cache.delete(k);break}
      }).catch(()=>{cache.delete(url);failed.set(url,Date.now()+60000);data.offline?.()})
        .finally(()=>{loading--;draw()});
    }
  }
  function request(url){
    const img=cache.get(url);
    if(img){cache.delete(url);cache.set(url,img)}
    else if(img===undefined)queue.push(url);
    return img;
  }
  function thumb(ctx,r,x,y,w,h){
    const i=r.index%64;
    ctx.drawImage(sprites[Math.floor(r.index/64)],i%8*136,Math.floor(i/8)*256,136,256,x,y,w,h);
  }
  function imageFor(r,width,height,crop=false){
    const c=document.createElement('canvas');c.width=width;c.height=height;
    if(crop)thumb(c.getContext('2d'),r,-width*.33,-height*.6,width*1.7,height*2.3);
    else thumb(c.getContext('2d'),r,0,0,width,height);
    return c
  }
  async function initialize(){
    const [rows,base,hill,...images]=await Promise.all([get('sheets'),get('terrain'),getImage('atlas/data/relief.webp'),
      ...Array.from({length:10},(_,i)=>getImage('atlas/data/scans-'+i+'.webp'))]);
    sprites.push(...images);
    rows.forEach((r,i)=>{r.index=i;r.geo=geometry(r);r.band=band(r)});
    Object.values(base).forEach(lines=>lines.forEach((l,i)=>lines[i]=l.map(project)));
    Object.assign(data,{rows,base,hill});
    return rows
  }
  async function loadWater(){if(!water.length)water=(await get('water')).map(l=>l.map(project)); draw()}
  function poly(ctx,points,xy,close=true){
    ctx.beginPath();
    for(const p of points)ctx.lineTo(...xy(p));
    if(close)ctx.closePath();
  }
  function label(ctx,t,x,y,style,color,halo='#fffdf2',w=3){
    ctx.font=style;ctx.strokeStyle=halo;ctx.fillStyle=color;ctx.lineWidth=w;ctx.lineJoin='round';
    if(w)ctx.strokeText(t,x,y);ctx.fillText(t,x,y)
  }
  function ground(ctx,xy,w,h,z){
    ctx.fillStyle='#d6e6e9';ctx.fillRect(0,0,w,h);
    ctx.save();
    const nw=xy(project([91,29])),se=xy(project([120,3]));
    ctx.beginPath();
    for(const land of data.base.land){
      ctx.moveTo(...xy(land[0]));for(const p of land)ctx.lineTo(...xy(p));ctx.closePath()
    }
    ctx.fillStyle='#f3f1e5';ctx.fill('evenodd');ctx.clip('evenodd');
    ctx.globalCompositeOperation='multiply';ctx.globalAlpha=z<8?.32:.22;
    ctx.drawImage(data.hill,...nw,se[0]-nw[0],se[1]-nw[1]);
    ctx.restore();
    ctx.lineWidth=.9;ctx.strokeStyle='#9caea6';
    for(const land of data.base.land){poly(ctx,land,xy);ctx.stroke()}
    ctx.strokeStyle='#8cbbc6';ctx.fillStyle='#b0d1d9';ctx.lineWidth=.85;
    for(const river of data.base.rivers){poly(ctx,river,xy,false);ctx.stroke()}
    for(const lake of data.base.lakes){poly(ctx,lake,xy);ctx.fill();ctx.stroke()}
    ctx.strokeStyle='#435d5833';ctx.lineWidth=.6;
    const interval=z<6.6?2:z<8?1:z<10?.5:z<12?.1:.05;
    const [lo,hi]=unproject(xy.inv([0,0])),[east,south]=unproject(xy.inv([w,h]));
    ctx.font='11px Inter';ctx.fillStyle='#576e709e';
    for(let x=Math.ceil(lo/interval)*interval;x<east;x+=interval){
      const p=xy(project([x,0]))[0];ctx.beginPath();ctx.moveTo(p,0);ctx.lineTo(p,h);ctx.stroke();
      ctx.textAlign='center';if(p>25&&p<w-25)ctx.fillText(+x.toFixed(2)+'°',p,h-7)
    }
    for(let y=Math.ceil(south/interval)*interval;y<hi;y+=interval){
      const p=xy(project([0,y]))[1];ctx.beginPath();ctx.moveTo(0,p);ctx.lineTo(w,p);ctx.stroke();
      ctx.textAlign='left';if(p>80&&p<h-70)ctx.fillText(+y.toFixed(2)+'°',6,p-4)
    }
  }
  function names(ctx,xy,z,w,h){
    ctx.textAlign='center';
    if(z<8.5){
      for(const [name,x,y] of [['THÁI LAN',101.91,15.3],['TRUNG QUỐC',109.8,23.5],['LÀO',102.94,18.8],['CAMPUCHIA',104.63,12.66],['VIỆT NAM',107.05,17.73]]){
        const [u,v]=xy(project([x,y]));
        if(u<45||u>w-45||(u>w-100&&v<200))continue;
        ctx.save();ctx.letterSpacing='1.9px';
        label(ctx,name,u,v,'600 11px Inter','#3c554ae0','#fcfaf3d4',3);ctx.restore()
      }
      const [x,y]=xy(project([110.1,15.26]));ctx.save();ctx.letterSpacing='2px';
      if(x>52&&x<w-52)label(ctx,'Biển Đông',x,y,'italic 15px Georgia','#487b8b','#fff',0);ctx.restore();
    }
    ctx.textAlign='left';
    for(const [t,x,y,min=0] of places){
      if(z<min)continue;
      const [u,v]=xy(project([x,y]));
      if(u<0||u>w||v<0||v>h)continue;
      ctx.font=(min?'500 12':'650 13')+'px Inter';
      const left=u+11+ctx.measureText(t).width>w;ctx.textAlign=left?'right':'left';
      ctx.beginPath();ctx.arc(u,v,3.3,0,2*Math.PI);ctx.fillStyle='#284238';ctx.fill();ctx.lineWidth=1.5;ctx.strokeStyle='white';ctx.stroke();
      label(ctx,t,u+(left?-6:6),v+4,(min?'500 12':'650 13')+'px Inter','#243d38','#fffef1ed',3.25)
    }
  }
  // Each small source rectangle maps to a local tangent parallelogram of the spline.
  // Adjacent patches overlap by a fraction of a display pixel to avoid hairlines.
  function patch(ctx,toScreen,img,r,x,y,dx,dy,preview=false){
    const a=toScreen(x,y),b=toScreen(x+dx,y),c=toScreen(x,y+dy);
    ctx.save();ctx.transform(b[0]-a[0],b[1]-a[1],c[0]-a[0],c[1]-a[1],a[0],a[1]);
    const dw=1+.55/Math.abs(b[0]-a[0]),dh=1+.55/Math.abs(c[1]-a[1]);
    if(preview)thumb(ctx,r,0,0,1,1);
    else if(img.full){
      const src=img.full;
      ctx.drawImage(src,x/r.w*src.width,y/r.h*src.height,dx/r.w*src.width,dy/r.h*src.height,0,0,dw,dh)
    }else ctx.drawImage(img,0,0,dw,dh);
    ctx.restore()
  }
  function scan(ctx,r,geo,xy,w,h,z,scale){
    const p=(x,y)=>xy(geo.world(x,y));
    const px=(geo.box[2]-geo.box[0])*scale;
    patch(ctx,p,null,r,0,0,r.w,r.h,true);
    if(px<120||z<8)return;
    if(z<11.7&&px<690){
      const medium=request(iiif(r)+'/full/'+(px<275?400:800)+',/0/default.jpg');
      if(medium){
        const n=px>300?5:3;
        for(let j=0;j<n;j++)for(let i=0;i<n;i++)patch(ctx,p,{full:medium},r,i*r.w/n,j*r.h/n,r.w/n,r.h/n);
      }
      return
    }
    const step=2**Math.max(0,Math.min(4,Math.floor(Math.log2(r.w*.85/px))));
    const span=step*256;
    for(let y=0;y<r.h;y+=span)for(let x=0;x<r.w;x+=span){
      const dx=Math.min(span,r.w-x),dy=Math.min(span,r.h-y);
      const [u,v]=p(x+dx/2,y+dy/2),margin=span*px/r.w;
      if(u < -margin||u>w+margin||v < -margin||v>h+margin)continue;
      const url=iiif(r)+'/'+[x,y,dx,dy].join(',')+'/'+[Math.ceil(dx/step),Math.ceil(dy/step)].join(',')+'/0/default.jpg';
      const img=request(url);if(img)patch(ctx,p,img,r,x,y,dx,dy)
    }
  }
  function decoration(ctx,xy,w,h,center,z){
    const mpp=156543.033928*Math.cos(center.lat*Math.PI/180)/2**z;
    const max=mpp*Math.min(115,w*.29), factor=10**Math.floor(Math.log10(max));
    const metres=[5,2,1].find(n=>n*factor<=max)*factor;
    const x=21,y=h-29,dx=metres/mpp;
    ctx.save();ctx.textAlign='center';ctx.fillStyle='#fffef4';ctx.strokeStyle='#29423c';
    ctx.lineWidth=1;ctx.fillRect(x,y,dx,4);ctx.strokeRect(x,y,dx,4);ctx.fillStyle='#29423c';ctx.fillRect(x,y,dx/2,4);
    label(ctx,metres>=1000?metres/1000+' km':metres+' m',x+dx/2,y-6,'600 12px Inter','#203c35');
    ctx.restore()
  }
  function createView(id,ed,state,events){
    const el=document.getElementById(id),canvas=document.createElement('canvas');
    const map=L.map(el,{attributionControl:false,zoomControl:false,zoomSnap:0,zoomDelta:.75,minZoom:4,maxZoom:15,
      zoomAnimation:false,fadeAnimation:false,inertia:false,preferCanvas:true,worldCopyJump:false,
      maxBounds:[[3,91],[29,120]],maxBoundsViscosity:.8});
    Object.assign(canvas.style,{position:'absolute',top:0,left:0,zIndex:405});el.append(canvas);
    const ctx=canvas.getContext('2d');
    const view={el,map,ed,paint,visible:[]};views.push(view);
    function paint(){
      if(!map._loaded)return;
      const {x:w,y:h}=map.getSize(),dpr=Math.min(2,devicePixelRatio||1);
      if(!w||!h)return;
      if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){
        canvas.style.width=w+'px';canvas.style.height=h+'px';canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr)
      }
      ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);
      const z=map.getZoom(),scale=256*2**z,center=map.getCenter();
      const [ux,uy]=project([center.lng,center.lat]);
      const xy=([x,y])=>[(x-ux)*scale+w/2,(y-uy)*scale+h/2];
      xy.inv=([x,y])=>[(x-w/2)/scale+ux,(y-h/2)/scale+uy];
      ground(ctx,xy,w,h,z);
      const at=xy.inv([0,0]),end=xy.inv([w,h]);
      const list=state.rows.filter(r=>side(state,r)===ed).map(r=>[r,state.shift?r.geo:(r.original??=geometry(r,true))]).filter(([,g])=>{
        const b=g.box; return b[0]<end[0]&&b[2]>at[0]&&b[1]<end[1]&&b[3]>at[1]
      });
      list.sort(([a],[b])=>state.mode==='error'?(a.error??-1)-(b.error??-1):Number(a.manual)-Number(b.manual)||a.mask.length-b.mask.length);
      view.visible=list;
      ctx.save();ctx.globalAlpha=state.opacity;
      for(const [r,g] of list){
        poly(ctx,g.ring,xy);
        ctx.save();ctx.clip();
        if(state.mode==='scan')scan(ctx,r,g,xy,w,h,z,scale);
        else{
          ctx.fillStyle=colors[r.band];ctx.fill();
          if(r.method==='hand'||r.method==='unsettled'){
            ctx.strokeStyle=r.method==='hand'?'#ffffffc9':'#91979ba8';ctx.lineWidth=1.65;
            const [x1,y1]=xy(g.box),[x2,y2]=xy(g.box.slice(2));ctx.beginPath();
            for(let x=x1-(y2-y1);x<x2;x+=8){ctx.moveTo(x,y2);ctx.lineTo(x+y2-y1,y1)}
            ctx.stroke()
          }
        }
        ctx.restore()
      }
      ctx.restore();
      if(state.grid)for(const [r,g] of list){
        poly(ctx,g.ring,xy);ctx.strokeStyle=state.mode==='error'?'#fffef4':r.manual?colors.manual:'#28597cae';
        ctx.lineWidth=state.mode==='error'?1:r.manual?(z<6?1.75:2.5):(z<6?.75:1.2);ctx.stroke();
      }
      if(state.mode==='error'&&state.opacity>0){
        const used=new Set();
        for(const [r,g] of [...list].reverse()){
          const key=r.g[4].slice(2).join(',');
          if(used.has(key))continue; used.add(key);
          if(!r.direction)continue;
          const [x,y]=xy(g.world(...r.g[4])), [east,north]=r.direction;
          const len=Math.min(18,(g.box[2]-g.box[0])*scale*.37);
          if(len<3)continue;
          ctx.save();ctx.translate(x,y);ctx.rotate(Math.atan2(-north,east));
          ctx.strokeStyle='#331a17';ctx.fillStyle='#331a17';ctx.lineWidth=1.7;
          ctx.beginPath();ctx.moveTo(-len,0);ctx.lineTo(len-3,0);ctx.stroke();
          ctx.beginPath();ctx.moveTo(len,0);ctx.lineTo(len-5,-3);ctx.lineTo(len-5,3);ctx.fill();
          ctx.restore()
        }
      }
      if(state.water){
        ctx.strokeStyle='#d80b94';ctx.lineWidth=z>11?2:1.5;
        for(const line of water){poly(ctx,line,xy,false);ctx.stroke()}
      }
      if(state.labels)names(ctx,xy,z,w,h);
      if(state.labels&&z>=8.7&&z<11.2)for(const [r,g] of list){
        const [x,y]=xy(g.world(...r.g[4]));
        ctx.textAlign='center';
        label(ctx,r.name,x,y+19,'600 12px Inter','#213e35','#fffbeedd',3)
      }
      const sel=state.selected;
      if(sel){
        const g=state.shift?sel.geo:(sel.original??=geometry(sel,true));
        ctx.save();ctx.setLineDash(side(state,sel)===ed?[]:[6,4]);
        poly(ctx,g.ring,xy);ctx.lineWidth=5;ctx.strokeStyle='white';ctx.stroke();
        ctx.lineWidth=2.8;ctx.strokeStyle='#154434';ctx.stroke();
        if(side(state,sel)===ed&&sel.misplaced){
          const box=sel.misplaced.box.map(project);
          ctx.setLineDash([5,4]);poly(ctx,box,xy);ctx.lineWidth=2.8;ctx.strokeStyle='#ae292c';ctx.stroke();
          const [x,y]=xy(box[0]);ctx.textAlign='left';label(ctx,'Ô mục lục',x,y-6,'600 13px Inter','#9a2328')
        }
        ctx.restore()
      }
      if(state.pin){
        const [x,y]=xy(project(state.pin.slice(1,3)));ctx.beginPath();ctx.arc(x,y,7,0,2*Math.PI);ctx.fillStyle='#b54c2b';ctx.fill();ctx.strokeStyle='white';ctx.lineWidth=3;ctx.stroke();
        ctx.textAlign='center';label(ctx,state.pin[0],x,y-14,'650 14px Inter','#82351c')
      }
      decoration(ctx,xy,w,h,center,z);
      if(!state.rows.some(r=>side(state,r)===ed)){
        ctx.textAlign='center';label(ctx,'Không có tờ phù hợp',w/2,h/2,'600 15px Inter','#364c46')
      }
    }
    function hit(ll){
      const xy=project([ll.lng,ll.lat]);
      return view.visible.filter(([,g])=>contains(g.ring,xy)).map(([r])=>r).reverse();
    }
    map.on('movestart',()=>events.hover(null)).on('move',()=>{draw();events.move(view)});
    map.on('click',e=>events.select(hit(e.latlng),view));
    map.on('mousemove',e=>{
      if(e.originalEvent.buttons)return;
      const rows=hit(e.latlng);el.style.cursor=rows.length?'pointer':'grab';
      events.hover(rows[0],e)
    }).on('mouseout',()=>events.hover(null));
    el.addEventListener('pointerdown',()=>active=ed-1);el.addEventListener('mouseenter',()=>active=ed-1);
    return view
  }
  function activeMap(){return (views[active].el.clientWidth?views[active]:views[1-active]).map}
  return {side,draw,initialize,createView,activeMap,loadWater,imageFor,iiif,places,colors,views,data}
})();
