"""screensaver.py — ambient closing slide renderer.

Background: glitter sparkles (CSS) + shooting stars (Canvas, requestAnimationFrame).
Canvas stars draw a real per-frame trail that builds behind the head and fades out.

Frontmatter: effect: stars (default) | orbs | aurora
"""

import re
from core import md_inline

# ── Shield-globe SVG icon ────────────────────────────────────────────────────

_ICON_SVG = '''<svg class="ss-icon" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M48 8L12 24v20c0 20 14.4 38.8 36 44 21.6-5.2 36-24 36-44V24L48 8z"
        fill="url(#sf)" opacity="0.6"/>
  <path d="M48 8L12 24v20c0 20 14.4 38.8 36 44 21.6-5.2 36-24 36-44V24L48 8z"
        stroke="url(#sg)" stroke-width="2.2" stroke-linejoin="round" fill="none"/>
  <path d="M48 14L18 27v15c0 16.8 12 32.8 30 37 18-4.2 30-20.2 30-37V27L48 14z"
        stroke="url(#sg)" stroke-width="0.9" stroke-linejoin="round" fill="none" opacity="0.35"/>
  <ellipse cx="48" cy="48" rx="16" ry="22" stroke="url(#sg)" stroke-width="1.8" opacity="0.85"/>
  <ellipse cx="48" cy="48" rx="7"  ry="22" stroke="url(#sg)" stroke-width="1.0" opacity="0.55"/>
  <path d="M32 48h32" stroke="url(#sg)" stroke-width="1.4" opacity="0.7"/>
  <path d="M34 38h28" stroke="url(#sg)" stroke-width="1.0" opacity="0.45"/>
  <path d="M34 58h28" stroke="url(#sg)" stroke-width="1.0" opacity="0.45"/>
  <path d="M38 30h20" stroke="url(#sg)" stroke-width="0.8" opacity="0.3"/>
  <path d="M38 66h20" stroke="url(#sg)" stroke-width="0.8" opacity="0.3"/>
  <path d="M48 26v44" stroke="url(#sg)" stroke-width="1.0" opacity="0.55"/>
  <circle cx="48" cy="48" r="3"   fill="url(#sg)" opacity="0.85"/>
  <circle cx="48" cy="48" r="6"   stroke="url(#sg)" stroke-width="0.8" fill="none" opacity="0.4"/>
  <circle cx="48" cy="27" r="1.8" fill="#00BFB3" opacity="0.7"/>
  <circle cx="48" cy="69" r="1.8" fill="#1496FF" opacity="0.7"/>
  <defs>
    <linearGradient id="sg" x1="12" y1="8" x2="84" y2="72">
      <stop offset="0%"   stop-color="#1496FF"/>
      <stop offset="45%"  stop-color="#00BFB3"/>
      <stop offset="100%" stop-color="#73Be28"/>
    </linearGradient>
    <radialGradient id="sf" cx="48" cy="40" r="40" gradientUnits="userSpaceOnUse">
      <stop offset="0%"   stop-color="rgba(20,150,255,0.18)"/>
      <stop offset="60%"  stop-color="rgba(0,191,179,0.06)"/>
      <stop offset="100%" stop-color="transparent"/>
    </radialGradient>
  </defs>
</svg>'''


# ── Stars effect ─────────────────────────────────────────────────────────────

