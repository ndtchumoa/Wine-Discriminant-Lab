"use strict";
// Equal priors. All class indexes in this module start at zero.
function statistics(x,y,g){
  const p=x[0].length;
  const groups=Array.from({length:g},()=>({
    n:0, mean:Array(p).fill(0), scatter:Array.from({length:p},()=>Array(p).fill(0))
  }));
  x.forEach((r,i)=>{
    const a=groups[y[i]];
    a.n++;
    r.forEach((v,j)=>a.mean[j]+=v);
  });
  for(const a of groups)a.mean=a.mean.map(v=>v/a.n);
  x.forEach((r,i)=>{
    const a=groups[y[i]],d=r.map((v,j)=>v-a.mean[j]);
    for(let u=0;u<p;u++)for(let v=0;v<p;v++)a.scatter[u][v]+=d[u]*d[v];
  });
  return groups;
}

function excluding(groups,x,k){
  const {n,mean,scatter}=groups[k], d=x.map((v,j)=>v-mean[j]);
  const subset=groups.slice();
  subset[k]={n:n-1,mean:mean.map((m,j)=>m-d[j]/(n-1)),
    scatter:scatter.map((r,i)=>r.map((v,j)=>v-n/(n-1)*d[i]*d[j]))};
  return subset;
}

function factor(cov){
  const L=cov.map(r=>r.map(()=>0));
  let logdet=0;
  for(let i=0;i<L.length;i++){
    for(let j=0;j<=i;j++){
      let v=cov[i][j];
      for(let k=0;k<j;k++)v-=L[i][k]*L[j][k];
      if(i===j){
        if(!Number.isFinite(v)||v<=Math.abs(cov[i][i])*1e-11)
          throw Error("Ma trận hiệp phương sai suy biến. Hãy bỏ biến hằng, biến phụ thuộc tuyến tính hoặc bổ sung quan sát.");
        L[i][i]=Math.sqrt(v);
        logdet+=Math.log(v);
      }else L[i][j]=v/L[j][j];
    }
  }
  return {L,logdet};
}

function fit(groups,method){
  const dof=groups.reduce((s,g)=>s+g.n-1,0);
  const shared=method==="LDA" && factor(groups[0].scatter.map((r,i)=>r.map((_,j)=>
    groups.reduce((s,g)=>s+g.scatter[i][j],0)/dof)));
  return groups.map(g=>({mean:g.mean,...(shared||factor(g.scatter.map(r=>r.map(v=>v/(g.n-1)))))}));
}

function discriminants(model,x){
  return model.map(({mean,L,logdet})=>{
    const u=[];
    let d=logdet;
    for(let i=0;i<x.length;i++){
      let z=x[i]-mean[i];
      for(let j=0;j<i;j++)z-=L[i][j]*u[j];
      u[i]=z/L[i][i];
      d+=u[i]*u[i];
    }
    return -.5*d;
  });
}
function posterior(scores){
  const m=Math.max(...scores),v=scores.map(s=>Math.exp(s-m));
  const total=v.reduce((a,b)=>a+b);
  return v.map(a=>a/total);
}

function evaluateSet(x,y,labels,features,title){
  const stats=statistics(x,y,labels.length);
  const ds={x,y,labels,features,title,stats,models:{},runs:{}};
  for(const method of ["LDA","QDA"]){
    try{
      ds.models[method]=fit(stats,method);
      ds.runs[method]=x.map((r,i)=>{
        const scores=discriminants(fit(excluding(stats,r,y[i]),method),r);
        const guess=scores.indexOf(Math.max(...scores));
        return {guess,p:posterior(scores),wrong:guess!==y[i]};
      });
    }catch(e){throw Error(method+" · "+e.message);}
  }
  return ds;
}

function parseCSV(text,delimiter){
  text=text.replace(/^\uFEFF/,"").replace(/\r\n?/g,"\n");
  const rows=[];
  let record=[],value="",quoted=false,closed=false;
  for(let i=0;i<=text.length;i++){
    const ch=text[i]??"\n";
    if(quoted){
      if(ch!=='"')value+=ch;
      else if(text[i+1]==='"'){value+='"';i++;}
      else {quoted=false;closed=true;}
    }else if(ch===delimiter||ch==="\n"){
      record.push(value.trim());value="";closed=false;
      if(record.length>100)throw Error("Tối đa 100 cột trong tệp.");
      if(ch==="\n"){
        if(record.length>1||record[0])rows.push(record);
        record=[];
        if(rows.length>2001)throw Error("Tối đa 2.000 quan sát.");
      }
    }else if(ch==='"'&&!value&&!closed)quoted=true;
    else if(closed||ch==='"')throw Error("Dấu ngoặc kép trong CSV không hợp lệ.");
    else value+=ch;
  }
  if(quoted)throw Error("Thiếu dấu ngoặc kép đóng.");
  const head=rows.shift();
  if(!head||head.length<3||!rows.length||head.some(v=>!v)||new Set(head).size!==head.length)
    throw Error("Cần hàng tiêu đề có tên cột riêng biệt, một cột lớp và ít nhất hai chỉ tiêu.");
  const bad=rows.findIndex(r=>r.length!==head.length);
  if(bad>=0)throw Error("Sai số cột tại quan sát "+(bad+1)+".");
  return {head,rows,delimiter};
}

function importedSet(parsed,label,indices,title){
  const {head,rows,delimiter}=parsed;
  if(indices.length<2||indices.length>20||indices.includes(label))
    throw Error("Chọn từ 2 đến 20 chỉ tiêu số, không gồm cột lớp.");
  const labels=[...new Set(rows.map(r=>r[label]))];
  if(labels.includes("")||labels.length<2||labels.length>8)
    throw Error("Cần từ 2 đến 8 lớp có nhãn đầy đủ.");
  const y=rows.map(r=>labels.indexOf(r[label]));
  if(labels.some((_,j)=>y.filter(v=>v===j).length<indices.length+2))
    throw Error("Với "+indices.length+" biến, mỗi lớp cần ít nhất "+(indices.length+2)+" quan sát để ước lượng QDA sau khi bỏ một quan sát.");
  const x=rows.map((r,i)=>indices.map(j=>{
    const raw=delimiter===","?r[j]:r[j].replace(",",".");
    const v=Number(raw);
    if(!/^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$/.test(raw)||!Number.isFinite(v)||Math.abs(v)>1e12)
      throw Error("Kiểm tra giá trị số ở quan sát "+(i+1)+", cột "+head[j]+".");
    return v;
  }));
  return evaluateSet(x,y,labels,indices.map(j=>head[j]),title);
}
