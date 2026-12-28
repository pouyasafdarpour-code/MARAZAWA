from pathlib import Path
import json,re
P=Path(__file__).resolve().parent
D=15.2
caps=json.loads((P/'audio-edit.json').read_text(encoding='utf8'))['captions']
country=re.search(r'd="([^"]+)"',(P/'assets/iran-brand.svg').read_text()).group(1)
character=r'''
<svg id="world" viewBox="0 0 720 1280" xmlns="http://www.w3.org/2000/svg" aria-label="Original animated Marazawa creator">
<defs>
 <linearGradient id="skin" x1="0" x2="1" y2=".5"><stop stop-color="#f3c49e"/><stop offset=".65" stop-color="#e8ab85"/><stop offset="1" stop-color="#ca8666"/></linearGradient>
 <linearGradient id="coat" x1="0" x2="1" y2=".4"><stop stop-color="#527c6b"/><stop offset=".55" stop-color="#365e50"/><stop offset="1" stop-color="#24493f"/></linearGradient>
 <linearGradient id="cream" x1="0" x2="1" y2=".4"><stop stop-color="#fff5dd"/><stop offset=".6" stop-color="#eee3c7"/><stop offset="1" stop-color="#d5c9ab"/></linearGradient>
 <linearGradient id="pants" x1="0" x2="1"><stop stop-color="#d9b866"/><stop offset=".6" stop-color="#c09b4e"/><stop offset="1" stop-color="#9c793a"/></linearGradient>
 <linearGradient id="hair" x1="0" x2="1" y2=".8"><stop stop-color="#845943"/><stop offset=".55" stop-color="#563b30"/><stop offset="1" stop-color="#352e29"/></linearGradient>
 <radialGradient id="shadow"><stop stop-color="#334535" stop-opacity=".26"/><stop offset="1" stop-color="#334535" stop-opacity="0"/></radialGradient>
 <radialGradient id="portal"><stop stop-color="#628773"/><stop offset=".68" stop-color="#32594d"/><stop offset="1" stop-color="#213d35"/></radialGradient>
 <linearGradient id="land" x2="1" y2="1"><stop stop-color="#90aa76"/><stop offset=".5" stop-color="#527e65"/><stop offset="1" stop-color="#244e43"/></linearGradient>
 <linearGradient id="gold" x2="1" y2="1"><stop stop-color="#fff0b7"/><stop offset=".55" stop-color="#c5a75f"/><stop offset="1" stop-color="#f2d594"/></linearGradient>
 <filter id="soft"><feGaussianBlur stdDeviation="3"/></filter>
 <clipPath id="avatarClip"><circle cx="155" cy="340" r="70"/></clipPath>
</defs>
<ellipse id="groundShadow" cx="260" cy="1114" rx="115" ry="25" fill="url(#shadow)"/>
<g id="portalGroup"><circle cx="155" cy="340" r="120" fill="url(#portal)" stroke="#c5a75f" stroke-width="6"/><circle cx="155" cy="340" r="110" fill="none" stroke="#f7e8b0" stroke-opacity=".3" stroke-width="2"/></g>
<g id="avatarMark"><circle cx="155" cy="340" r="76" fill="#faf3e2" stroke="#c5a75f" stroke-width="3"/><image href="assets/logo-original.jpg" x="85" y="270" width="140" height="140" clip-path="url(#avatarClip)"/></g>
<g id="char" stroke="#283f36" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round">
 <g id="legL"><path d="M-25 -5 Q-28 25 -27 65 L-25 112 Q0 125 25 112 L27 45 L24 -5Z" fill="url(#pants)"/><path d="M15 5 L12 100" fill="none" stroke="#9b783d" stroke-opacity=".45"/><g id="shinL" transform="translate(0 105)"><path d="M-25 -7 L-29 109 Q0 120 29 109 L25 -7Z" fill="url(#pants)"/><path d="M13 0 L17 103" fill="none" stroke="#f0d48d" stroke-opacity=".5"/><path d="M-29 99 Q-37 108 -37 118 Q-12 127 35 120 L34 107 L18 100Z" fill="url(#cream)"/><path d="M-35 118 Q0 126 35 119 L35 126 Q-12 132 -37 124Z" fill="#d5d5be"/><path d="M-8 106 L8 110 M-7 111 L6 115" stroke="#b9bca5"/></g></g>
 <g id="legR"><path d="M-25 -5 Q-28 25 -27 65 L-25 112 Q0 125 25 112 L27 45 L24 -5Z" fill="url(#pants)"/><path d="M-14 3 L-12 100" fill="none" stroke="#9b783d" stroke-opacity=".45"/><g id="shinR" transform="translate(0 105)"><path d="M-25 -7 L-29 109 Q0 120 29 109 L25 -7Z" fill="url(#pants)"/><path d="M13 0 L17 103" fill="none" stroke="#f0d48d" stroke-opacity=".5"/><path d="M-27 100 L-35 109 L-35 121 Q10 129 40 119 Q41 109 24 106 L14 99Z" fill="url(#cream)"/><path d="M-35 119 Q5 126 40 118 L40 125 Q8 133 -35 126Z" fill="#d5d5be"/><path d="M-8 106 L8 110 M-7 111 L6 115" stroke="#b9bca5"/></g></g>
 <g id="upper">
  <path id="scarfTailBack" d="M-27 -221 Q-80 -190 -84 -120 Q-70 -82 -80 -47 Q-60 -29 -40 -56 Q-55 -106 -29 -151Z" fill="url(#coat)"/>
  <path d="M-55 -168 Q-73 -145 -64 -100 L-48 -8 Q0 12 48 -8 L65 -110 Q72 -150 55 -168 L24 -184 L-24 -184Z" fill="url(#coat)"/>
  <path d="M-31 -178 Q0 -187 32 -178 L42 -7 Q0 8 -40 -7Z" fill="url(#cream)"/>
  <path d="M-33 -172 Q0 -158 33 -172 L31 -185 Q0 -191 -31 -185Z" fill="#f7edd6"/>
  <path d="M-55 -168 L-24 -181 L-17 -126 L-39 -111 L-18 -98 L-30 20 L-62 7 L-69 -122Z" fill="url(#coat)"/>
  <path d="M55 -168 L24 -181 L17 -126 L39 -111 L18 -98 L30 20 L62 7 L69 -122Z" fill="url(#coat)"/>
  <path d="M-38 -156 L-31 -115 M38 -156 L31 -115 M-45 -43 L-26 -45 M45 -43 L26 -45" fill="none" stroke="#94a994" stroke-opacity=".5"/>
  <path d="M-38 -8 Q0 4 38 -8 L38 5 Q0 15 -38 5Z" fill="#9c7d43"/><rect x="-8" y="-6" width="16" height="12" rx="3" fill="#e6c576"/>
  <g id="armL"><path id="sleeveL" d="M-24 -8 Q-31 45 -21 112 Q0 126 22 112 Q31 45 24 -8Z" fill="url(#coat)"/><path d="M-14 6 Q-21 56 -11 91" fill="none" stroke="#88a28b" stroke-opacity=".4"/><g id="foreL" transform="translate(0 112)"><path id="foreShapeL" d="M-21 -8 Q-22 54 -16 110 Q0 119 16 110 Q22 55 21 -8Z" fill="url(#coat)"/><path id="cuffL" d="M-16 99 Q0 106 16 99 L16 112 Q0 118 -16 112Z" fill="url(#cream)"/><g id="handL" transform="translate(0 110)"><path class="relax" d="M-2 -10 Q13 -16 23 -7 Q32 0 26 10 L20 18 Q12 24 5 17 L-3 8 Q-12 7 -10 1 Q-9 -4 -1 -2Z" fill="url(#skin)"/><path class="point" d="M-2 -10 Q8 -17 14 -9 L34 -9 Q41 -8 39 -2 L16 1 Q25 4 23 10 Q22 18 15 20 L4 16 L-4 8 Q-12 8 -11 2 L-2 -2Z" fill="url(#skin)"/><path d="M11 5 Q18 6 19 11 M6 11 L12 14" fill="none" stroke="#b7785c" stroke-width="1.3"/></g></g></g>
  <g id="armR"><path id="sleeveR" d="M-24 -8 Q-31 45 -21 112 Q0 126 22 112 Q31 45 24 -8Z" fill="url(#coat)"/><path d="M-14 6 Q-21 56 -11 91" fill="none" stroke="#88a28b" stroke-opacity=".4"/><g id="foreR" transform="translate(0 112)"><path id="foreShapeR" d="M-21 -8 Q-22 54 -16 110 Q0 119 16 110 Q22 55 21 -8Z" fill="url(#coat)"/><path id="cuffR" d="M-16 99 Q0 106 16 99 L16 112 Q0 118 -16 112Z" fill="url(#cream)"/><g id="handR" transform="translate(0 110)"><path class="relax" d="M-2 -10 Q13 -16 23 -7 Q32 0 26 10 L20 18 Q12 24 5 17 L-3 8 Q-12 7 -10 1 Q-9 -4 -1 -2Z" fill="url(#skin)"/><path class="point" d="M-2 -10 Q8 -17 14 -9 L34 -9 Q41 -8 39 -2 L16 1 Q25 4 23 10 Q22 18 15 20 L4 16 L-4 8 Q-12 8 -11 2 L-2 -2Z" fill="url(#skin)"/><path d="M11 5 Q18 6 19 11 M6 11 L12 14" fill="none" stroke="#b7785c" stroke-width="1.3"/></g></g></g>
  <path d="M-20 -211 L-19 -177 Q0 -161 20 -177 L19 -211Z" fill="url(#skin)"/>
  <g id="head">
   <path d="M-51 -314 Q-79 -301 -77 -251 Q-81 -205 -61 -174 L-28 -191 L29 -188 L66 -172 Q91 -241 67 -293 Q49 -337 6 -342 Q-29 -343 -51 -314Z" fill="url(#coat)"/>
   <path d="M-42 -307 Q-64 -265 -49 -225 L-41 -185 Q-18 -187 -13 -220 L25 -217 L45 -183 Q66 -227 54 -282 Q48 -322 5 -329Z" fill="url(#hair)"/>
   <ellipse cx="-46" cy="-252" rx="10" ry="17" fill="url(#skin)"/><ellipse cx="47" cy="-252" rx="10" ry="17" fill="url(#skin)"/>
   <path d="M-45 -286 Q-44 -317 0 -320 Q44 -317 46 -285 L45 -244 Q37 -205 5 -198 Q-30 -201 -44 -239Z" fill="url(#skin)"/>
   <path d="M-46 -273 Q-54 -309 -25 -325 Q12 -344 40 -319 Q57 -300 45 -269 Q35 -284 31 -303 Q4 -288 -22 -299 Q-24 -276 -46 -273Z" fill="url(#hair)"/>
   <path d="M-32 -314 Q-12 -327 16 -316 M-42 -287 Q-35 -300 -34 -307 M27 -311 Q40 -298 42 -282" stroke="#bd8962" stroke-width="3" fill="none" opacity=".55"/>
   <path d="M-58 -300 Q-72 -261 -64 -219 L-55 -192" fill="none" stroke="#9db29a" stroke-opacity=".6" stroke-width="3"/>
   <path d="M54 -304 Q72 -262 61 -215" fill="none" stroke="#9db29a" stroke-opacity=".45" stroke-width="3"/>
   <path d="M-30 -272 Q-20 -279 -10 -274 M12 -274 Q24 -278 33 -271" stroke="#54392d" stroke-width="3.5" fill="none"/>
   <g id="eyes"><ellipse cx="-20" cy="-259" rx="10" ry="7" fill="#fff4df" stroke="none"/><ellipse cx="22" cy="-259" rx="10" ry="7" fill="#fff4df" stroke="none"/><g id="pupils"><ellipse cx="-19" cy="-258" rx="4.7" ry="6.1" fill="#293b31" stroke="none"/><ellipse cx="23" cy="-258" rx="4.7" ry="6.1" fill="#293b31" stroke="none"/><circle cx="-17" cy="-260" r="1.8" fill="#fff9e9" stroke="none"/><circle cx="25" cy="-260" r="1.8" fill="#fff9e9" stroke="none"/></g></g>
   <path id="blinkL" d="M-30 -258 Q-20 -252 -10 -258 M12 -258 Q22 -252 32 -258" stroke="#4b352a" stroke-width="3" fill="none"/>
   <path d="M3 -254 Q8 -242 2 -239 L-4 -241" fill="none" stroke="#bb785d" stroke-width="2"/>
   <ellipse cx="-31" cy="-240" rx="10" ry="6" fill="#d88978" opacity=".35" stroke="none"/><ellipse cx="32" cy="-240" rx="10" ry="6" fill="#d88978" opacity=".35" stroke="none"/>
   <path d="M-17 -228 Q0 -213 20 -229 Q1 -203 -17 -228Z" fill="#914f43" stroke="#a36552" stroke-width="1.5"/><path d="M-14 -227 Q1 -218 17 -228 L12 -222 Q0 -217 -10 -223Z" fill="#fff0d6" stroke="none"/>
   <circle cx="-47" cy="-235" r="5" fill="none" stroke="#e7c476" stroke-width="3"/><circle cx="48" cy="-235" r="5" fill="none" stroke="#e7c476" stroke-width="3"/>
  </g>
 </g>
</g>
<path id="heldWire" fill="none" stroke="#bca46f" stroke-width="1.7"/>
<g id="heldBulbs" fill="#ffdfa2" stroke="none"></g>
<g id="flights" fill="#ffe5a7" stroke="none"></g>
<g id="iranGroup" transform="translate(345 540) scale(.38157895)">
 <path id="iranShadow" d="COUNTRY" transform="translate(10 17)" fill="#233d32" fill-opacity=".17" stroke="none"/>
 <path id="iranFill" d="COUNTRY" fill="url(#land)" stroke="none"/>
 <path id="iranTrace" d="COUNTRY" fill="none" stroke="url(#gold)" stroke-width="8" stroke-linejoin="round"/>
 <g id="iranNodes" fill="#f8e6ab" stroke="#46675e" stroke-width="3"><circle cx="190" cy="210" r="12"/><circle cx="395" cy="355" r="12"/><circle cx="560" cy="500" r="12"/></g>
 <path id="iranLinks" d="M190 210 Q290 200 395 355 Q500 350 560 500" stroke="#f1dba0" stroke-width="2.5" fill="none"/>
</g>
<path id="pen" stroke="#354e41" stroke-width="6" stroke-linecap="round"/><circle id="penTip" r="4" fill="#f6d27c" stroke="none"/>
<g id="sparks" fill="#e9c979" stroke="none"></g>
</svg>
'''.replace('COUNTRY',country)
css=r'''
@font-face{font-family:VB;src:url(assets/Vazirmatn-Black.woff2)}@font-face{font-family:VR;src:url(assets/ae5bd6bb3fe89047.woff2)}
*{box-sizing:border-box}body{margin:0;background:#ece9e1}#film{width:1080px;height:1920px;position:relative;overflow:hidden;background:#ece9e1}.stage{position:relative;width:720px;height:1280px;transform:scale(1.5);transform-origin:top left;overflow:hidden;font-family:VB;color:#233c32;background:radial-gradient(ellipse at 48% 20%,#fff5df,#ece9e1 60%,#d1d6c6)}.floor{position:absolute;inset:995px 0 0;background:linear-gradient(#c9d0be,#e0e0d1);border-top:1px solid #b4bfab}.floor:after{content:'';position:absolute;top:15px;left:-80px;width:900px;height:400px;border:1px solid #fff4;transform:perspective(400px) rotateX(60deg)}.wall{position:absolute;left:45px;right:45px;top:218px;height:780px;background:linear-gradient(115deg,#fff8e9bb,#f4f3e7aa);border:1.5px solid #ffffee;box-shadow:18px 22px 40px #52664b1c;border-radius:26px}.headlines{position:absolute;left:62px;right:62px;top:49px;direction:rtl;text-align:right;z-index:7}.headline{position:absolute;inset:0}.headline b{font-size:62px;line-height:1.27;display:block;letter-spacing:-1.6px}.headline em{font-size:40px;font-style:normal;color:#537b62;display:block;margin-top:8px;line-height:1.35}.identity{position:absolute;right:77px;top:281px;direction:rtl;text-align:right}.identity b{display:block;font-size:33px;color:#46675e}.identity span{display:block;font:21px VR;margin-top:8px}.handle{position:absolute;left:74px;right:74px;top:236px;display:flex;align-items:center;font:700 22px Arial;direction:ltr;gap:14px}.handle .dot{width:7px;height:7px;border-radius:50%;background:#c5a75f;box-shadow:14px 0 0 #c5a75f}.handle .logo-text{margin-left:auto;font:12px Arial;letter-spacing:2px;color:#728570}.profile-note{position:absolute;right:82px;top:383px;direction:rtl;text-align:right;font:19px VR;color:#7a8874}.fields{position:absolute;left:400px;top:451px;width:250px;z-index:4;direction:rtl}.field{height:94px;margin-bottom:14px;background:#fff9e9;border:1px solid #fffdf5;border-radius:15px;box-shadow:8px 11px 0 #52664b18,12px 17px 24px #52664b12;position:relative;transform-origin:50% 50%}.field:before{content:'';position:absolute;top:17px;left:14px;width:8px;height:8px;border-radius:50%;background:#c5a75f}.input,.output{position:absolute;inset:16px 21px}.input b{display:block;font-size:28px}.input small{display:block;font:17px VR;color:#819078;margin-top:3px}.output{display:flex;align-items:center;font-size:24px;line-height:1.4;color:#365f4d}.output .num{margin-right:auto;font:13px Arial;color:#a18d52}.factory{position:absolute;left:486px;top:398px;width:72px;height:72px;z-index:7;border:4px solid #e6ca82;border-radius:50%;box-shadow:0 10px 24px #334e3829;overflow:hidden}.factory img{width:100%;height:100%;object-fit:cover}.ledge{position:absolute;left:390px;top:801px;width:275px;height:28px;border-radius:8px;background:linear-gradient(#eff3df,#a4b396);box-shadow:0 8px 0 #889d7a,5px 15px 20px #334e3826}.routes{position:absolute;left:400px;top:852px;width:250px;direction:rtl;display:flex;gap:8px}.route{width:50%;border-radius:11px;padding:13px 3px;text-align:center;font-size:18px;background:#46675e;color:#fff4d8;box-shadow:5px 8px 0 #233c3214}.route:last-child{background:#c5a75f;color:#233c32}.review-note{position:absolute;left:410px;top:917px;width:230px;text-align:right;direction:rtl;font:13px VR;color:#75826e}.cta{position:absolute;left:382px;top:845px;width:278px;padding:16px 16px 18px;direction:rtl;text-align:center;border-radius:17px;background:#46675e;color:#fff0cd;box-shadow:8px 12px 0 #233c3222,10px 18px 24px #233c3218;z-index:6}.cta b{display:block;font-size:27px;white-space:nowrap}.cta span{display:block;font:19px VR;margin-top:5px;color:#e8d39e}.footer{position:absolute;right:80px;top:962px;font:12px Arial;color:#8b9b7e;letter-spacing:2px}.caption{position:absolute;left:83px;right:83px;top:1034px;min-height:68px;padding:12px 15px;text-align:center;direction:rtl;background:#fdf5e5f5;color:#233c32;border:1px solid #ffffef;border-radius:14px;font:28px VB;line-height:1.4;z-index:10;box-shadow:0 6px 0 #46675e15}.caption span{display:block}.brand-bottom{position:absolute;left:0;right:0;bottom:40px;text-align:center;font:14px Arial;letter-spacing:4px;color:#688064}.bulb{position:absolute;width:6px;height:6px;border-radius:50%;background:#ffdf9a;box-shadow:0 0 10px 4px #d9b65a55;z-index:2}#world{position:absolute;inset:0;width:720px;height:1280px;overflow:visible;z-index:5;pointer-events:none}.grain{display:none;position:absolute;inset:0;opacity:0;background-image:repeating-linear-gradient(0deg,#233c32 0 1px,transparent 1px 5px);pointer-events:none;z-index:12}
'''
html='''<div class="stage"><div class="floor"></div><div class="wall"></div><div class="headlines"><div class="headline h0"><b>ایده بساز.</b><em>برای فروش بذارش.</em></div><div class="headline h1"><b>مارازاوا</b><em>کارخانهٔ ایده‌پردازی</em></div><div class="headline h2"><b>از توانایی تو،</b><em>تا ابزارِ شروع.</em></div><div class="headline h3"><b>اول خودتو بساز.</b><em>بعد ایرانو.</em></div></div><div class="handle"><span>‹</span><b>marazawa_</b><span class="dot"></span><span class="logo-text">IDEA → ACTION</span></div><div class="identity"><b>مارازاوا</b><span>کارخانهٔ ایده‌پردازی</span></div><div class="profile-note">نقطهٔ شروع، توانایی توئه.</div><div class="fields">'''
for i,(a,b,c) in enumerate([('مهارتت','چی بلدی؟','برنامهٔ درآمدزایی'),('علاقه‌ات','چی برات مهمه؟','وب‌سایت اختصاصی'),('ایده‌ات','چی توی ذهنته؟','نقشهٔ شروع')]):
 html+=f'<div class="field f{i}"><div class="input"><b>{a}</b><small>{b}</small></div><div class="output"><b>{c}</b><span class="num">0{i+1}</span></div></div>'
