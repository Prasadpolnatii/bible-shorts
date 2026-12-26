import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { montserrat, oswald } from "./fonts";
import score from "./score.json";
import cards from "./captions.json";

const M = score.marks;
const HOOKS = [
  { from: 0, to: M.B-.12, text: "What if your depth finder", big: "SHOWED YOU THIS?" },
  { from: M.B, to: M.C-.12, text: "Depth in fathoms", big: "20" },
  { from: M.C, to: M.D-.12, text: "Moments later  /  fathoms", big: "15" },
  { from: M.D, to: M.E-.12, text: "The bottom is", big: "RISING FAST" },
  { from: M.E, to: M.F-.12, text: "Both readings are in", big: "ACTS 27:28" },
  { from: M.F, to: M.G-.12, text: "A storm swept Paul’s ship", big: "FROM CRETE" },
  { from: M.G, to: M.H-.12, text: "For days", big: "NO SUN. NO STARS." },
  { from: M.H, to: M.H+1.97, text: "Around midnight", big: "NIGHT 14" },
  { from: M.I, to: M.J-.12, text: "They measured the depth", big: "TWICE" },
  { from: M.J, to: M.K-.12, text: "From the stern", big: "FOUR ANCHORS" },
  { from: M.K, to: M.L-.12, text: "They longed for", big: "DAYLIGHT" },
  { from: M.L, to: M.L+1.23, text: "But Paul had already", big: "TOLD THEM" },
  { from: M.M, to: M.N-.12, text: "He said an angel of God", big: "SPOKE TO HIM" },
  { from: M.N, to: M.O-.12, text: "They would lose the ship", big: "BUT NO LIVES" },
  { from: M.O, to: M.P-.12, text: "The ship ran aground", big: "AND BROKE UP" },
  { from: M.P, to: M.P+.91, text: "Some", big: "SWAM" },
  { from: M.Q, to: M.R-.12, text: "Everyone made it ashore", big: "276" },
  { from: M.R, to: M.S-.12, text: "That island was", big: "MALTA" },
  { from: M.S, to: M.T-.12, text: "Like, share and", big: "SUBSCRIBE" },
  { from: M.T, to: score.duration-.16, text: "Now watch", big: "THOSE NUMBERS AGAIN" },
];
const fade = (d:number)=>Math.min(1,Math.max(0,d));
export const Words:React.FC=()=>{
 const frame=useCurrentFrame(), t=frame/useVideoConfig().fps;
 const h=HOOKS.find(a=>a.from<=t&&t<a.to);
 const cap=cards.find(a=>a.from<=t&&t<a.to);
 const dial=h?.big==="15"||h?.big==="20";
 const intro=t<M.D||t>=M.S;
 const from=h?.from??cap?.from??0, to=h?.to??cap?.to??0;
 const on=from===0?1:fade((t-from)*8+.16);
 const opacity=on*fade((to-t)*10);
 const delay=h?.big==="20"?.74:h?.big==="15"?1.05:h?.big==="MALTA"?.76:h?.big==="BUT NO LIVES"?.96:0;
 const reveal=fade((t-from-delay)*7);
 const size=h?Math.min(139,1410/h.big.length):0;
 return <AbsoluteFill style={{fontFamily:montserrat,color:"white",textAlign:"center",fontWeight:750}}>
  <AbsoluteFill style={{background:"linear-gradient(transparent 54%,rgba(0,8,21,.16) 64%,rgba(0,8,21,.74) 81%,rgba(0,6,20,.45))"}}/>
  <div style={{position:"absolute",left:40,right:40,top:dial?182:intro?1270:1244,opacity,
   transform:"translateY("+((1-on)*24)+"px)",textShadow:"0 4px 16px #000,0 1px 38px #021122"}}>
   {h?<div>
    <div style={{fontSize:47,letterSpacing:1.2,fontWeight:680}}>{h.text}</div>
    <div style={{opacity:reveal,transform:"scale("+(0.94+0.06*reveal)+")",fontFamily:oswald,fontWeight:620,fontSize:dial?208:size,lineHeight:1.17,letterSpacing:1,color:"#ffdc83"}}>{h.big}</div>
    <div style={{margin:"23px auto",height:4,width:126*reveal,background:"#ffdc83"}}/>
   </div>:cap?<div style={{margin:"90px auto 0",width:910,fontSize:64,lineHeight:1.15}}>
    {cap.words.map((w,i)=><span key={i} style={{color:w.gold||t>=w.at&&t<(cap.words[i+1]?.at??cap.to)?"#ffdc83":"white"}}>{w.text} </span>)}
   </div>:null}
  </div>
  <div style={{position:"absolute",right:80,bottom:116,fontSize:34,opacity:.81,textShadow:"0 2px 9px #001224"}}>@CalledtoServe</div>
 </AbsoluteFill>;
};
