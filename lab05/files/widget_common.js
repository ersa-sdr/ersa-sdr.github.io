(function(){
function erfc(x){var z=Math.abs(x),t=1/(1+0.5*z),r=t*Math.exp(-z*z-1.26551223+t*(1.00002368+t*(0.37409196+t*(0.09678418+t*(-0.18628806+t*(0.27886807+t*(-1.13520398+t*(1.48851587+t*(-0.82215223+t*0.17087277)))))))));return x>=0?r:2-r}
function Q(x){return 0.5*erfc(x/Math.SQRT2)}
function randn(){var u=1-Math.random(),v=Math.random();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v)}
window.ERSAW={Q:Q,randn:randn,
plotBER:function(cv,curves,x){var c=cv.getContext('2d'),W=cv.width,H=cv.height,L=46,B=30,T=10,R=10;c.clearRect(0,0,W,H);c.fillStyle='#fff';c.fillRect(0,0,W,H);
 var xmin=0,xmax=14,ymin=-7,ymax=0,X=function(d){return L+(d-xmin)/(xmax-xmin)*(W-L-R)},Y=function(p){var l=Math.log10(Math.max(p,1e-9));return T+(ymax-l)/(ymax-ymin)*(H-T-B)};
 c.strokeStyle='#ddd';c.fillStyle='#444';c.font='11px sans-serif';c.lineWidth=1;
 for(var e=ymin;e<=ymax;e++){c.beginPath();c.moveTo(L,Y(Math.pow(10,e)));c.lineTo(W-R,Y(Math.pow(10,e)));c.stroke();c.fillText('1e'+e,4,Y(Math.pow(10,e))+4)}
 for(var d=0;d<=14;d+=2){c.beginPath();c.moveTo(X(d),T);c.lineTo(X(d),H-B);c.stroke();c.fillText(d,X(d)-4,H-B+14)}
 c.fillText('Eb/N0 (dB)',W/2-30,H-4);
 curves.forEach(function(cu){c.strokeStyle=cu.col;c.lineWidth=2;c.setLineDash(cu.dash||[]);c.beginPath();for(var d=0;d<=14.001;d+=0.1){var p=cu.f(Math.pow(10,d/10));if(d==0)c.moveTo(X(d),Y(p));else c.lineTo(X(d),Y(p))}c.stroke();c.setLineDash([]);
  var p=cu.f(Math.pow(10,x/10));c.fillStyle=cu.col;c.beginPath();c.arc(X(x),Y(p),4,0,7);c.fill()});
 c.strokeStyle='#999';c.setLineDash([4,3]);c.beginPath();c.moveTo(X(x),T);c.lineTo(X(x),H-B);c.stroke();c.setLineDash([]);
 var ly=T+12;curves.forEach(function(cu){c.fillStyle=cu.col;c.fillRect(W-R-150,ly-8,12,3);c.fillStyle='#333';c.fillText(cu.name,W-R-132,ly-3);ly+=14})},
plotConst:function(cv,pts,ideal){var c=cv.getContext('2d'),W=cv.width,H=cv.height,s=W/5;c.fillStyle='#fff';c.fillRect(0,0,W,H);c.strokeStyle='#ccc';c.beginPath();c.moveTo(0,H/2);c.lineTo(W,H/2);c.moveTo(W/2,0);c.lineTo(W/2,H);c.stroke();
 c.fillStyle='rgba(15,128,128,.35)';pts.forEach(function(p){c.fillRect(W/2+p[0]*s-1,H/2-p[1]*s-1,2.2,2.2)});
 c.fillStyle='#c0392b';ideal.forEach(function(p){c.beginPath();c.arc(W/2+p[0]*s,H/2-p[1]*s,4,0,7);c.fill()});c.fillStyle='#555';c.font='11px sans-serif';c.fillText('I',W-10,H/2-4);c.fillText('Q',W/2+4,10)}};
})();
