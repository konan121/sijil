function pickOptions(c){
  if(UI.portalTarget==="noor")return noorCols(c).map(n=>({key:n.t,label:n.t}));
  return [{key:"ca",label:`التقويم المستمر (من ${c.caMax})`},{key:"test",label:`الاختبار النهائي (من ${c.testMax})`}];
}
function setPreset(c,p){
  let keys;
  if(UI.portalTarget==="noor"){const all=noorCols(c).map(n=>n.t);keys=p==="ca"?all.filter(t=>t!=="Semester Test"):p==="test"?["Semester Test"]:all}
  else keys=p==="ca"?["ca"]:p==="test"?["test"]:["ca","test"];
  UI.portalCols={cls:c.id,target:UI.portalTarget,keys};
}
