"""Make a self-contained local specimen with the actual custom WOFF2; no generated glyphs."""
from pathlib import Path
import json,base64,unicodedata
from fontTools.ttLib import TTFont
r=Path(__file__).parent
font=r/'fonts/GPTFont-Regular.woff2'
cm=TTFont(font).getBestCmap()
def cat(c):
 if 0x4e00<=c<=0x9fff or 0x3400<=c<=0x4dbf or 0x20000<=c<=0x323af:return '汉字'
 if 0x3040<=c<=0x30ff:return '日文假名'
 if 0xac00<=c<=0xd7a3 or 0x3130<=c<=0x318f:return '韩文（部分）'
 if c>=0x1f000:return '单色 Emoji'
 if 0x3100<=c<=0x312f:return '注音符号'
 if 0x370<=c<=0x3ff or 0x1f00<=c<=0x1fff:return '希腊字母'
 if 0x400<=c<=0x52f:return '西里尔字母'
 if c<0x300 or 0x1e00<=c<=0x1eff:return '拉丁字母及符号'
 return '其他符号和标点'
rows=[[c,cat(c),unicodedata.name(chr(c),'未指定名称')]for c in sorted(cm)]
fontdata=base64.b64encode(font.read_bytes()).decode()
tpl=r'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GPT Font · 字形工作室</title>
<style>
@font-face{font-family:GPTFont;src:url(data:font/woff2;base64,__FONT__) format("woff2");font-display:swap}
:root{color-scheme:light;--ink:#203027;--muted:#7d887e;--border:#ccd5cb;--paper:#f9f7ee;--accent:#506d5b}*{box-sizing:border-box}body{margin:0;color:var(--ink);background:linear-gradient(160deg,#e8eee6,#f8f5e9 70%);font:15px system-ui,sans-serif}
main{max-width:1100px;margin:auto;padding:28px 20px 55px}.top{display:flex;justify-content:space-between;align-items:end;gap:12px;flex-wrap:wrap}h1{font:400 clamp(45px,10vw,94px)/1.08 GPTFont,system-ui;margin:0}h2{font-size:18px;margin:0 0 14px}.muted{color:var(--muted)}.tag{font-size:12px;padding:6px 10px;border:1px solid var(--border);border-radius:99px}
section{background:rgba(255,255,255,.62);border:1px solid var(--border);border-radius:22px;padding:20px;margin:20px 0;box-shadow:0 5px 22px #2947350a}button,input,select,textarea{font:inherit}button,select,input[type=text]{border:1px solid var(--border);border-radius:12px;padding:10px 12px;color:var(--ink);background:#fffefa}button{cursor:pointer}button:hover{background:#eff5ed}button:disabled{opacity:.4;cursor:default}.row{display:flex;gap:9px;align-items:center;flex-wrap:wrap;margin:12px 0}.row input[type=text]{flex:1;min-width:150px}textarea{width:100%;min-height:100px;padding:14px;border:1px solid var(--border);border-radius:13px;background:#fffefb}.preview{font:400 50px/1.4 GPTFont,serif;white-space:pre-wrap;overflow-wrap:anywhere;min-height:160px;border-radius:13px;padding:20px;margin-top:12px;background:var(--paper)}.preview.vertical{writing-mode:vertical-rl;height:400px;width:100%;overflow:auto;line-height:1.45}.miss{font-family:system-ui!important;color:#a84231;background:#fbe2d9;border-radius:4px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(82px,1fr));gap:7px}.cell{height:100px;padding:7px;display:flex;flex-flow:column;align-items:center;justify-content:center;gap:5px;overflow:hidden}.cell span{font:400 40px/1.05 GPTFont,serif}.cell small{font-size:11px;color:var(--muted)}.cell.selected{border:1.5px solid var(--accent);background:#e9f0e7}.footer{font-size:13px;color:var(--muted)}@media(max-width:560px){main{padding:15px 10px}section{padding:13px;border-radius:16px}.preview{padding:12px}.grid{grid-template-columns:repeat(auto-fill,minmax(66px,1fr))}.cell{height:83px}.cell span{font-size:34px}}
</style><main><header class="top"><div><h1>GPT FONT</h1><p class="muted">原创独立手写 · 本地字形工作室</p></div><span class="tag" id="loaded">正在载入实际 WOFF2</span></header><section><h2>试写</h2><div class="row" id="samples"></div><textarea id="input">皮皮虾，新年快乐！
学无止境，创意无限。
GPT Font · 😀 ⭐ 🎉</textarea><div class="row"><label>字号 <input type="range" min="16" max="100" value="50" id="size"></label><span id="px">50px</span><button id="vert">竖排</button><span class="muted" id="stats"></span></div><div class="preview" id="preview"></div><p class="footer" id="missing"></p></section><section><h2>字形浏览</h2><div class="row"><select id="category"><option value="">所有类别</option></select><input id="search" type="text" placeholder="输入单字、U+4E00 或 Unicode 名称"></div><div class="row"><button id="prev">上一页</button><span id="page"></span><button id="next">下一页</button><span class="muted" id="selected">点击字形查看编码</span></div><div class="grid" id="grid"></div></section><section><h2>字体文件</h2><p>本页已内嵌本版本 WOFF2，断网可用。安装字体请解压工程中的 fonts 目录，选择 TTF 或 OTF。</p><button id="download">下载内嵌 WOFF2</button><p class="footer">仅单色 Emoji；红底表示未覆盖，本页面不将系统字体冒充原创字形。字形编码覆盖不代表全部逐字专业审校。</p></section></main>
<script>
const ROWS=__ROWS__; const dict=new Map(ROWS.map(r=>[r[0],r]));const q=document.querySelector.bind(document);
const input=q('#input'),preview=q('#preview'),cat=q('#category'),search=q('#search'),grid=q('#grid');
const samples={'简体':'皮皮虾，新年快乐！\n上学路上的红灯，一场关于城市时间的探索。','繁體':'學習與創造，讓夢想成為現實。','英語 / 拼音':'Hello GPT Font!  Nǐ hǎo, wǒ jiào Pípi.','日文':'こんにちは、ありがとう。カタカナ','韓文（部分）':'안녕하세요 감사합니다 한글','数理':'ＡＢＣ１２３　①②③　∮ ≡ ∠　♂ ♀','Emoji':'😀 😊 ⭐ ✨ 🚀 🎉'};
function filterRows(category,term){let t=term.trim();let code=/^(?:U\+|0x)([0-9a-f]{1,6})$/i.exec(t);let literal=[...t].length===1&&t!=='';
return ROWS.filter(r=>(!category||r[1]===category)&&(!t||(code?r[0]===parseInt(code[1],16):literal?r[0]===t.codePointAt(0):r[2].toLowerCase().includes(t.toLowerCase()))));}
function render(){preview.replaceChildren();let bad=new Set(),count=0,ok=0;for(const c of input.value){if(c==='\n'){preview.append(document.createTextNode(c));continue}count++;if(dict.has(c.codePointAt(0))){ok++;preview.append(document.createTextNode(c))}else{let s=document.createElement('span');s.className='miss';s.textContent=c;preview.append(s);bad.add(c)}}q('#stats').textContent=ok+' / '+count+' 码位已支持';q('#missing').textContent=bad.size?'缺字：'+[...bad].join(' '):'当前试写字符全部已覆盖';preview.style.fontSize=q('#size').value+'px';q('#px').textContent=q('#size').value+'px';}
for(const [label,txt] of Object.entries(samples)){const b=document.createElement('button');b.textContent=label;b.addEventListener('click',()=>{input.value=txt;render()});q('#samples').append(b)}
for(const label of [...new Set(ROWS.map(r=>r[1]))]){let opt=document.createElement('option');opt.textContent=opt.value=label;cat.append(opt)}
let page=0,size=120;function drawGrid(){let matches=filterRows(cat.value,search.value);let last=Math.max(0,Math.ceil(matches.length/size)-1);page=Math.max(0,Math.min(page,last));grid.replaceChildren();for(const r of matches.slice(page*size,(page+1)*size)){let b=document.createElement('button');b.className='cell';let sp=document.createElement('span');sp.textContent=String.fromCodePoint(r[0]);let small=document.createElement('small');small.textContent='U+'+r[0].toString(16).toUpperCase().padStart(4,'0');b.append(sp,small);b.addEventListener('click',()=>{q('#selected').textContent=small.textContent+' · '+r[1];input.value+=sp.textContent;render()});grid.append(b)}q('#page').textContent=(page+1)+' / '+(last+1)+' 页 · '+matches.length+' 码位';q('#prev').disabled=page===0;q('#next').disabled=page>=last;}
for(const e of [input,q('#size')])e.addEventListener('input',render);for(const e of [cat,search])e.addEventListener('input',()=>{page=0;drawGrid()});q('#prev').addEventListener('click',()=>{page--;drawGrid()});q('#next').addEventListener('click',()=>{page++;drawGrid()});q('#vert').addEventListener('click',()=>{preview.classList.toggle('vertical')});
q('#download').addEventListener('click',()=>{const a=document.createElement('a');const base=q('style').textContent.match(/base64,([A-Za-z0-9+/=]+)\)/)[1];a.href='data:font/woff2;base64,'+base;a.download='GPTFont-Regular.woff2';a.click()});
document.fonts.load('38px GPTFont','你好 A').then(()=>q('#loaded').textContent='内嵌字体已载入 · '+ROWS.length+' 码位').catch(()=>q('#loaded').textContent='字体载入失败');
render();drawGrid();
</script></html>'''
(r/'font-lab.html').write_text(tpl.replace('__FONT__',fontdata).replace('__ROWS__',json.dumps(rows,ensure_ascii=False,separators=(',',':'))))
print('font lab',len(rows),'mapped code points', (r/'font-lab.html').stat().st_size,'bytes')
