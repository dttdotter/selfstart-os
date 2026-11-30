(function(){
function rgb(s){var m=s.match(/[\d.]+/g);if(!m)return [0,0,0,0];var n=m.map(Number);
 if(/^color\(srgb/.test(s)){var a=n.length>3?n[3]:1;return [n[0]*255,n[1]*255,n[2]*255,a];}
 if(!/^rgba?\(/.test(s)){var cv=document.createElement('canvas');cv.width=cv.height=1;var c=cv.getContext('2d');c.clearRect(0,0,1,1);c.fillStyle=s;c.fillRect(0,0,1,1);var d=c.getImageData(0,0,1,1).data;return [d[0],d[1],d[2],d[3]/255];}
 return n;}
function lum(c){var a=c.slice(0,3).map(function(v){v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)});return 0.2126*a[0]+0.7152*a[1]+0.0722*a[2];}
function blend(top,under){var a=top[3]===undefined?1:top[3];return [top[0]*a+under[0]*(1-a),top[1]*a+under[1]*(1-a),top[2]*a+under[2]*(1-a),1];}
function bgOf(el){var stack=[];var e=el;while(e&&e.nodeType===1){var cs=getComputedStyle(e);if(cs.backgroundImage&&cs.backgroundImage!=='none'&&!/gradient/.test(cs.backgroundImage))return null;var c=rgb(cs.backgroundColor);if(c.length===3)c.push(1);if(c[3]>0)stack.push(c);if(c[3]>=1)break;e=e.parentElement;}
 var base=[255,255,255,1];var r=stack.length&&stack[stack.length-1][3]>=1?stack.pop():rgb(getComputedStyle(document.body).backgroundColor);if(r.length===3)r.push(1);while(stack.length)r=blend(stack.pop(),r);return r;}
var bad=[],seen=0;
document.querySelectorAll('body *').forEach(function(el){
 if(el.closest('dialog:not([open]),[hidden],.visually-hidden,svg,script,style,template,.paper-only'))return; if(el.checkVisibility&&!el.checkVisibility({checkOpacity:true,checkVisibilityCSS:true}))return;
 var txt=[].filter.call(el.childNodes,function(n){return n.nodeType===3&&n.textContent.trim()}).map(function(n){return n.textContent.trim()}).join(' ');
 if(!txt)return;var r=el.getBoundingClientRect();if(!r.width||!r.height)return;
 var cs=getComputedStyle(el);if(cs.visibility==='hidden'||+cs.opacity===0)return;
 var bg=bgOf(el);if(!bg)return;var fg=rgb(cs.color);if(fg.length===3)fg.push(1);fg=blend(fg,bg);
 var L1=lum(fg),L2=lum(bg),ratio=(Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05);
 var size=parseFloat(cs.fontSize),bold=+cs.fontWeight>=700,large=size>=24||(bold&&size>=18.66);
 seen++;if(ratio<(large?3:4.5))bad.push(ratio.toFixed(2)+' '+(el.className&&el.className.baseVal===undefined?String(el.className).split(' ')[0]:el.tagName)+' "'+txt.slice(0,28)+'"');
});
var uniq={};bad.forEach(function(b){var k=b.split(' ').slice(1).join(' ');uniq[k]=uniq[k]||b});
document.title='AUDIT '+seen+' checked, '+bad.length+' low: '+Object.values(uniq).slice(0,12).join(' | ');
})();
