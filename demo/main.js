"use strict";
const {data, subsets, models, probs, predictions} = WINE;
const $ = id => document.getElementById(id);
const names = ["Hàm lượng cồn","Axit malic","Tro","Độ kiềm của tro","Magie","Tổng phenol","Flavonoid","Phenol ngoài nhóm flavonoid","Proanthocyanin","Cường độ màu","Sắc độ","OD280/OD315","Proline"];
const fmt = (v,n=2) => v.toFixed(n).replace(/^-0(?=\.0+$|$)/,"0").replace(".",",");
const pct = v => fmt(100*v)+"%";
const pages = ["Tổng quan","Khám phá dữ liệu","Không gian phân biệt","So sánh mô hình","Lựa chọn chỉ tiêu","Dự đoán","Chi phí phân loại","Ranh giới LDA/QDA","Lachenbruch","Nhập dữ liệu","Báo cáo","Trình chiếu"];
let row=81, page=0, draw=null, exportRows=[];
const classes=[1,2,3];
const argmax = a => a.indexOf(Math.max(...a));
const bars = p => p.map((v,i)=>`Lớp ${i+1} · ${pct(v)}<progress max="1" value="${v}"></progress>`).join("");
function select(id,label,options,chosen){
  return `<label>${label}<select id="${id}">${options.map(([v,s])=>`<option value="${v}" ${chosen==v?"selected":""}>${s}</option>`).join("")}</select></label>`;
}
const pairs = options => options.map(v=>[v,v]);
const field = (id,label,min,max,value,step=1)=>`<label>${label}<input id="${id}" type="number" required min="${min}" max="${max}" step="${step}" value="${value}"></label>`;
function table(headers,rows){
  return '<div class="scroll"><table><thead><tr>'+headers.map(h=>"<th>"+h+"</th>").join("")+"</tr></thead><tbody>"+
    rows.map(r=>"<tr>"+r.map(v=>"<td>"+v+"</td>").join("")+"</tr>").join("")+"</tbody></table></div>";
}
function download(url,name){
  const link=document.createElement("a");
  link.href=url;
  link.download="wine-"+name;
  link.click();
}
function csv(headers,rows){
  exportRows=[headers,...rows];
  return '<button id="csv">Tải CSV</button>';
}
document.addEventListener("click",e=>{
  if(e.target.id==="csv"){
    const content=exportRows.map(r=>r.map(v=>'"'+(custom && typeof v==="string" && /^[=+@-]/.test(v)?"'"+v:String(v)).replaceAll('"','""')+'"').join(",")).join("\r\n");
    const url=URL.createObjectURL(new Blob(["\ufeff",content],{type:"text/csv;charset=utf-8"}));
    download(url,page+".csv");
    setTimeout(()=>URL.revokeObjectURL(url),2000);
  }
  if(e.target.id==="png") download($("plot").toDataURL(),page+".png");
});
const chart = `<div class="legend"><span>● Lớp 1</span><span>◆ Lớp 2</span><span>▲ Lớp 3</span></div>
  <canvas id="plot" role="img" aria-label="Biểu đồ phân tán theo giống nho"></canvas>
  <p class="note" id="hover">Chọn một điểm để xem thông tin.</p><button id="png">Tải PNG</button>`;