# Inline JS for canvas-based shooting stars.
# - Each star enters from a random edge at a random angle pointing inward.
# - A trail array stores the last N positions. Each frame the trail is drawn
#   as tapered line segments: width and alpha both increase toward the head.
# - The head is a small radial glow.
# - After exiting the viewport the star respawns with a random delay (3-9s),
#   creating natural, sparse intervals between streaks.
_SHOOTING_STAR_JS = r"""(function(){
  var c=document.getElementById('ss-stars');
  if(!c)return;
  var ctx=c.getContext('2d');
  var last=0,stars=[],sparks=[];
  var NS=4,NP=90;

  function resize(){c.width=window.innerWidth;c.height=window.innerHeight;initSparks();}
  window.addEventListener('resize',resize);

  function isOn(){
    var s=c.closest('.slide');
    return s&&s.classList.contains('active');
  }

  // ── Sparkle particles ─────────────────────────────────────────────────────
  var SPARK_COLORS=['255,255,255','200,230,255','160,245,235','210,200,255'];

  function initSparks(){
    sparks=[];
    var W=c.width,H=c.height;
    for(var i=0;i<NP;i++){
      sparks.push({
        x:Math.random()*W, y:Math.random()*H,
        r:0.5+Math.random()*1.6,
        maxA:0.2+Math.random()*0.65,
        phase:Math.random()*Math.PI*2,
        spd:0.4+Math.random()*1.1,
        col:SPARK_COLORS[Math.floor(Math.random()*SPARK_COLORS.length)]
      });
    }
  }

  function drawSparks(t){
    for(var i=0;i<sparks.length;i++){
      var p=sparks[i];
      var a=p.maxA*(0.5+0.5*Math.sin(p.phase+t*p.spd));
      if(a<0.02)continue;
      ctx.beginPath();
      ctx.arc(p.x,p.y,p.r,0,Math.PI*2);
      ctx.fillStyle='rgba('+p.col+','+a.toFixed(3)+')';
      ctx.fill();
    }
  }

  // ── Shooting stars ────────────────────────────────────────────────────────
  function la(life){
    if(life<0.2)return life/0.2;
    if(life<0.65)return 1;
    return 1-(life-0.65)/0.35;
  }

  function spawn(){
    var W=c.width,H=c.height;
    var x=W*0.08+Math.random()*W*0.84;
    var y=H*0.08+Math.random()*H*0.84;
    var angles=[
      Math.PI*0.65,Math.PI*0.70,Math.PI*0.75,Math.PI*0.80,
      Math.PI*1.15,Math.PI*1.20,Math.PI*1.25,Math.PI*1.30
    ];
    var a=angles[Math.floor(Math.random()*angles.length)];
    var spd=260+Math.random()*180;
    return{x:x,y:y,vx:Math.cos(a)*spd,vy:Math.sin(a)*spd,
           trail:[],maxT:12+Math.floor(Math.random()*8),
           sz:1.1+Math.random()*1.2,
           life:0,lifeSpd:0.85+Math.random()*0.3,
           delay:0,active:true};
  }

  function drawStar(s){
    var t=s.trail,n=t.length;
    if(n<2)return;
    var alpha=la(s.life);
    for(var i=1;i<n;i++){
      var f=i/n;
      ctx.beginPath();
      ctx.moveTo(t[i-1].x,t[i-1].y);
      ctx.lineTo(t[i].x,t[i].y);
      ctx.strokeStyle='rgba(215,238,255,'+(f*f*0.78*alpha).toFixed(3)+')';
      ctx.lineWidth=f*s.sz*1.3;
      ctx.lineCap='round';
      ctx.stroke();
    }
    var h=t[n-1],r=s.sz*6;
    var g=ctx.createRadialGradient(h.x,h.y,0,h.x,h.y,r);
    g.addColorStop(0,'rgba(255,255,255,'+(0.95*alpha).toFixed(3)+')');
    g.addColorStop(0.3,'rgba(210,238,255,'+(0.55*alpha).toFixed(3)+')');
    g.addColorStop(1,'rgba(200,230,255,0)');
    ctx.beginPath();ctx.arc(h.x,h.y,r,0,Math.PI*2);
    ctx.fillStyle=g;ctx.fill();
  }

  // ── Init ──────────────────────────────────────────────────────────────────
  for(var i=0;i<NS;i++){
    var s=spawn();s.active=false;s.delay=i*2.8+Math.random()*3;
    stars.push(s);
  }
  resize(); // also calls initSparks

  // ── Loop ──────────────────────────────────────────────────────────────────
  var elapsed=0;
  function tick(ts){
    requestAnimationFrame(tick);
    if(!isOn()){last=ts;return;}
    var dt=Math.min((ts-last)/1000,0.05);
    last=ts;
    elapsed+=dt;
    ctx.clearRect(0,0,c.width,c.height);

    drawSparks(elapsed);

    for(var i=0;i<stars.length;i++){
      var s=stars[i];
      if(!s.active){s.delay-=dt;if(s.delay<=0)s.active=true;continue;}
      s.life+=s.lifeSpd*dt;
      s.x+=s.vx*dt;s.y+=s.vy*dt;
      s.trail.push({x:s.x,y:s.y});
      if(s.trail.length>s.maxT)s.trail.shift();
      if(s.life>=1){
        var ns=spawn();ns.active=false;ns.delay=4+Math.random()*8;
        stars[i]=ns;continue;
      }
      drawStar(s);
    }
  }
  requestAnimationFrame(tick);
})();"""


