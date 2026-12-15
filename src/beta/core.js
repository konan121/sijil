function payload(c){
  return UI.portalTarget==="noor"?noorPayload(c):smsPayload(c);
}
const smsName=n=>String(n||"").split(/\s+/).filter(w=>w&&w!=="بن").join(" ");
function smsMax(c,kind){const g=parseInt(toLatinDigits(c.grade),10);if(g>=5&&g<=9)return kind==="ca"?60:40;if(g===10)return kind==="ca"?40:60;return kind==="ca"?c.caMax:c.testMax}
function smsMark(c,s,kind){
  if(!String(s.ar||"").trim())return {why:"لا يوجد اسم عربي في السجل"};
  const st=stuStats(c,s);
  if(kind==="test"){if(s.test==null)return {why:"لا توجد درجة امتحان"};return {v:s.test==="AB"?0:Math.round(s.test),ab:s.test==="AB"?"الامتحان":""}}
  const ks=c.comps.filter(k=>k.max>0),miss=ks.filter(k=>s.m[k.key]==null);
  if(!ks.length||miss.length===ks.length)return {why:"لا توجد درجة"};
  if(miss.length)return {why:"ناقص: "+miss.map(k=>k.label).join("، ")};
  return {v:Math.round(st.ca),ab:ks.filter(k=>s.m[k.key]==="AB").map(k=>k.label).join("، ")};
}
function smsPayload(c){
  const kind=UI.smsKind==="test"?"test":"ca",max=smsMax(c,kind);
  return {t:"gb-bridge3",target:"sms",kind,demo:c.id.startsWith("DEMO")||undefined,cls:c.grade,sem:c.sem,max,gbMax:kind==="ca"?c.caMax:c.testMax,
    cols:[kind==="ca"?"التقويم المستمر":"امتحان نهاية الفصل"],
    rows:c.students.map((s,i)=>{const m=smsMark(c,s,kind);return {n:i+1,name:smsName(s.ar||s.name),v:[m.why?null:m.v],why:m.why,ab:m.ab||undefined}})};
}
function smsSummary(c){
  const p=smsPayload(c),sk=p.rows.filter(r=>r.why),ab=p.rows.filter(r=>r.ab);
  const line=(t,color)=>'<p class="small" style="margin:0'+(color?';color:'+color:'')+'">'+esc(t)+'</p>';
  return line("يُرسل عمود واحد: «"+p.cols[0]+"» من "+p.max+" · جاهزة: "+(p.rows.length-sk.length)+" من "+p.rows.length+".")+
    (p.gbMax!==p.max?line("تنبيه: الحد الأقصى في السجل "+p.gbMax+" ولا يطابق المطلوب "+p.max+"، ولن تتم التعبئة.","#c2362f"):"")+
    line("ملاحظة: غ = صفر."+(ab.length?" أُرسلت بحساب الغياب صفرًا ("+ab.length+"): "+ab.map(r=>r.name+" ("+r.ab+": "+r.v[0]+")").join("؛ "):""),"#8f6d14")+
    (sk.length?line("لن يُرسَل ("+sk.length+"): "+sk.map(r=>r.name+" ("+r.why+")").join("؛ "),"#c2362f"):"");
}

 
function gbBridge(){
  var ID="gb-bridge-ui",old=document.getElementById(ID);if(old){old.remove();return}
  var box=document.createElement("div");box.id=ID;
  box.style.cssText="position:fixed;top:12px;left:12px;z-index:2147483647;width:360px;max-width:92vw;background:#fff;color:#142f2a;border:2px solid #16453c;border-radius:12px;padding:12px;font:13px/1.6 Tahoma,Arial,sans-serif;direction:rtl;box-shadow:0 10px 30px rgba(0,0,0,.25)";
  box.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:15px">جسر الرصد</b><button data-a="x" style="border:0;background:none;font-size:18px;cursor:pointer">×</button></div>'+
    '<textarea data-a="t" placeholder="الصق هنا البيانات المنسوخة من سجل الدرجات" style="width:100%;height:70px;margin:6px 0;font:12px monospace;direction:ltr"></textarea>'+
    '<div style="display:flex;gap:8px;flex-wrap:wrap"><label>تخطَّ صفوفًا في البداية <input data-a="r" type="number" value="0" min="0" style="width:52px"></label><label>تخطَّ خانات في كل صف <input data-a="c" type="number" value="0" min="0" style="width:52px"></label></div>'+
    '<div style="display:flex;gap:8px;margin:8px 0"><button data-a="p" style="flex:1;padding:6px;border:1px solid #16453c;background:#fff;border-radius:8px;cursor:pointer">معاينة</button><button data-a="f" style="flex:1;padding:6px;border:0;background:#16453c;color:#fff;border-radius:8px;cursor:pointer;font-weight:bold">تعبئة</button></div>'+
    '<div data-a="s" style="font-size:12.5px"></div>';
  document.body.appendChild(box);
  if(document.getElementById("gradeEntry"))box.querySelector('[data-a="r"]').parentNode.parentNode.style.display="none";
  function q(a){return box.querySelector('[data-a="'+a+'"]')}
  function docs(){var d=[document];var fr=document.querySelectorAll("iframe,frame");for(var i=0;i<fr.length;i++){try{if(fr[i].contentDocument)d.push(fr[i].contentDocument)}catch(e){}}return d}
  function editable(el){var t=(el.type||"text").toLowerCase();if(["hidden","checkbox","radio","button","submit","image","reset","file"].indexOf(t)>=0)return false;if(el.disabled||el.readOnly)return false;if(box.contains(el))return false;var r=el.getBoundingClientRect();return r.width>0&&r.height>0}
  function rows(){var out=[];docs().forEach(function(d){var trs=d.querySelectorAll("tr");for(var i=0;i<trs.length;i++){var tr=trs[i];if(tr.querySelector("tr"))continue;var ins=[].slice.call(tr.querySelectorAll("input,textarea")).filter(editable);if(ins.length)out.push({tr:tr,ins:ins})}});return out}
  function data(){try{var d=JSON.parse(q("t").value);if(!d||(d.t!=="gb-bridge"&&d.t!=="gb-bridge3"))throw 0;return d}catch(e){q("s").textContent="الصق أولًا البيانات المنسوخة من سجل الدرجات.";return null}}
  function setVal(el,v){var proto=el.tagName==="TEXTAREA"?HTMLTextAreaElement.prototype:HTMLInputElement.prototype;Object.getOwnPropertyDescriptor(proto,"value").set.call(el,String(v));["input","change","keyup","blur"].forEach(function(n){el.dispatchEvent(new Event(n,{bubbles:true}))})}
  function line(t,color){var p=document.createElement("div");p.textContent=t;if(color)p.style.color=color;q("s").appendChild(p)}
  function tok(n){return String(n||"").toLowerCase().replace(/-/g," ").split(/\s+/).map(function(x){return x.replace(/[^a-z]/g,"")}).filter(function(x){return x&&x!=="al"}).map(function(x){return x.replace(/^al(?=[a-z]{3,})/,"")})}
  function score(a,b){var s=0;a.forEach(function(x){if(b.indexOf(x)>=0)s++});if(a[0]===b[0]&&a[a.length-1]===b[b.length-1])s+=10;return s}
  function shared(a,b){var pool=b.slice(),n=0;a.forEach(function(x){var i=pool.indexOf(x);if(i>=0){n++;pool.splice(i,1)}});return n}
  function getJ(u){return fetch(u,{credentials:"include",headers:{"X-Requested-With":"XMLHttpRequest","Accept":"application/json"}}).then(function(r){return r.json()})}
  function noor(d,fill){
    var ge=document.getElementById("gradeEntry"),tbl=ge&&ge.querySelector("table");
    if(!tbl){line("لم يظهر جدول الدرجات بعد. انتظر تحميل الصفحة ثم أعد المحاولة.","#c2362f");return}
    var heads=[].map.call(tbl.querySelectorAll("thead th"),function(th){return (th.innerText||"").split(/Max/i)[0].replace(/\s+/g," ").trim().toLowerCase()});
    if(d.demo){line("هذه بيانات تجريبية بأسماء وهمية، لن تتطابق مع طلاب نور. استورد ملف السجل الحقيقي من حساب المنسّق.","#c2362f");return}
    var vals=d.rows.reduce(function(a,p){return a+Object.keys(p.v).length},0);
    if(!vals){line("البيانات المنسوخة لا تحتوي أي درجة. أدخل الدرجات في التطبيق أولًا. ملاحظة: Short Test 1 يحتاج بندي CLT1 (L وR) معًا، وShort Test 2 يحتاج بندي CLT2.","#c2362f");return}
    line("جارٍ قراءة قائمة الطلاب من نور…");
    getJ(location.pathname).then(function(j){
      var ls=(j.data&&j.data.lectures)||[];
      return ls.length>1?Promise.all(ls.map(function(l){return getJ(location.pathname+"?lecture_id="+l.id)})):[j];
    }).then(function(list){
      var num={};list.forEach(function(j){(j.data.students||[]).forEach(function(s){var S=s.Student||{},U=s.User||{};num[String(S.number)]=tok(U.name_eng||[S.english_first_name,S.english_father_name,S.english_family_name].join(" "))})});
      var R=[].map.call(tbl.querySelectorAll("tbody tr"),function(tr){var sm=tr.querySelector("small");var k=sm?sm.textContent.trim():"";return {tr:tr,tk:num[k]||[],nm:cellName(tr)}});
      q("s").innerHTML="";var used=[],matched=0,unm=[],amb=[],left=[],part=[],n=0,skipRO=0,missCol={},plan=[];
      d.rows.forEach(function(p){
        var best=-1,bi=-1,tie=false;
        R.forEach(function(r,i){if(used.indexOf(i)>=0||!r.tk.length)return;var sc=score(p.tk,r.tk);if(sc>best){best=sc;bi=i;tie=false}else if(sc===best)tie=true});
        if(bi<0||best<12){unm.push(p.n+". "+p.name);left.push(p);return}
        if(tie){amb.push(p.n+". "+p.name);return}
        used.push(bi);matched++;plan.push([p,R[bi]]);
      });
      
      // second pass, leftovers only (a different family name, or no English name in Noor): the first name must be equal and at least three name parts shared, in English or in Arabic; a single best candidate only; always listed for review
      left.forEach(function(p){var best=0,bi=-1,tie=false;
        R.forEach(function(r,i){if(used.indexOf(i)>=0)return;var sc=0,a=arTok(p.ar),b=arTok(r.nm);
          if(r.tk.length&&p.tk.length&&p.tk[0]===r.tk[0])sc=Math.max(sc,shared(p.tk,r.tk));
          if(a.length&&b.length&&a[0]===b[0])sc=Math.max(sc,shared(a,b));
          if(sc>=3){if(sc>best){best=sc;bi=i;tie=false}else if(sc===best)tie=true}});
        if(bi<0||tie)return;used.push(bi);matched++;plan.push([p,R[bi]]);part.push(p.n+". "+p.name+" ⇄ "+(R[bi].nm||R[bi].tk.join(" ")))});
      unm=left.filter(function(p){return !plan.some(function(z){return z[0]===p})}).map(function(p){return p.n+". "+p.name});
      var okRatio=matched>=Math.ceil(d.rows.length*0.8);
      if(fill&&!okRatio){line("أُوقفت التعبئة: تطابق "+matched+" من "+d.rows.length+" فقط. تأكد أنك في تبويب الصف "+d.cls+".","#c2362f");return}
      plan.forEach(function(x){var p=x[0],r=x[1];r.tr.style.outline="2px solid "+(fill?"#1f8a5b":"#e0a100");
        Object.keys(p.v).forEach(function(col){
          var k=heads.indexOf(col.toLowerCase());if(k<1){missCol[col]=1;return}
          var el=r.tr.children[k]&&r.tr.children[k].querySelector("input");if(!el)return;
          if(el.readOnly){skipRO++;return}
          if(fill){setVal(el,p.v[col]);el.style.background="#fff6c8";n++}
        });
      });
      line("الصف "+d.cls+": تطابق "+matched+" من "+d.rows.length+" طالبًا · صفوف الصفحة: "+R.length,matched===d.rows.length?"#1f8a5b":"#b8681a");
      if(!matched)line("لا تطابق إطلاقًا: تأكد أنك في تبويب الشعبة الصحيحة.","#c2362f");
      if(unm.length)line("لم يُطابَق: "+unm.join("، "),"#c2362f");
      if(part.length)line("تطابق جزئي بالاسم، راجعه قبل الحفظ ("+part.length+"): "+part.join("؛ "),"#b8681a");
      if(amb.length)line("تشابه أسماء، لم يُعبَّأ: "+amb.join("، "),"#c2362f");
      var mc=Object.keys(missCol);if(mc.length)line("أعمدة غير موجودة في الصفحة: "+mc.join("، "),"#c2362f");
      if(skipRO)line("تُركت "+skipRO+" خانة مقفلة (مرتبطة بواجب).","#4b5f59");
      line(fill?("عُبّئت "+n+" خانة. راجعها ثم اضغط «حفظ جميع الدرجات»."):"إن كانت النتيجة صحيحة اضغط «تعبئة».",fill?"#1f8a5b":"#b8681a");
    }).catch(function(){line("تعذّرت قراءة بيانات نور. حدّث الصفحة وحاول مجددًا.","#c2362f")});
  }
  function arTok(n){var t=String(n||"").normalize("NFKC").replace(/[ً-ٰٟـ​-‏‪-‮⁦-⁩﻿]/g,"").replace(/[أإآٱ]/g,"ا").replace(/[ىئی]/g,"ي").replace(/ؤ/g,"و").replace(/ک/g,"ك").replace(/ة/g,"ه").replace(/ء/g,"");
    var a=t.replace(/[^ء-ي]+/g," ").trim().split(" ").filter(function(x){return x&&x!=="بن"&&x!=="ابن"&&x!=="بنت"}),o=[];
    for(var i=0;i<a.length;i++){if((a[i]==="عبد"||a[i]==="ابو"||a[i]==="ال")&&a[i+1]){o.push(a[i]+a[i+1]);i++}else if((a[i]==="الله"||a[i]==="الدين")&&o.length)o[o.length-1]+=a[i];else o.push(a[i])}
    return o.map(function(x){return x.replace(/^ال(?=.{3,})/,"")})}
  function sim(a,b){if(!a.length||!b.length)return 0;var st=b.indexOf(a[0]);if(st<0||st>1)return 0;b=b.slice(st);
    var n=a.length,m=b.length,T=[],i,j;for(i=0;i<=n;i++){T.push([]);for(j=0;j<=m;j++)T[i].push(0)}
    for(i=n-1;i>=0;i--)for(j=m-1;j>=0;j--)T[i][j]=a[i]===b[j]?T[i+1][j+1]+1:Math.max(T[i+1][j],T[i][j+1]);
    var L=T[0][0],li=-1,lj=-1,bad=false;i=0;j=0;
    while(i<n&&j<m){if(a[i]===b[j]){if(i-li>1&&j-lj>1)bad=true;li=i;lj=j;i++;j++}else if(T[i+1][j]>=T[i][j+1])i++;else j++}
    if(li<n-1&&lj<m-1)bad=true;
    if(L<2||(bad&&L<4)||(L<3&&L<Math.min(n,m)))return 0;
    return L*100+(a[n-1]===b[m-1]?10:0)-Math.min(9,Math.abs(n-m))}
  function cellName(tr){var best="",bn=0;[].forEach.call(tr.children,function(td){if(td.querySelector("input,textarea,select"))return;var c=td.cloneNode(true);[].forEach.call(c.querySelectorAll("small,button,script"),function(x){x.remove()});var t=(c.textContent||"").replace(/\s+/g," ").trim(),k=arTok(t).length;if(k>bn){bn=k;best=t}});return bn>=2?best:""}
  function matchNames(people,page){var pr=[];people.forEach(function(p,i){var a=arTok(p.name);page.forEach(function(r,j){var sc=0;r.names.forEach(function(nm){sc=Math.max(sc,sim(a,arTok(nm)))});if(sc>0)pr.push([sc,i,j])})});
    pr.sort(function(x,y){return y[0]-x[0]});var up={},ur={},plan=[],amb={};
    pr.forEach(function(x){var i=x[1],j=x[2];if(up[i]||ur[j])return;
      var tie=pr.filter(function(y){return y[0]===x[0]&&!up[y[1]]&&!ur[y[2]]&&(y[1]===i)!==(y[2]===j)});
      if(tie.length){amb[i]=1;up[i]=1;tie.forEach(function(y){if(y[2]===j){amb[y[1]]=1;up[y[1]]=1;ur[j]=1}});return}
      up[i]=1;ur[j]=1;plan.push([i,j])});
    var unm=[];people.forEach(function(p,i){if(plan.some(function(z){return z[0]===i}))return;var a=arTok(p.name),near="",nc=0;page.forEach(function(r,j){if(ur[j])return;r.names.forEach(function(nm){var c=arTok(nm).filter(function(w){return a.indexOf(w)>=0}).length;if(c>nc){nc=c;near=nm}})});
      unm.push(p.n+". "+p.name+(amb[i]?" (تشابه أسماء، لم يُعبَّأ)":"")+" ← أقرب اسم في الصفحة: "+(near||"لا يوجد"))});
    return {plan:plan,unm:unm}}
  function showUnm(u){if(!u.length)return;line("لم يُطابَق ("+u.length+"):","#c2362f");u.slice(0,8).forEach(function(t){line(t,"#c2362f")});if(u.length>8)line("و"+(u.length-8)+" غيرهم.","#c2362f")}
  function latin(t){return String(t||"").replace(/[٠-٩]/g,function(x){return String(x.charCodeAt(0)-1632)}).replace(/[۰-۹]/g,function(x){return String(x.charCodeAt(0)-1776)})}
  function noBin(t){return String(t||"").replace(/\s+/g," ").trim().split(" ").filter(function(w){return w&&w!=="بن"}).join(" ")}
  function smsRows(){var out=[];docs().forEach(function(d){[].forEach.call(d.querySelectorAll("table.TableInp"),function(tb){
      var ins=[].filter.call(tb.querySelectorAll('input[name$="tbMark"],input[id$="tbMark"]'),editable);
      var first=tb.rows[0];if(!first)return;
      var head=[].map.call(first.cells,function(c){return c.textContent}).join(" ");
      if(head.indexOf("اسم الطالب")<0)return;
      var name=noBin(latin(head).replace(/اسم الطالب/g," ").replace(/[0-9]{6,}/g," ").replace(/[|:()\-–—]/g," "));
      var max=null;if(ins.length===1){var tr=ins[0].closest("tr"),sp=tr&&tr.querySelector('[id$="lblMaxMark"]');if(sp){var v=parseFloat(latin(sp.textContent));if(!isNaN(v))max=v}}
      out.push({tb:tb,ins:ins,name:name,names:name?[name]:[],max:max})})});return out}
  function examOk(d){var sel=null;docs().forEach(function(x){sel=sel||x.querySelector('select[id$="ddlExam"],select[name$="ddlExam"]')});
    if(!sel){line("تنبيه: لم أجد قائمة الامتحان، تأكد بنفسك أنها على «"+d.cols[0]+"».","#8f6d14");return true}
    var op=sel.options[sel.selectedIndex],txt=op?op.textContent.trim():"";
    var kind=/منتصف/.test(txt)?"mid":/مستمر/.test(txt)?"ca":/نهاي/.test(txt)?"test":{"99211":"ca","99210":"test","99209":"mid"}[sel.value];
    if(!kind){line("تنبيه: تعذّر التعرّف على نوع الامتحان المختار «"+txt+"»، تأكد أنه «"+d.cols[0]+"».","#8f6d14");return true}
    if(kind!==d.kind){line("أُوقفت العملية: قائمة الامتحان في البوابة على «"+txt+"» والبيانات المنسوخة «"+d.cols[0]+"». غيّر القائمة أو انسخ من جديد.","#c2362f");return false}
    return true}
  function sms(d,fill){
    var R=smsRows();
    if(!R.length){line("لم أجد جدول رصد الدرجات. افتح صفحة إدخال الدرجات في البوابة التعليمية ثم أعد المحاولة.","#c2362f");return}
    if(d.demo){line("هذه بيانات تجريبية بأسماء وهمية. استورد ملف السجل الحقيقي أولًا.","#c2362f");return}
    if(d.gbMax!==d.max){line("أُوقفت العملية: الحد الأقصى في السجل "+d.gbMax+" والمطلوب للصف "+d.cls+" هو "+d.max+".","#c2362f");return}
    if(!examOk(d))return;
    if(R.some(function(r){return r.ins.length>1})){line("أُوقفت العملية: يوجد أكثر من خانة درجة للطالب الواحد، وشكل الصفحة غير المتوقع.","#c2362f");return}
    var open=R.filter(function(r){return r.ins.length===1});
    if(!open.length){line("لا توجد خانات مفتوحة للإدخال في هذه الصفحة (قد تكون فترة الرصد مغلقة).","#c2362f");return}
    var noMax=open.filter(function(r){return r.max===null}).length;
    if(noMax){line("أُوقفت العملية: تعذّرت قراءة الدرجة العظمى في "+noMax+" صفًا.","#c2362f");return}
    var wrong=open.filter(function(r){return r.max!==d.max})[0];
    if(wrong){line("أُوقفت العملية: الدرجة العظمى في البوابة "+wrong.max+" والمتوقع "+d.max+" لعمود «"+d.cols[0]+"». تأكد من الصف ("+d.cls+") ونوع الامتحان.","#c2362f");return}
    var M=matchNames(d.rows,R),plan=M.plan.map(function(z){return [d.rows[z[0]],R[z[1]]]});
    var need=Math.ceil(Math.min(d.rows.length,R.length)*0.8);
    if(plan.length<need||!plan.length){line((fill?"أُوقفت التعبئة: ":"")+"تطابق "+plan.length+" من "+d.rows.length+" فقط. تأكد من الصف ("+d.cls+").","#c2362f");showUnm(M.unm);return}
    var n=0,ready=0,closed=0,loose=[];
    plan.forEach(function(x){var p=x[0],r=x[1],v=p.v[0],el=r.ins[0];
      if(arTok(p.name).join(" ")!==arTok(r.name).join(" "))loose.push(p.name+" ⇄ "+r.name);
      if(v===null||v===undefined){r.tb.style.outline="2px dashed #c2362f";return}
      if(!el){closed++;return}
      ready++;el.style.outline="3px solid "+(fill?"#1f8a5b":"#e0a100");
      if(fill){Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value").set.call(el,String(v));["input","change","blur"].forEach(function(k){el.dispatchEvent(new Event(k,{bubbles:true}))});el.style.background="#fff6c8";n++}});
    line("«"+d.cols[0]+"» للصف "+d.cls+": تطابق "+plan.length+" من "+d.rows.length+" طالبًا · طلاب الصفحة: "+R.length+" · جاهزة للتعبئة: "+ready,plan.length===d.rows.length?"#1f8a5b":"#8f6d14");
    var ab=d.rows.filter(function(p){return p.ab});
    line("ملاحظة: غ = صفر"+(ab.length?" ("+ab.length+"):":"."),"#8f6d14");
    ab.forEach(function(p){line(p.n+". "+p.name+" ("+p.ab+" · الدرجة "+p.v[0]+")","#8f6d14")});
    var skip=d.rows.filter(function(p){return p.v[0]===null});
    if(skip.length){line("لم تُرسَل، خانتهم لم تُلمس ("+skip.length+"):","#c2362f");skip.forEach(function(p){line(p.n+". "+p.name+" ("+(p.why||"لا توجد درجة")+")","#c2362f")})}
    showUnm(M.unm);
    if(loose.length){line("تطابق مع اختلاف في كتابة الاسم، راجعها ("+loose.length+"):","#575b38");loose.forEach(function(t){line(t,"#575b38")})}
    if(closed)line("خانات مقفلة: "+closed,"#575b38");
    var left=open.filter(function(r){return !plan.some(function(x){return x[1]===r})});
    if(left.length)line("في الصفحة ولم يُطابَق مع السجل ("+left.length+"): "+left.map(function(r){return r.name}).join("، "),"#c2362f");
    line(fill?("عُبّئت "+n+" خانة. راجعها ثم اضغط «حفظ» في البوابة."):"إن كانت النتيجة صحيحة اضغط «تعبئة».",fill?"#1f8a5b":"#8f6d14")}
  function run(fill){var d=data();if(!d)return;q("s").innerHTML="";var onNoor=!!document.getElementById("gradeEntry");
    if(onNoor&&d.target!=="noor"){line("هذه بيانات البوابة التعليمية. في التطبيق اختر «منصة نور» ثم اضغط «نسخ بيانات الصف» من جديد.","#c2362f");return}
    if(onNoor){noor(d,fill);return}
    if(d.target==="noor"){line("هذه بيانات نور: افتح صفحة إدخال الدرجات في نور.","#c2362f");return}
    if(d.t!=="gb-bridge3"){line("هذه بيانات بصيغة قديمة. حدّث السجل وانسخ البيانات من جديد.","#c2362f");return}
    sms(d,fill)}
  q("p").onclick=function(){run(false)};q("f").onclick=function(){run(true)};q("x").onclick=function(){box.remove()};
}

 