function plot(points,axes,chosen,group=0){
  const canvas=$("plot"),ctx=canvas.getContext("2d");
  let hits=[];
  draw=()=>{
    const w=canvas.clientWidth,h=canvas.clientHeight;
    canvas.width=2*w;canvas.height=2*h;ctx.scale(2,2);
    const style=getComputedStyle(document.body);
    const color=v=>style.getPropertyValue("--"+v);
    ctx.fillStyle=color("paper");ctx.fillRect(0,0,w,h);
    ctx.font="13px Figtree, sans-serif";
    const limits=[0,1].map(j=>{
      const v=points.map(p=>p[j]),lo=Math.min(...v),hi=Math.max(...v);
      return [lo,hi-lo];
    });
    const px=t=>58+t*(w-82),py=t=>h-58-t*(h-80);
    ctx.strokeStyle=color("edge");ctx.fillStyle=color("ink");
    for(let j=0;j<=4;j++){
      const t=j/4;
      ctx.beginPath();ctx.moveTo(px(t),py(0));ctx.lineTo(px(t),py(1));
      ctx.moveTo(px(0),py(t));ctx.lineTo(px(1),py(t));ctx.stroke();
      const ticks=limits.map(([a,b])=>fmt(a+b*t,b>100?0:b>8?1:2));
      ctx.textAlign="center";ctx.fillText(ticks[0],px(t),h-36);
      ctx.textAlign="right";ctx.fillText(ticks[1],49,py(t)+4);
    }
    ctx.textAlign="center";ctx.fillText(axes[0],w/2,h-9);
    ctx.save();ctx.translate(12,h/2);ctx.rotate(-Math.PI/2);ctx.fillText(axes[1],0,0);ctx.restore();
    hits=[];
    points.forEach(([a,b],i)=>{
      const g=data[i][0];
      if(group && group!==g)return;
      const x=px((a-limits[0][0])/limits[0][1]),y=py((b-limits[1][0])/limits[1][1]);
      hits.push({x,y,i});
      ctx.fillStyle=[color("dot"),"#08a045","#6bbf59"][g-1];
      ctx.beginPath();
      if(g===1)ctx.arc(x,y,5,0,Math.PI*2);
      else if(g===2){ctx.moveTo(x,y-6);ctx.lineTo(x+6,y);ctx.lineTo(x,y+6);ctx.lineTo(x-6,y);}
      else{ctx.moveTo(x,y-6);ctx.lineTo(x+6,y+5);ctx.lineTo(x-6,y+5);}
      ctx.closePath();ctx.fill();ctx.strokeStyle=color("paper");ctx.stroke();
      if(i===row){ctx.strokeStyle=color("ink");ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,11,0,Math.PI*2);ctx.stroke();ctx.lineWidth=1;}
    });
  };
  function inspect(e,click){
    const p=hits.findLast(v=>Math.hypot(v.x-e.offsetX,v.y-e.offsetY)<9);
    if(!p)return;
    $("hover").textContent="Quan sát "+(p.i+1)+" · Lớp "+data[p.i][0]+" · "+points[p.i].map(v=>fmt(v)).join(" / ");
    if(click){row=p.i;chosen();draw();}
  }
  canvas.onpointermove=e=>inspect(e,false);
  canvas.onclick=e=>inspect(e,true);
  draw();
}
function overview(){
  $("work").innerHTML=`<p>Ba giống nho có thể được phân biệt bằng bao nhiêu chỉ tiêu hóa học?</p>
  <div class="stats"><div>Quan sát<b>178</b></div><div>Chỉ tiêu<b>13</b></div><div>QDA · 13 biến<b>99,44%</b></div><div>Bộ ba ít lỗi nhất<b>97,75%</b></div></div>
  <div class="split"><div><h2>Phân bố ba giống nho</h2>${chart}</div>
  <div class="panel"><h2>Xem từng quan sát</h2>${field("row","Số thứ tự",1,178,row+1)}<div id="detail"></div></div></div>
  <h2>Khi giảm số chỉ tiêu</h2><p>Hàm lượng cồn, flavonoid và sắc độ cho 174/178 dự đoán đúng. Bộ ba này được chọn sau khi so sánh 286 tổ hợp trên cùng một mẫu. Cần kiểm chứng trên dữ liệu độc lập.</p>
  <button id="see">Xem các tổ hợp</button>`;
  function detail(){
    $("row").value=row+1;
    const p=predictions[row];
    $("detail").innerHTML=`<p>Thực tế <b>lớp ${p.actual}</b> · Dự đoán <b>lớp ${p.qda}</b></p><p><b>Phân loại ${p.actual===p.qda?"đúng":"sai"}</b></p>${bars(probs[13][row])}<small>Xác suất hậu nghiệm khi giữ lại quan sát này để kiểm tra.</small>`;
  }
  $("row").oninput=e=>{if(e.target.validity.valid){row=+e.target.value-1;detail();draw();}};
  $("see").onclick=()=>go(4);
  detail();projection("PCA",detail);
}
function projection(mode,chosen){
  plot(WINE[mode],mode==="PCA"?["PC1 (36,20%)","PC2 (19,21%)"]:["LD1 (72,98%)","LD2 (27,02%)"],chosen);
}
function space(){
  $("work").innerHTML=`<div class="controls">${select("mode","Phép chiếu",pairs(["PCA","Fisher"]))}</div>${chart}<p id="interpret"></p><div id="weights"></div>`;
  function update(){
    projection($("mode").value,()=>{});
    const max=Math.max(...WINE.weights.flat().map(Math.abs));
    $("weights").innerHTML=$("mode").value!=="Fisher"?"":'<h2>Hệ số trên hai trục phân biệt</h2><p>Giá trị ứng với mức tăng một độ lệch chuẩn của từng chỉ tiêu khi giữ các chỉ tiêu khác cố định. Dấu của hệ số phụ thuộc chiều trục.</p>'+
      table(["Chỉ tiêu","LD1","LD2"],WINE.weights.map((r,i)=>[names[i],...r.map(v=>`<span class="coef"><i style="left:${50+Math.min(v,0)*50/max}%;width:${Math.abs(v)*50/max}%"></i></span> ${fmt(v,3)}`)]));
    $("interpret").textContent=$("mode").value==="PCA"?"Hai thành phần chính giải thích 55,41% phương sai. PCA không dùng nhãn lớp.":"Hai hướng Fisher mô tả sự phân tách giữa các lớp. Các ma trận hiệp phương sai khác nhau nên phép chiếu này chỉ dùng để minh họa.";
  }
  $("mode").onchange=update;update();
}
function explore(){
  const opts=names.map((s,i)=>[i,s]);
  $("work").innerHTML=`<div class="controls">${select("x","Trục ngang",opts,6)}${select("y","Trục dọc",opts,12)}${select("group","Giống nho",[[0,"Cả ba lớp"],...classes.map(i=>[i,"Lớp "+i])])}</div>${chart}<div id="list"></div>`;
  function update(){
    const x=+$("x").value,y=+$("y").value,g=+$("group").value;
    const rows=data.flatMap((r,i)=>!g||r[0]===g?[[i+1,...r]]:[]);
    const headers=["Quan sát","Lớp",...names];
    plot(data.map(r=>[r[x+1],r[y+1]]),[names[x],names[y]],()=>{},g);
    $("list").innerHTML="<p>"+rows.length+" quan sát</p>"+table(headers,rows)+csv(headers,rows);
  }
  ["x","y","group"].forEach(k=>$(k).onchange=()=>{if($("x").value===$("y").value)$(k==="x"?"y":"x").value=(+$("x").value+1)%13;update();});
  update();
}
function metrics(labels,cost){
  const cm=classes.map(()=>[0,0,0]);
  labels.forEach((j,i)=>cm[data[i][0]-1][j-1]++);
  const errors=178-cm.reduce((sum,r,i)=>sum+r[i],0);
  const n=cm.map(r=>r.reduce((a,b)=>a+b));
  const rates=cm.map((r,i)=>1-r[i]/n[i]);
  const ecm=cm.reduce((s,r,i)=>s+r.reduce((a,b,j)=>a+b*cost[i][j],0)/n[i],0)/3;
  return {cm,errors,ecm,values:[errors,pct(errors/178),pct(1-errors/178),...rates.map(pct),fmt(ecm,6)]};
}
const equal=[[0,1,1],[1,0,1],[1,1,0]];
const headers=["Quy tắc","Số lỗi","Tỷ lệ sai","Độ chính xác","Sai lớp 1","Sai lớp 2","Sai lớp 3","ECM"];
function compare(){
  const opts=[["qda","QDA"],["lda","LDA"],["majority","Lớp phổ biến nhất"]];
  const results=opts.map(([key,name])=>[name,...metrics(predictions.map(p=>+p[key]),equal).values]);
  $("work").innerHTML="<p>Mỗi lượt giữ lại một quan sát và dùng 177 quan sát còn lại để ước lượng mô hình.</p>"+table(headers,results)+
    '<div class="controls">'+select("model","Ma trận nhầm lẫn",opts)+'</div><div id="result"></div>';
  function update(){
    const key=$("model").value;
    const cm=metrics(predictions.map(p=>+p[key]),equal).cm;
    const wrong=predictions.filter(p=>p.actual!==p[key]).map(p=>[p.row,p.actual,p[key]]);
    const h=["Quan sát","Thực tế","Dự đoán"];
    $("result").innerHTML=table(["Lớp thực tế","Dự đoán 1","Dự đoán 2","Dự đoán 3"],cm.map((r,i)=>[i+1,...r]))+
      "<h2>Quan sát bị phân loại sai</h2>"+table(h,wrong)+csv(h,wrong);
  }
  $("model").onchange=update;update();
}
function selection(){
  $("work").innerHTML=`<p>So sánh 2.379 tổ hợp bằng cách lần lượt giữ lại từng quan sát để kiểm tra.</p><div class="controls">
  ${select("k","Số chỉ tiêu",pairs([1,2,3,4,5]),3)}
  ${select("required","Chỉ tiêu bắt buộc",[[-1,"Không giới hạn"],...names.map((v,i)=>[i,v])])}
  <label><span><input id="pass" type="checkbox"> Chỉ hiện kết quả đạt 95%</span></label></div>
  <div id="result"></div><p class="note">Các tổ hợp được so sánh trên cùng một mẫu. Phương án chọn lại ba biến từng bước trên từng tập huấn luyện đạt 96,07% với flavonoid, cường độ màu và proline.</p>`;
  function update(){
    const all=subsets.filter(r=>r[0].length===+$("k").value);
    const rows=all.filter(([idx,e])=>(+$("required").value<0||idx.includes(+$("required").value))&&(!$("pass").checked||e<=8))
      .map(([idx,e,c])=>[idx.map(i=>names[i]).join(" · "),e,pct(1-e/178),fmt(c,6)]);
    const h=["Tổ hợp","Số lỗi","Độ chính xác","ECM"];
    $("result").innerHTML=rows.length?`<strong>${rows.length}/${all.length} tổ hợp · Cao nhất ${rows[0][2]}</strong>`+table(h,rows)+csv(h,rows):"<p>Không có tổ hợp phù hợp. Hãy thay đổi điều kiện lọc.</p>";
  }
  ["k","required","pass"].forEach(k=>$(k).onchange=update);update();
}
function predict(k,values){
  const model=models[k];
  const scores=model.means.map((m,i)=>{
    const d=m.map((v,j)=>values[j]-v);
    const quad=model.inverse[i].reduce((s,r,l)=>s+d[l]*r.reduce((a,b,j)=>a+b*d[j],0),0);
    return -.5*(quad+model.logdet[i]);
  });
  const exp=scores.map(v=>Math.exp(v-Math.max(...scores)));
  return exp.map(v=>v/exp.reduce((a,b)=>a+b));
}
function prediction(){
  $("work").innerHTML=`<p>Nhập các phép đo của một quan sát mới. Giá trị khởi tạo là trung vị của từng chỉ tiêu.</p>
  <div class="controls">${select("k","Số chỉ tiêu",pairs([3,13]))}<button id="reset">Khôi phục trung vị</button></div>
  <div class="split"><div class="grid" id="inputs"></div><div class="panel" aria-live="polite" id="result"></div></div>
  <p class="note">Mô hình dùng toàn bộ 178 quan sát, tiên nghiệm bằng nhau và chi phí sai đồng đều. Các giá trị nhập chỉ được xử lý trên thiết bị.</p>`;
  function update(){
    const k=$("k").value,idx=models[k].idx;
    if(idx.some(i=>!$("v"+i).validity.valid)){
      $("result").textContent="Hãy nhập đủ các giá trị đo hữu hạn, không âm.";return;
    }
    const v=idx.map(i=>+$("v"+i).value);
    const p=predict(k,v);
    const out=idx.filter((i,j)=>v[j]<Math.min(...data.map(r=>r[i+1]))||v[j]>Math.max(...data.map(r=>r[i+1])));
    $("result").innerHTML=`<h2>${models[k].method} dự đoán lớp ${argmax(p)+1}</h2>`+bars(p)+(out.length?"Ngoài khoảng quan sát của mẫu · "+out.map(i=>names[i]).join(", "):"");
  }
  function reset(){
    $("inputs").innerHTML=models[$("k").value].idx.map(i=>field("v"+i,names[i],0,1e12,Number(WINE.median[i].toFixed(6)),"any")).join("");
    update();
  }
  $("inputs").oninput=update;$("reset").onclick=reset;$("k").onchange=reset;reset();
}
function simulate(k,cost){
  const map=[],bayes=[],changed=[];
  probs[k].forEach((p,i)=>{
    const risk=classes.map(j=>p.reduce((s,v,h)=>s+v*cost[h][j-1],0));
    const a=argmax(p)+1,b=risk.indexOf(Math.min(...risk))+1;
    map.push(a);bayes.push(b);
    if(a!==b)changed.push([i+1,data[i][0],a,b,...risk.map(v=>fmt(v,6))]);
  });
  return {base:metrics(map,cost),choice:metrics(bayes,cost),changed};
}
function costs(){
  $("work").innerHTML=`<p>Hàng là lớp thực tế, cột là lớp dự đoán. Các mức chi phí đều là giả định.</p>
  <div class="controls">${select("k","Số chỉ tiêu",pairs([3,13]))}
  ${select("preset","Kịch bản",[[0,"Đồng đều"],[1,"Nhầm 2 → 1 tốn 5 đơn vị"],[2,"Nhầm 1 → 2 tốn 5 đơn vị"],[3,"Tùy chỉnh"]],1)}</div>
  <div id="matrix"></div><div id="result"></div>`;
  function update(){
    if([...$("matrix").querySelectorAll("input")].some(i=>!i.validity.valid)){
      $("result").textContent="Hãy nhập đủ chi phí từ 0 đến 1.000.000.";return;
    }
    const cost=classes.map(i=>classes.map(j=>i===j?0:+$("c"+i+j).value));
    const {base,choice,changed}=simulate($("k").value,cost);
    const h=["Quan sát","Thực tế","Hậu nghiệm lớn nhất","Bayes","R(1)","R(2)","R(3)"];
    $("result").innerHTML=`<div class="panel"><b>ECM ${fmt(base.ecm,6)} → ${fmt(choice.ecm,6)}</b> · Số lỗi ${base.errors} → ${choice.errors}</div>`+
      table(headers,[["Hậu nghiệm lớn nhất",...base.values],["Chi phí thấp nhất",...choice.values]])+
      `<h2>${changed.length} quan sát đổi quyết định</h2>`+(changed.length?table(h,changed)+csv(h,changed):"")+
      '<p class="note">R(j) là chi phí kỳ vọng khi chọn lớp j. Phương án ba biến chọn lại chỉ tiêu từng bước trên từng tập huấn luyện.</p>';
  }
  function reset(){
    const n=+$("preset").value;
    if(n===3)return;
    const c=equal.map(r=>r.slice());
    if(n===1)c[1][0]=5;
    if(n===2)c[0][1]=5;
    $("matrix").innerHTML=table(["Lớp thực tế","Dự đoán 1","Dự đoán 2","Dự đoán 3"],
      classes.map(i=>[i,...classes.map(j=>i===j?"0":field("c"+i+j,"",0,1e6,c[i-1][j-1],"any").replace("<input",`<input aria-label="Nhầm ${i} thành ${j}"`))]));
    update();
  }
  $("matrix").oninput=()=>{$("preset").value=3;update();};
  $("preset").onchange=reset;$("k").onchange=update;reset();
}
function go(i){
  clearInterval(timer);
  timer=null;draw=null;exportRows=[];
  if(i===11){previousPage=page;slide=0;}
  page=i;
  document.body.classList.toggle("presenting",i===11);
  const items=custom?[0,5,7,8,9,10,11]:pages.map((_,j)=>j);
  document.querySelector("nav").innerHTML=items.map(j=>`<button data-page="${j}" aria-current="${i===j?"page":"false"}">${icon(j)}${pages[j]}</button>`).join("");
  document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>go(+b.dataset.page));
  $("mobile").innerHTML=items.map(j=>`<option value="${j}">${pages[j]}</option>`).join("");
  $("mobile").value=i;
  document.querySelector(".source").hidden=!!custom;
  document.querySelector("footer").hidden=!!custom;
  $("scope").innerHTML=custom?`${esc(custom.title)} · ${custom.x.length} quan sát <button id="restore">Trở về Wine</button>`:"";
  if(custom)$("restore").onclick=()=>{custom=null;go(0);};
  document.querySelector("h1").textContent=i===0&&!custom?"Phân loại giống nho":pages[i];
  [custom?userOverview:overview,explore,space,compare,selection,custom?userPrediction:prediction,costs,boundary,lachenbruch,importData,report,slides][i]();
  window.scrollTo(0,0);
}
$("version").textContent="Wine Discriminant Lab · v"+WINE.version;
document.querySelector("nav").insertAdjacentHTML("afterend",select("mobile","Chọn nội dung",[]));
$("mobile").onchange=()=>go(+$("mobile").value);
$("present").onclick=()=>go(11);
$("report").onclick=()=>go(10);
$("theme").onclick=()=>{
  const dark=document.body.classList.toggle("dark");
  $("theme").textContent=dark?"Giao diện sáng":"Giao diện tối";draw?.();
};
$("screen").hidden=!document.fullscreenEnabled;
$("screen").onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
document.onfullscreenchange=()=>$("screen").textContent=document.fullscreenElement?"Thoát toàn màn hình":"Toàn màn hình";
window.onresize=()=>draw?.();
go(0);
document.fonts.ready.then(()=>draw?.());