def _stars_html() -> str:
    canvas = '<canvas class="ss-canvas" id="ss-stars"></canvas>'
    return f'{canvas}<script>{_SHOOTING_STAR_JS}</script>'


# ── Orbs effect ──────────────────────────────────────────────────────────────

_ORBS = [
    (500, -12, -10, 'rgba(20,150,255,0.25)',  32, 0,   160, 100),
    (400,  50,  65, 'rgba(0,191,179,0.22)',    28, 3,  -130,  80),
    (300,   0,  72, 'rgba(180,160,255,0.18)',  36, 7,  -100, 120),
    (450,  60, -15, 'rgba(115,190,40,0.16)',   40, 1,   120, -90),
    (220,  20,  30, 'rgba(20,150,255,0.14)',   24, 5,    80,-110),
    (350, -10,  42, 'rgba(0,191,179,0.18)',    34, 9,   -80, 140),
    (200,  70,  50, 'rgba(180,160,255,0.14)',  30,12,   100,  70),
]

def _orbs_html() -> str:
    html = ""
    for size, top, left, color, dur, delay, dx, dy in _ORBS:
        html += (
            f'<div class="ss-orb" style="'
            f'width:{size}px;height:{size}px;top:{top}%;left:{left}%;'
            f'background:radial-gradient(circle,{color} 0%,transparent 70%);'
            f'animation:ssDrift {dur}s {delay}s ease-in-out infinite alternate;'
            f'--dx:{dx}px;--dy:{dy}px"></div>'
        )
    return html


# ── Aurora effect ─────────────────────────────────────────────────────────────

_BEAMS = [
    ('rgba(20,150,255,0.12)',  18, -10, 28, 0,   120),
    ('rgba(0,191,179,0.10)',   14,  12, 34, 5,   -80),
    ('rgba(115,190,40,0.09)',  20,  35, 42,11,   100),
    ('rgba(180,160,255,0.10)', 12,  58, 30, 3,   -90),
    ('rgba(20,150,255,0.08)',  16,  75, 38, 8,    70),
    ('rgba(0,191,179,0.11)',   22,  90, 26,14,   -60),
]

def _beams_html() -> str:
    html = ""
    for color, width, left, dur, delay, dy in _BEAMS:
        html += (
            f'<div class="ss-beam" style="'
            f'width:{width}%;left:{left}%;'
            f'background:linear-gradient(to bottom,transparent 0%,{color} 40%,{color} 60%,transparent 100%);'
            f'animation:ssBeamDrift {dur}s {delay}s ease-in-out infinite alternate;'
            f'--dy:{dy}px"></div>'
        )
    return html


# ── Renderer ─────────────────────────────────────────────────────────────────

def render_screensaver(meta: dict, body: str) -> str:
    h1 = re.search(r"^# (.+)$", body, re.MULTILINE)
    bq = re.search(r"^> (.+)$", body, re.MULTILINE)

    heading  = h1.group(1) if h1 else meta.get("slide_title", "")
    subtitle = bq.group(1) if bq else meta.get("subtitle", "")

    effect = meta.get("effect", "stars")
    if effect == "aurora":
        bg_html = _beams_html()
    elif effect == "orbs":
        bg_html = _orbs_html()
    else:
        bg_html = _stars_html()

    subtitle_html = f'<p class="ss-subtitle">{md_inline(subtitle)}</p>' if subtitle else ''

    return f'''
<div class="slide slide--screensaver">
  <div class="ss-bg">{bg_html}</div>
  <div class="ss-content">
    {_ICON_SVG}
    <h1 class="ss-heading">{md_inline(heading)}</h1>
    {subtitle_html}
  </div>
</div>'''
