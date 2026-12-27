(function(root){
  function compare(data,source,target,min=.8) {
    let total=0,covered=0,deficit=0,missing=0,gaps=[];
    data.features.forEach((f,i)=>{
      const [ti,tl]=target[2][i], [si,sl]=source[2][i];
      if(ti===null||tl===null||tl<=0)return;
      const w=ti/5; total+=w*tl;
      if(si===null||sl===null){missing++;return;}
      covered+=w*tl;const short=Math.max(0,tl-sl);deficit+=w*short;
      if(short)gaps.push({feature_id:f[0],name:f[1],category:f[2],source_level:sl,target_level:tl,target_importance:ti,shortfall:short,priority:w*short});
    });
    const coverage=total?covered/total:0;
    gaps.sort((a,b)=>b.priority-a.priority||a.feature_id.localeCompare(b.feature_id));
    return {source:source[0],target:target[0],score:covered&&coverage>=min?100*(1-deficit/covered):null,coverage:100*coverage,missing_target_features:missing,gaps};
  }
  function rank(data,source,query=''){
    return data.roles.filter(r=>r[0]!==source[0]&&r[1].toLowerCase().includes(query.toLowerCase()))
      .map(r=>({code:r[0],title:r[1],...compare(data,source,r)}))
      .filter(r=>r.score!==null).sort((a,b)=>b.score-a.score||b.coverage-a.coverage||a.code.localeCompare(b.code));
  }
  if(typeof module!=='undefined') module.exports={compare,rank}; else root.SkillBridge={compare,rank};
})(globalThis);
