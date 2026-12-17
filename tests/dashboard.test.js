"use strict";
// Dependency-free DOM contract test; not a visual browser test.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict"),path=require("node:path");
const html=fs.readFileSync(path.join(__dirname,"../docs/index.html"),"utf8");
const match=html.match(/<script id="dataset" type="application\/json">([\s\S]*?)<\/script>\s*<script>([\s\S]*?)<\/script>/);
class El {
 constructor(tag){this.tag=tag;this.children=[];this.style={};this.listeners={};this.textContent="";this.value="";this.hidden=false}
 replaceChildren(...c){this.children=c;if(this.tag==="select"&&c.length)this.value=String(c[0].value)}
 append(...c){this.children.push(...c)}
 setAttribute(k,v){this[k]=v}
 addEventListener(k,fn){this.listeners[k]=fn}
}
const elements={};
for(const m of html.matchAll(/<([\w-]+)[^>]*\bid="([^"]+)"/g))elements[m[2]]=new El(m[1]);
elements.dataset.textContent=match[1];
vm.runInNewContext(match[2],{document:{getElementById:id=>elements[id],createElement:tag=>new El(tag)},Intl,Date,Number,Math});
const cell=(id,value)=>assert.equal(elements[id].textContent,value);
cell("requests","20,291");cell("active","36");cell("mixedMedian","1 min");cell("otherMedian","7.83 days");cell("dupGap","5,342");
for(const [month,requests,candidates] of [["2026-01","5,681","8"],["2026-02","5,926","12"],["2026-03","8,684","16"]]){
 elements.period.value=month;elements.period.listeners.change();
 cell("requests",requests);cell("active",candidates);assert.equal(elements.monthRows.children.length,3);
}
elements.period.value="all";elements.period.listeners.change();cell("requests","20,291");
assert.equal(elements.gaps.children.length,3);assert.equal(elements.timingBars.children.length,2);
console.log("Dashboard aggregate and three month filters passed (DOM contract test).");