html+='''</div><div class="factory"><img src="assets/logo-original.jpg"></div><div class="ledge"></div><div class="routes"><div class="route">راه‌اندازی ↗</div><div class="route">عرضه در تالار</div></div><div class="review-note">عرضه در تالار، پس از بررسی</div><div class="cta"><b>شروع از لینک بایو ↗</b><span>ایده‌ات رو بیار مارازاوا.</span></div><div class="footer">MARAZAWA.COM</div>'''+character+'''<div class="caption"><span></span></div><div class="brand-bottom">MARAZAWA / BUILD TOGETHER</div><div class="grain"></div></div>'''
for i in range(34):
 x=25+i*20.3;y=205+21*__import__('math').sin(i/33*__import__('math').pi)
 html+=f'<i class="bulb" style="left:{x*1.5:.2f}px;top:{y*1.5:.2f}px"></i>' if False else ''
js=(P/'animation.js').read_text(encoding='utf8')
doc='<!doctype html><html lang="fa"><head><meta charset="utf-8"><script src="assets/gsap.min.js"></script><style>'+css+'</style></head><body><main id="film" data-composition-id="film" data-start="0" data-duration="15.2" data-width="1080" data-height="1920" data-fps="30">'+html+'</main><script>const captions='+json.dumps(caps,ensure_ascii=False)+';\n'+js+'</script></body></html>'
(P/'index.html').write_text(doc,encoding='utf8')
(P/'STORYBOARD.json').write_text(json.dumps({'version':'V10','duration':D,'fps':30,'character':'Original continuous SVG character with integrated garment and inverse kinematics; no raster wardrobe or segmented footage.','beats':[[0,'Jump out of avatar'],[2.85,'Throw connected light strand'],[3.25,'Lights become skill, interest and idea fields'],[5.7,'Fields become Marazawa deliverables'],[8.3,'Launch or marketplace choices'],[10.6,'Pen follows exact Iran outline'],[12.7,'Bio CTA and clean final hold']]},indent=2),encoding='utf8')
print('V10 cartoon composition built')
