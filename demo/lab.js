"use strict";
const esc = v=>String(v).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const colors=["#0b6e4f","#32a74d","#93bd3d","#3280ad","#ce743b","#995d99","#996f35","#657484"];
const icons=[
 "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
 "M3 3v18h18 M8 15h.4 M13 12h.4 M18 6h.4 M9 7h.4 M18 16h.4",
 "M12 2 2 7l10 5 10-5z M2 12l10 5 10-5 M2 17l10 5 10-5",
 "M3 20h18 M6 16v-4 M12 16V8 M18 16V3",
 "M3 4h18l-7 8v7l-4 2v-9z",
 "M9 3h6 M10 3v7L4 19q0 2 2 2h12q2 0 2-2l-6-9V3 M7 15h10",
 "M12 3v18 M5 6h14 M5 6l-4 9q4 4 8 0z M19 6l-4 9q4 4 8 0z M8 21h8",
 "M3 3v18h18 M5 17C16 16 8 5 21 4 M6 7h.5 M17 14h.5",
 "M4 10a8 8 0 1 1 2 8 M4 4v6h6 M12 8v5l3 2",
 "M4 15v5h16v-5 M12 16V3 M7 8l5-5 5 5",
 "M5 3h10l4 4v14H5z M14 3v5h5 M9 12h6 M9 16h6",
 "M2 4h20v13H2z M12 17v5 M8 22l4-5 4 5 M10 8l5 2.5-5 2.5z"
];
function icon(i){
  return `<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${icons[i]}"/></svg>`;
}
let wine,custom=null, timer=null,slide=0,slideCount=0,previousPage=0;
function active(){
  if(custom)return custom;
  if(!wine)wine=evaluateSet(data.map(r=>r.slice(1)),data.map(r=>r[0]-1),["Lớp 1","Lớp 2","Lớp 3"],names,"UCI Wine");
  return wine;
}
const choices=(values)=>values.map((v,i)=>[i,esc(v)]);
const methods=["LDA","QDA"];
function counts(ds,m,n=ds.x.length){
  const cm=ds.labels.map(()=>ds.labels.map(()=>0));
  for(let i=0;i<n;i++)cm[ds.y[i]][ds.runs[m][i].guess]++;
  const errors=cm.reduce((s,r,i)=>s-r[i],n);
  const rates=cm.map((r,i)=>1-r[i]/r.reduce((a,b)=>a+b));
  return {cm,errors,rates,accuracy:1-errors/n,ecm:rates.reduce((a,b)=>a+b)/rates.length};
}
function confusion(ds,m,n){
  const {cm}=counts(ds,m,n);
  return table(["Thực tế / Dự đoán",...ds.labels.map(esc)],cm.map((r,i)=>[esc(ds.labels[i]),...r]));
}
function summaryTable(ds){
  return table(["Mô hình","Số lỗi","Tỷ lệ sai","Độ chính xác","ECM"],methods.map(m=>{
    const a=counts(ds,m);
    return [m,a.errors,pct(1-a.accuracy),pct(a.accuracy),fmt(a.ecm,6)];
  }));
}
function legend(ds){
  return '<div class="legend">'+ds.labels.map((s,i)=>`<span><b style="color:${colors[i]}">●</b> ${esc(s)}</span>`).join("")+'</div>';
}
function boundary(){
  const ds=active(), opts=choices(ds.features);
  $("work").innerHTML=`<p>Hai mô hình dùng cùng hai chỉ tiêu và xác suất tiên nghiệm bằng nhau. Chọn một điểm trên hình để so sánh dự đoán.</p>
    <div class="controls">${select("bx","Trục ngang",opts,custom?0:6)}${select("by","Trục dọc",opts,custom?1:9)}</div>
    ${legend(ds)}<div id="maps" class="maps"></div><div id="probe" class="panel" aria-live="polite"></div>
    <p class="note">Màu nền biểu thị lớp dự đoán. Màu điểm là lớp thực tế. Vòng tròn đen đánh dấu lỗi trên tập huấn luyện. Mỗi hình chỉ dùng hai biến và được ước lượng lại trên toàn mẫu.</p>`;
  function refresh(){
    const a=+$("bx").value,b=+$("by").value;
    const xy=ds.x.map(r=>[r[a],r[b]]);
    const groups=statistics(xy,ds.y,ds.labels.length);
    const fits=methods.map(m=>fit(groups,m));
    const bounds=[0,1].map(j=>{
      const values=xy.map(r=>r[j]),lo=Math.min(...values),hi=Math.max(...values);
      return [lo-(hi-lo)*.07,(hi-lo)*1.14];
    });
    const coord=(t,j)=>bounds[j][0]+t*bounds[j][1];
    let probe=[coord(.5,0),coord(.5,1)];
    $("maps").innerHTML=methods.map((m,index)=>{
      const errors=xy.filter((v,i)=>argmax(discriminants(fits[index],v))!==ds.y[i]).length;
      return `<article><h2>${m} <small>${errors}/${xy.length} lỗi · APER ${pct(errors/xy.length)}</small></h2><canvas id="map${index}" tabindex="0" aria-label="${m}. Dùng phím mũi tên để di chuyển điểm."></canvas><button id="save${index}">Tải PNG</button></article>`;
    }).join("");
    const hit=(model,v)=>argmax(discriminants(model,v));
    let layers=[];
    function mark(){
      layers.forEach(({canvas,ctx,base,W,H})=>{
        ctx.drawImage(base,0,0);
        const x=54+(W-76)*(probe[0]-bounds[0][0])/bounds[0][1];
        const y=H-54-(H-70)*(probe[1]-bounds[1][0])/bounds[1][1];
        ctx.beginPath();ctx.moveTo(x-9,y);ctx.lineTo(x+9,y);ctx.moveTo(x,y-9);ctx.lineTo(x,y+9);
        ctx.lineWidth=4;ctx.strokeStyle="white";ctx.stroke();ctx.lineWidth=2;ctx.strokeStyle="#111";ctx.stroke();
      });
      $("probe").innerHTML=`${esc(ds.features[a])} <b>${fmt(probe[0],3)}</b> · ${esc(ds.features[b])} <b>${fmt(probe[1],3)}</b><br>`+fits.map((m,i)=>{
        const p=posterior(discriminants(m,probe)),g=argmax(p);
        return `<b>${methods[i]}</b> chọn ${esc(ds.labels[g])} (${pct(p[g])})`;
      }).join("　·　");
    }
    draw=()=>{
      layers=fits.map((model,i)=>{
        const canvas=$("map"+i),W=canvas.width=canvas.clientWidth,H=canvas.height=canvas.clientHeight;
        const base=document.createElement("canvas");base.width=W;base.height=H;
        const c=base.getContext("2d"),w=W-76,h=H-70;
        const ink=getComputedStyle(document.body).getPropertyValue("--ink");
        c.fillStyle=getComputedStyle(document.body).getPropertyValue("--paper");c.fillRect(0,0,W,H);
        const toXY=(u,v)=>[coord(u/w,0),coord(1-v/h,1)];
        const previous=[];
        for(let v=0;v<h;v+=2){
          let left;
          for(let u=0;u<w;u+=2){
            const g=hit(model,toXY(u,v));
            const edge=(u>0&&left!==g)||(v>0&&previous[u]!==g);
            c.fillStyle=edge?ink:colors[g]+"32";c.fillRect(54+u,16+v,2,2);
            left=previous[u]=g;
          }
        }
        c.fillStyle=ink;c.font="12px Figtree, sans-serif";
        for(let j=0;j<=4;j++){
          c.textAlign="center";c.fillText(fmt(coord(j/4,0),1),54+w*j/4,H-34,42);
          c.textAlign="right";c.fillText(fmt(coord(j/4,1),1),49,20+h*(1-j/4),30);
        }
        c.textAlign="center";c.fillText(ds.features[a],54+w/2,H-9,w);
        c.save();c.translate(13,16+h/2);c.rotate(-Math.PI/2);c.fillText(ds.features[b],0,0,h);c.restore();
        xy.forEach((v,j)=>{
          const x=54+w*(v[0]-bounds[0][0])/bounds[0][1],y=16+h*(1-(v[1]-bounds[1][0])/bounds[1][1]);
          const bad=hit(model,v)!==ds.y[j];
          c.beginPath();c.arc(x,y,bad?5:3.7,0,Math.PI*2);c.fillStyle=colors[ds.y[j]];c.fill();
          c.strokeStyle=bad?"#111":"white";c.lineWidth=bad?2:.7;c.stroke();
        });
        canvas.onclick=e=>{probe=toXY(Math.min(w,Math.max(0,e.offsetX-54)),Math.min(h,Math.max(0,e.offsetY-16)));mark();};
        canvas.onkeydown=e=>{
          const dir={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[e.key];
          if(dir){e.preventDefault();probe=probe.map((v,j)=>Math.min(coord(1,j),Math.max(coord(0,j),v+dir[j]*bounds[j][1]/80)));mark();}
        };
        $("save"+i).onclick=()=>download(canvas.toDataURL(),methods[i]+".png");
        return {canvas,ctx:canvas.getContext("2d"),base,W,H};
      });
      mark();
    };
    draw();
  }
  for(const key of ["bx","by"])$(key).onchange=()=>{
    if($("bx").value===$("by").value)$(key==="bx"?"by":"bx").value=(+$(key).value+1)%opts.length;
    refresh();
  };
  refresh();
}

function lachenbruch(){
  const ds=active(), n=ds.x.length;
  let pos=0,step=0;
  $("work").innerHTML=`<p>Giữ lại lần lượt từng quan sát. Mỗi lượt ước lượng lại mô hình từ ${n-1} quan sát còn lại, với đủ ${ds.features.length} chỉ tiêu.</p>
    <div class="controls">${select("lm","Mô hình",pairs(methods),"QDA")}${field("turn","Lượt kiểm tra",1,n,1)}
    <button id="prev">Lùi một bước</button><button class="active" id="next">Bước tiếp</button><button id="play">Tự chạy</button>
    <button id="miss">Đến lỗi tiếp theo</button><button id="end">Kết quả cuối</button></div>
    <input type="range" id="slider" min="1" max="${n}" value="1" aria-label="Lượt kiểm tra">
    <div id="steps"></div><div id="strip"></div><div id="state"></div>`;
  function stop(){clearInterval(timer);timer=null;$("play").textContent="Tự chạy";}
  function show(){
    const method=$("lm").value, runs=ds.runs[method], actual=ds.y[pos], cur=runs[pos];
    const done=pos+(step===3?1:0);
    const errors=runs.slice(0,done).filter(v=>v.wrong).length;
    $("turn").value=$("slider").value=pos+1;
    $("next").disabled=$("play").disabled=done===n;
    $("prev").disabled=step===0&&pos===0;
    $("miss").disabled=!runs.some(r=>r.wrong);
    $("steps").innerHTML=["Giữ lại","Ước lượng","Dự đoán","Đối chiếu"].map((s,i)=>`<button data-stage="${i}" class="${i===step?"active":""}">${i+1}. ${s}</button>`).join("");
    $("strip").innerHTML=runs.map((v,i)=>`<i title="${i+1}" data-i="${i}" class="${i<done?v.wrong?"bad":"ok":""} ${i===pos?"current":""}"></i>`).join("");
    const train=excluding(ds.stats,ds.x[pos],actual);
    const detail=[
      "Quan sát này được tách khỏi tập huấn luyện. Nhãn được giữ kín đến bước đối chiếu.",
      "Tính lại trung bình từng lớp và "+(method==="LDA"?"ma trận hiệp phương sai gộp.":"ma trận hiệp phương sai riêng của mỗi lớp."),
      "Chọn lớp có xác suất hậu nghiệm lớn nhất với tiên nghiệm bằng nhau.",
      "So sánh dự đoán với nhãn thực tế rồi cập nhật ma trận nhầm lẫn."
    ];
    $("state").innerHTML=`<p>Đã kiểm tra <b>${done}/${n}</b> · ${errors} lỗi · Tỷ lệ sai ${done?pct(errors/done):"—"} · <span class="wrong">Ô màu nâu là lỗi</span></p>
      <div class="split"><div><h2>Quan sát ${pos+1}</h2><p>${detail[step]}</p>
      ${step===1?table(["Lớp","Cỡ mẫu",...ds.features.map(esc)],train.map((g,i)=>[esc(ds.labels[i]),g.n,...g.mean.map(v=>fmt(v,3))])):
      table(["Chỉ tiêu","Giá trị"],ds.features.map((f,j)=>[esc(f),ds.x[pos][j]]))}
      </div><div class="panel">${step>=2?`<h2>Dự đoán · ${esc(ds.labels[cur.guess])}</h2>${probBars(ds,cur.p)}`:""}
      ${step===3?`<p>Thực tế <b>${esc(ds.labels[actual])}</b> · ${cur.wrong?"Sai":"Đúng"}</p>`:""}
      <h2>Ma trận tích lũy</h2>${confusion(ds,method,done)}</div></div>`;
    if(done===n)stop();
  }
  function advance(){if(step<3)step++;else if(pos<n-1){pos++;step=0;}show();}
  function seek(i,s=0){stop();pos=i;step=s;show();}
  $("next").onclick=()=>{stop();advance();};
  $("prev").onclick=()=>step?seek(pos,step-1):seek(pos-1,3);
  $("end").onclick=()=>seek(n-1,3);
  $("lm").onchange=()=>seek(0);
  $("steps").onclick=e=>{if(e.target.dataset.stage)seek(pos,+e.target.dataset.stage);};
  $("strip").onclick=e=>{if(e.target.dataset.i)seek(+e.target.dataset.i,3);};
  $("slider").oninput=e=>seek(+e.target.value-1);
  $("turn").onchange=e=>seek(e.target.validity.valid?+e.target.value-1:pos);
  $("miss").onclick=()=>{
    const next=runsIndex(step===3?pos+1:pos);
    seek(next<0?runsIndex(0):next,3);
  };
  function runsIndex(start){return ds.runs[$("lm").value].findIndex((v,i)=>v.wrong&&i>=start);}
  $("play").onclick=()=>{if(timer)return stop();$("play").textContent="Tạm dừng";timer=setInterval(advance,950);};
  show();
}
function probBars(ds,p){
  return p.map((v,i)=>`${esc(ds.labels[i])} · ${pct(v)}<progress max="1" value="${v}"></progress>`).join("");
}

function importData(){
  $("work").innerHTML=`<p>Chọn CSV có hàng tiêu đề, một cột nhãn lớp và ít nhất hai cột số. Tệp chỉ được đọc trong trình duyệt.</p>
    <div class="panel"><div class="controls"><label>Tệp CSV (UTF-8)<input id="file" type="file" accept=".csv,.txt,text/csv"></label>
    ${select("sep","Dấu phân cách",[["auto","Tự nhận diện"],[",","Dấu phẩy"],[";","Dấu chấm phẩy"],["tab","Tab"]])}
    <button id="sample">Tải CSV mẫu</button></div>
    <small>Tối đa 2 MB, 2.000 quan sát, 2–8 lớp và 2–20 biến. Mỗi lớp cần ít nhất số biến cộng hai quan sát. Bỏ cột ID khi chọn biến. Với dấu phẩy thập phân, dùng dấu chấm phẩy hoặc tab để tách cột.</small></div>
    <p id="msg" role="status"></p><div id="preview"></div>`;
  $("sample").onclick=()=>{
    const url=URL.createObjectURL(new Blob([[["class",...WINE.features].join(","),...data.map(r=>r.join(","))].join("\n")],{type:"text/csv"}));
    download(url,"sample.csv");setTimeout(()=>URL.revokeObjectURL(url),2000);
  };
  async function readFile(){
    const file=$("file").files[0],preview=$("preview"),msg=$("msg");
    preview.replaceChildren();msg.textContent="";
    if(!file)return;
    try{
      if(file.size>2000000)throw Error("Tệp vượt quá 2 MB.");
      const text=new TextDecoder("utf-8",{fatal:true}).decode(await file.arrayBuffer());
      if(!preview.isConnected||file!==$("file").files[0])return;
      const sep=$("sep").value;
      const first=text.split(/\r?\n/,1)[0];
      const delim=sep==="auto"?[",",";","\t"].sort((a,b)=>first.split(b).length-first.split(a).length)[0]:sep==="tab"?"\t":sep;
      const parsed=parseCSV(text,delim),{head,rows}=parsed;
      const guess=head.findIndex(h=>/^(class|label|target|species|nhãn|lớp)$/i.test(h));
      preview.innerHTML=`<h2>${rows.length} quan sát · ${head.length} cột</h2>${table(head.map(esc),rows.slice(0,4).map(r=>r.map(esc)))}
        ${select("label","Nhãn lớp",choices(head),Math.max(0,guess))}
        <h3>Chỉ tiêu dùng để phân loại</h3><div class="grid" id="vars"></div>
        <div class="controls"><button class="active" id="apply">Phân tích dữ liệu</button></div><p id="err" role="alert"></p>`;
      const variables=()=>{
        $("vars").innerHTML=head.map((h,i)=>i===+$("label").value?"":`<label><span><input type="checkbox" value="${i}" ${/^(id|row|stt|index)$/i.test(h)?"":"checked"}> ${esc(h)}</span></label>`).join("");
      };
      $("label").onchange=variables;variables();
      $("apply").onclick=()=>{
        try{
          const idx=[...$("vars").querySelectorAll("input:checked")].map(e=>+e.value);
          custom=importedSet(parsed,+$("label").value,idx,file.name);
          go(0);
        }catch(e){$("err").textContent=e.message;}
      };
    }catch(e){msg.textContent=e instanceof TypeError?"Không đọc được tệp. Hãy lưu CSV bằng UTF-8.":e.message;}
  }
  $("file").onchange=$("sep").onchange=readFile;
}

function userOverview(){
  const ds=active();
  $("work").innerHTML=`<p>${ds.x.length} quan sát · ${ds.features.length} chỉ tiêu · ${ds.labels.length} lớp. Mỗi quan sát được giữ lại một lần để kiểm tra.</p>
  ${summaryTable(ds)}${legend(ds)}
  <div class="controls"><button id="showMaps">Xem ranh giới</button><button id="showSteps">Mô phỏng Lachenbruch</button></div>
  ${table(["Nhãn lớp","Số quan sát",...ds.features.map(f=>"TB · "+esc(f))],ds.stats.map((g,i)=>[esc(ds.labels[i]),g.n,...g.mean.map(v=>fmt(v,3))]))}
  <p class="note">Các số trung bình tính theo lớp trên toàn mẫu. Xác suất tiên nghiệm bằng nhau. Tải lại trang hoặc chọn Trở về Wine để xóa dữ liệu khỏi phiên.</p>`;
  $("showMaps").onclick=()=>go(7);$("showSteps").onclick=()=>go(8);
}
function userPrediction(){
  const ds=active();
  $("work").innerHTML=`<div class="controls">${select("um","Mô hình",pairs(methods))}</div>
   <div class="split"><div class="grid" id="fields">${ds.features.map((f,i)=>field("u"+i,esc(f),-1e12,1e12,
    Number((ds.x.reduce((s,r)=>s+r[i],0)/ds.x.length).toPrecision(8)),"any")).join("")}</div>
   <div class="panel" id="userResult"></div></div><p class="note">Giá trị khởi tạo là trung bình mẫu. Mô hình dùng toàn bộ dữ liệu đã nhập và tiên nghiệm bằng nhau.</p>`;
  function update(){
    const fields=[...$("fields").querySelectorAll("input")];
    if(fields.some(e=>!e.validity.valid)){$("userResult").textContent="Kiểm tra các giá trị đo.";return;}
    const p=posterior(discriminants(ds.models[$("um").value],fields.map(f=>+f.value)));
    $("userResult").innerHTML=`<h2>${esc(ds.labels[argmax(p)])}</h2>${probBars(ds,p)}`;
  }
  $("fields").oninput=$("um").onchange=update;update();
}
function report(){
  const ds=active();
  $("work").innerHTML=`<div class="controls"><button class="active" id="print">In / Lưu PDF</button>
    ${custom?"":'<a href="report.md" download>Báo cáo nghiên cứu (.md)</a>'}</div>
    <article id="paper"><h2>${esc(ds.title)} · ${ds.x.length} quan sát</h2>
    <p>${ds.features.length} chỉ tiêu · ${ds.labels.length} lớp. Mỗi lượt dùng ${ds.x.length-1} quan sát để ước lượng và một quan sát để kiểm tra. Tiên nghiệm đều, chi phí mỗi lỗi bằng 1.</p>
    ${summaryTable(ds)}
    ${methods.map(m=>{
      const stats=counts(ds,m);
      return `<section><h2>${m} · ${stats.errors} lỗi</h2>${confusion(ds,m)}
      <p>Tỷ lệ sai theo lớp · ${ds.labels.map((v,i)=>esc(v)+" "+pct(stats.rates[i])).join(" · ")}</p></section>`;
    }).join("")}
    ${custom?`<p>Chỉ tiêu · ${ds.features.map(esc).join(", ")}</p>`:
    "<h2>Giảm số chỉ tiêu</h2><p>Hàm lượng cồn, flavonoid và sắc độ cho 174/178 dự đoán đúng sau khi khảo sát các tổ hợp. Chọn lại ba biến theo Fisher trong từng lượt cho 171/178.</p><p>Nguồn · UCI Wine, S. Aeberhard và M. Forina, CC BY 4.0.</p>"}
    <p>Đây là đánh giá nội bộ. Cần kiểm chứng trên mẫu độc lập trước khi áp dụng.</p></article>
    ${csv(["Quan sát","Thực tế","LDA","QDA"],ds.y.map((g,i)=>[i+1,ds.labels[g],...methods.map(m=>ds.labels[ds.runs[m][i].guess])]))}`;
  $("print").onclick=()=>window.print();
}
function slides(){
  const ds=active();
  const deck=[
    ["Mẫu nghiên cứu",`<p>${esc(ds.title)} · ${ds.x.length} quan sát và ${ds.features.length} chỉ tiêu</p>${ds.stats.map((g,i)=>`<div>${esc(ds.labels[i])} · ${g.n} quan sát<progress value="${g.n}" max="${ds.x.length}"></progress></div>`).join("")}`],
    ["Đánh giá bằng phương pháp Lachenbruch",`<p>Mỗi lượt giữ lại một quan sát và dùng ${ds.x.length-1} quan sát để ước lượng mô hình. Lặp lại ${ds.x.length} lượt.</p>${summaryTable(ds)}`],
    ...methods.map(m=>[m+" · "+pct(counts(ds,m).accuracy)+" phân loại đúng",confusion(ds,m)+
        "<p>Hàng là lớp thực tế, cột là lớp dự đoán. Tổng số lỗi · "+counts(ds,m).errors+"</p>"]),
    ...custom?[]:[
      ["Giảm từ 13 xuống 3 chỉ tiêu","<p>5 trong 286 tổ hợp ba chỉ tiêu đạt độ chính xác ít nhất 95%. Hàm lượng cồn, flavonoid và sắc độ cho 174/178 dự đoán đúng.</p><p>Chọn lại ba biến theo tiêu chuẩn Fisher trong mỗi lượt cho 171/178 quan sát đúng.</p>"],
      ["Khi mỗi lỗi có chi phí khác nhau","<p>Với ba biến chọn từng bước, tăng chi phí nhầm lớp 2 thành lớp 1 lên 5 làm quyết định Bayes thay đổi ở sáu quan sát.</p><p>Số lỗi tăng từ 7 lên 9, trong khi ECM giảm từ 0,111186 xuống 0,086836.</p>"]],
    ["Phạm vi kết luận","<p>Đánh giá chỉ dựa trên mẫu hiện có. Cần một mẫu độc lập để kiểm tra khả năng phân loại các quan sát mới.</p>"]
  ];
  slideCount=deck.length;
  const [title,body]=deck[slide];
  $("work").innerHTML=`<div id="slide"><small>${esc(ds.title)} · ${slide+1} / ${slideCount}</small><h2>${title}</h2>${body}</div>
  <div class="controls"><button id="back" ${slide?"":"disabled"}>← Trước</button>
  <button id="forward" class="active" ${slide===slideCount-1?"disabled":""}>Tiếp →</button>
  <button id="full">Toàn màn hình</button><button id="leave">Kết thúc</button></div>`;
  $("back").onclick=()=>{slide--;slides();};
  $("forward").onclick=()=>{slide++;slides();};
  $("full").hidden=!document.fullscreenEnabled;
  $("full").onclick=()=>$("screen").click();
  $("leave").onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();go(previousPage);};
}
document.addEventListener("keydown",e=>{
  if(page!==11)return;
  if(e.key==="ArrowRight")$("forward").click();
  if(e.key==="ArrowLeft")$("back").click();
  if(e.key==="Escape")$("leave").click();
});
