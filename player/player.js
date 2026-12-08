/*! player.js · prévia ao vivo e modo de render para animação desenhada por código (licença MIT)
 *
 * CONTRATO COM A CENA
 *   window.renderAt(t, op)  desenha o quadro do tempo t (segundos). Sem estado entre quadros:
 *                           o mesmo t sempre dá a mesma imagem. op = { legenda: true|false }.
 *   O render final (scripts/render.py) abre a mesma página com ?render=1 e chama renderAt quadro a quadro.
 *
 * USO
 *   const TL = window.TIMELINE;                       // gerado por scripts/alinhar.py (timeline.js)
 *   Player.montar({ palco:'#palco', timeline:TL, renderAt, audio:'audio/previa.wav' });
 *
 *   Opções: largura, altura (padrão 1080x1920), idioma ('pt'|'en'), tema ({fundo, texto, apagado, botao,
 *   borda, destaque, escuro}), areaSegura ([{x,y,w,h,rotulo}]), nota (texto), fundoPagina (false = não
 *   mexe no <body>), disposicao ('abaixo' | 'lado' | 'auto': onde ficam os controles; o botão Controles e a
 *   tecla D trocam, e a escolha fica guardada no navegador). Sem timeline: duracao, fps, cenas, planos, palavras, legendas soltos.
 *   Retorna { seek(t), play(), pause(), tempo(), cena() }.
 *
 * AJUDANTES PARA A CENA
 *   Player.tempos(TL) → { C, T(cena, palavra, n), Tf(cena, palavra, n), legendaEm(t) }
 *   Player.mat        → { clamp, lerp, ease, eIn, eOut, mix, rng }
 */
(function (global) {
'use strict';

// ---------- matemática e tempos (usados pelas cenas e pelo player) ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, u) => a + (b - a) * u;
const ease = u => { u = clamp(u); return u * u * (3 - 2 * u); };
const eIn = u => { u = clamp(u); return u * u * u; };
const eOut = u => { u = clamp(u); return 1 - Math.pow(1 - u, 3); };
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, u) => { const A = hex(a), B = hex(b);
 return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * clamp(u)).toString(16).padStart(2, '0')).join(''); };
const rng = seed => () => (seed = seed * 16807 % 2147483647) / 2147483647;   // aleatório repetível (use semente > 0)
const limpa = s => String(s).toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');

function tempos(TL) {
 const C = {}; TL.cenas.forEach(c => { if (c.id) C[c.id] = c; });
 const avisos = new Set();
 const achar = (sid, w, n) => { let k = 0;
  for (const p of TL.palavras) if (p.cena === sid && limpa(p.p) === limpa(w) && ++k === (n || 1)) return p;
  const chave = sid + ':' + w; if (!avisos.has(chave)) { avisos.add(chave); console.warn('[player] palavra não encontrada:', chave); }
  return null; };
 const blocos = TL.legendas || [];
 function legendaEm(t) {
  for (let k = 0; k < blocos.length; k++) {
   const b = blocos[k], n = blocos[k + 1], c = C[b.cena];
   let fim = n && n.cena === b.cena ? n.i : b.f + .5;
   if (c) fim = Math.min(fim, c.fim);
   if (t >= b.i && t < fim) {
    let on = -1; b.palavras.forEach(x => { if (TL.palavras[x].i <= t) on = x; });
    return { bloco: b, alfa: ease((t - b.i) / .12), palavras: b.palavras.map(x => ({ p: TL.palavras[x].p, on: x === on, i: x })) };
   }
  }
  return null;
 }
 return {
  C,
  T: (sid, w, n) => { const p = achar(sid, w, n); return p ? p.i : (C[sid] ? C[sid].inicio : 0); },
  Tf: (sid, w, n) => { const p = achar(sid, w, n); return p ? p.f : (C[sid] ? C[sid].fim : 0); },
  legendaEm
 };
}

// ---------- textos da interface ----------
const TXT = {
 pt: { play:'▶ Tocar', pause:'❚❚ Pausar', prev:'Cena anterior', next:'Próxima cena', restart:'Recomeçar a cena',
  back:'Voltar 5 s', fwd:'Avançar 5 s', fprev:'Quadro anterior', fnext:'Próximo quadro',
  repeat:'Repetir', rNone:'nada', rScene:'a cena', rAB:'trecho A–B', rAll:'tudo',
  markA:'Marcar início do trecho (A)', markB:'Marcar fim do trecho (B)',
  mute:'Sem som', caption:'Legenda', safe:'Área segura', speed:'Velocidade', full:'Tela cheia',
  copy:'Copiar ponto', copied:'Copiado ✓', help:'Atalhos', close:'Fechar', pos:'Posição no vídeo',
  scene:'cena', word:'palavra', frame:'quadro', noAudio:'sem áudio', toggle:'Clique para tocar ou pausar',
  disp:'Controles', dAuto:'automático', dBelow:'abaixo', dSide:'ao lado', dTitle:'Posição dos controles (D)',
  safeNote:'coberto pela interface das redes (aprox.)', dec:',',
  safeTop:'barra do topo', safeSide:'botões', safeBottom:'perfil e descrição', 
  keys:[['Espaço · K','tocar / pausar'],['← →','voltar / avançar 5 s'],[', .','quadro anterior / próximo'],
   ['[ ]','cena anterior / próxima'],['1 … 9','ir para a cena'],['R','recomeçar a cena'],['Home · End','início / fim'],
   ['A · B','marcar o trecho (Esc limpa)'],['L','trocar o modo de repetir'],['− +','velocidade'],['M','sem som'],
   ['C','legenda'],['G','área segura'],['F','tela cheia'],['P','copiar ponto'],['D','controles abaixo / ao lado'],['? · H','esta lista']] },
 en: { play:'▶ Play', pause:'❚❚ Pause', prev:'Previous scene', next:'Next scene', restart:'Restart scene',
  back:'Back 5 s', fwd:'Forward 5 s', fprev:'Previous frame', fnext:'Next frame',
  repeat:'Loop', rNone:'off', rScene:'scene', rAB:'A–B range', rAll:'all',
  markA:'Set range start (A)', markB:'Set range end (B)',
  mute:'Mute', caption:'Captions', safe:'Safe area', speed:'Speed', full:'Fullscreen',
  copy:'Copy point', copied:'Copied ✓', help:'Shortcuts', close:'Close', pos:'Position',
  scene:'scene', word:'word', frame:'frame', noAudio:'no audio', toggle:'Click to play or pause',
  disp:'Controls', dAuto:'auto', dBelow:'below', dSide:'side', dTitle:'Controls position (D)',
  safeNote:'covered by social app UI (approx.)', dec:'.',
  safeTop:'top bar', safeSide:'buttons', safeBottom:'profile and caption', 
  keys:[['Space · K','play / pause'],['← →','back / forward 5 s'],[', .','previous / next frame'],
   ['[ ]','previous / next scene'],['1 … 9','go to scene'],['R','restart scene'],['Home · End','start / end'],
   ['A · B','set range (Esc clears)'],['L','cycle loop mode'],['− +','speed'],['M','mute'],
   ['C','captions'],['G','safe area'],['F','fullscreen'],['P','copy point'],['D','controls below / side'],['? · H','this list']] }
};
const VEL = [0.25, 0.5, 0.75, 1, 1.25, 1.5, 2];

const CSS = `
.pl{--pl-fundo:#121016;--pl-texto:#f2eee8;--pl-apagado:#9a93a3;--pl-botao:#211d29;--pl-borda:#353042;--pl-destaque:#f5c451;--pl-escuro:#1a1622;
 display:flex;flex-direction:column;align-items:center;gap:14px;padding:12px;box-sizing:border-box;color:var(--pl-texto);
 font:600 14px/1.3 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.pl.pl-lado{flex-direction:row;align-items:flex-start;justify-content:center;gap:20px}
.pl-wrap{position:relative;overflow:hidden;border-radius:10px;box-shadow:0 10px 40px rgba(0,0,0,.5);cursor:pointer;flex:none;background:#000}
.pl-wrap:fullscreen{width:100vw!important;height:100vh!important;border-radius:0;box-shadow:none}
.pl-wrap>.pl-palco,.pl-safe{position:absolute;left:0;top:0;transform-origin:0 0}
.pl-ui{width:100%;max-width:560px;display:flex;flex-direction:column;gap:10px}
.pl-opc{display:flex;flex-direction:column;gap:10px}
/* controles abaixo: mais largos e compactos, para sobrar altura para o vídeo */
.pl-abaixo .pl-ui{max-width:900px;gap:8px}
.pl-abaixo .pl-tl{height:38px}
.pl-abaixo .pl-cenas{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin;padding-bottom:2px}
.pl-abaixo .pl-cenas button{flex:none}
.pl-abaixo .pl-agora{padding:5px 12px}
.pl-abaixo .pl-opc{flex-direction:row;flex-wrap:wrap;align-items:center;gap:4px 16px}
.pl-abaixo .pl-opc .pl-row{gap:6px}
.pl-lado .pl-ui{width:430px;max-height:calc(100vh - 24px);overflow:auto;padding-right:2px}
.pl button,.pl select{font:inherit;color:var(--pl-texto);background:var(--pl-botao);border:1px solid var(--pl-borda);border-radius:8px;min-height:40px;padding:0 10px;cursor:pointer}
.pl button:hover,.pl select:hover{border-color:var(--pl-apagado)}
.pl button:focus-visible,.pl select:focus-visible,.pl input:focus-visible,.pl-tl:focus-visible{outline:2px solid var(--pl-destaque);outline-offset:2px}
.pl button[disabled]{opacity:.4;cursor:default}
.pl .pl-play{background:var(--pl-destaque);color:var(--pl-escuro);border-color:var(--pl-destaque);font-weight:800}
.pl-tl{position:relative;height:48px;border-radius:8px;background:var(--pl-botao);border:1px solid var(--pl-borda);cursor:pointer;touch-action:none;user-select:none}
.pl-bands,.pl-marks{position:absolute;inset:0;border-radius:8px;overflow:hidden}
.pl-band{position:absolute;top:0;bottom:0;border-right:2px solid var(--pl-fundo);color:var(--pl-apagado);font-size:11px;padding:4px 6px;box-sizing:border-box;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pl-band:nth-child(even){background:rgba(255,255,255,.035)}
.pl-band.on{color:var(--pl-texto);box-shadow:inset 0 -3px 0 var(--pl-destaque)}
.pl-prog{position:absolute;left:0;top:0;bottom:0;background:var(--pl-destaque);opacity:.16}
.pl-shot{position:absolute;bottom:0;width:2px;margin-left:-1px;height:42%;background:var(--pl-apagado);opacity:.75}
.pl-ab{position:absolute;top:0;bottom:0;background:var(--pl-destaque);opacity:.25;display:none}
.pl-head{position:absolute;top:-4px;bottom:-4px;width:2px;margin-left:-1px;background:var(--pl-destaque);pointer-events:none}
.pl-tip{position:absolute;bottom:100%;margin-bottom:6px;transform:translateX(-50%);background:var(--pl-escuro);border:1px solid var(--pl-borda);padding:3px 8px;border-radius:6px;font-size:12px;white-space:nowrap;pointer-events:none;display:none;z-index:2}
.pl-cenas{display:flex;flex-wrap:wrap;gap:6px}
.pl .pl-cenas button{min-height:34px;font-size:13px;color:var(--pl-apagado)}
.pl-cenas small{opacity:.75;margin-left:6px;font-variant-numeric:tabular-nums}
.pl .pl-cenas button.on{background:var(--pl-destaque);color:var(--pl-escuro);border-color:var(--pl-destaque)}
.pl-agora{background:var(--pl-escuro);border:1px solid var(--pl-borda);border-radius:8px;padding:8px 12px}
.pl-ag-cena{display:block;color:var(--pl-apagado);font-size:12px}
.pl-ag-leg{display:block;font-size:17px;min-height:22px}
.pl-ag-leg b{color:var(--pl-destaque)}
.pl-row{display:flex;flex-wrap:wrap;align-items:center;gap:6px}
.pl-transp button{flex:1 1 0;min-width:38px;padding:0 4px;font-size:16px}
.pl .pl-transp .pl-play{flex:2.4 1 0;font-size:15px}
.pl-transp .pl-txt{font-size:13px}
.pl-tempo{display:flex;justify-content:space-between;gap:8px;font-variant-numeric:tabular-nums;color:var(--pl-apagado)}
.pl-tempo b{color:var(--pl-texto);font-size:16px}
.pl label{display:inline-flex;align-items:center;gap:6px;min-height:36px;cursor:pointer;color:var(--pl-apagado);margin-right:6px}
.pl input[type=checkbox]{width:18px;height:18px;margin:0;accent-color:var(--pl-destaque)}
.pl .pl-set{border-color:var(--pl-destaque);color:var(--pl-destaque)}
.pl-nota{margin:0;color:var(--pl-apagado);font-size:13px;line-height:1.5}
.pl-safe{pointer-events:none;display:none}
.pl-safe div{position:absolute;background:rgba(255,60,60,.2);outline:4px dashed rgba(255,110,110,.95);outline-offset:-4px;color:#fff;
 font:700 30px system-ui,sans-serif;text-shadow:0 2px 6px #000;display:flex;align-items:flex-end;justify-content:center;padding:0 0 24px;box-sizing:border-box;text-align:center}
.pl-ajuda{position:fixed;inset:0;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center;z-index:10}
.pl-ajuda[hidden]{display:none}
.pl-ajuda>div{background:var(--pl-fundo);border:1px solid var(--pl-borda);border-radius:12px;padding:16px 20px;max-width:440px;max-height:90vh;overflow:auto}
.pl-ajuda h2{margin:0 0 10px;font-size:16px}
.pl-ajuda table{border-collapse:collapse;width:100%}
.pl-ajuda td{padding:4px 6px;border-bottom:1px solid var(--pl-borda);color:var(--pl-apagado)}
.pl-ajuda td:first-child{white-space:nowrap;color:var(--pl-texto)}
.pl kbd{font:700 12px ui-monospace,Consolas,monospace;background:var(--pl-botao);border:1px solid var(--pl-borda);border-radius:4px;padding:1px 5px}
.pl-ajuda button{margin-top:12px;width:100%}
`;

const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;' }[c]));
const fontesProntas = () => (document.fonts && document.fonts.ready) ? document.fonts.ready : Promise.resolve();

function montar(op) {
 const TL = op.timeline || {};
 const L = TXT[op.idioma] || TXT.pt;
 const W = op.largura || 1080, H = op.altura || 1920;
 const D = op.duracao || TL.duracao, FPS = op.fps || TL.fps || 30, FIM = D - 1e-3;
 const cenas = op.cenas || TL.cenas || [{ nome:'', inicio:0, fim:D }];
 const planos = op.planos || TL.planos || [], palavras = op.palavras || TL.palavras || [];
 const legendas = op.legendas || TL.legendas || [];
 const palco = typeof op.palco === 'string' ? document.querySelector(op.palco) : op.palco;
 const tm = tempos({ cenas, palavras, legendas });

 // ---------- modo de render: só o palco, em tamanho real, sem interface ----------
 if (/[?&]render\b/.test(location.search)) {
  Object.assign(document.body.style, { margin:'0', overflow:'hidden', background:'#000' });
  Object.assign(palco.style, { position:'absolute', left:'0', top:'0', width:W + 'px', height:H + 'px' });
  const pronto = () => { op.renderAt(0, { legenda:true }); global.__playerPronto = { largura:W, altura:H, duracao:D, fps:FPS }; };
  fontesProntas().then(pronto, pronto);
  return { seek(){}, play(){}, pause(){}, tempo:() => 0, cena:() => 0 };
 }

 if (!document.getElementById('pl-css')) {
  const st = document.createElement('style'); st.id = 'pl-css'; st.textContent = CSS; document.head.appendChild(st);
 }
 const fmt = x => { const d = Math.round(Math.max(0, x) * 10), m = Math.floor(d / 600), r = d - m * 600;
  return m + ':' + String(Math.floor(r / 10)).padStart(2, '0') + L.dec + (r % 10); };
 const seg = x => x.toFixed(2).replace('.', L.dec);

 // ---------- DOM ----------
 const root = document.createElement('div'); root.className = 'pl';
 const tema = op.tema || {};
 for (const k in tema) root.style.setProperty('--pl-' + k, tema[k]);
 if (op.fundoPagina !== false) { document.body.style.margin = '0'; document.body.style.background = tema.fundo || '#121016'; }
 palco.parentNode.insertBefore(root, palco);
 const wrap = document.createElement('div'); wrap.className = 'pl-wrap'; wrap.title = L.toggle;
 root.appendChild(wrap);
 palco.classList.add('pl-palco'); palco.style.width = W + 'px'; palco.style.height = H + 'px';
 wrap.appendChild(palco);

 // padrão medido no Instagram Reels (celular 1080×2340, vídeo 9:16 com legenda). Na tela alta o vídeo ocupa a
 // área entre a barra de status e a de navegação e é ampliado para preencher: perde ~3,7% de cada lado.
 const R_ = (fx, fy, fw, fh, rotulo) => ({ x:Math.round(W * fx), y:Math.round(H * fy), w:Math.round(W * fw), h:Math.round(H * fh), rotulo });
 const zonas = op.areaSegura || [
  R_(0, 0, 1, .065, L.safeTop),                    // "+", Reels, Amigos
  R_(.848, .513, .152, .487, L.safeSide),          // curtir, comentar, repostar, enviar, salvar, menu
  R_(0, .831, .848, .169, L.safeBottom),           // foto, nome, Seguir, descrição, "Seguido(a) por"
  R_(0, .065, .037, .766), R_(.963, .065, .037, .448)];   // laterais cortadas em celulares altos
 const safe = document.createElement('div'); safe.className = 'pl-safe';
 safe.style.width = W + 'px'; safe.style.height = H + 'px';
 safe.innerHTML = zonas.map(z => `<div style="left:${z.x}px;top:${z.y}px;width:${z.w}px;height:${z.h}px">${z.rotulo === true ? esc(L.safeNote) : z.rotulo ? esc(z.rotulo) : ''}</div>`).join('');
 wrap.appendChild(safe);

 const ui = document.createElement('div'); ui.className = 'pl-ui'; root.appendChild(ui);
 ui.innerHTML = `
 <div class="pl-tl" role="slider" tabindex="0" aria-label="${esc(L.pos)}" aria-valuemin="0" aria-valuemax="${D.toFixed(2)}">
  <div class="pl-bands">${cenas.map((c, i) => `<div class="pl-band" style="left:${c.inicio / D * 100}%;width:${(c.fim - c.inicio) / D * 100}%">${i + 1}</div>`).join('')}</div>
  <div class="pl-marks"><div class="pl-prog"></div><div class="pl-ab"></div>${planos.map(p => `<div class="pl-shot" style="left:${p / D * 100}%"></div>`).join('')}</div>
  <div class="pl-head"></div><div class="pl-tip"></div>
 </div>
 <div class="pl-cenas">${cenas.map((c, i) => `<button data-c="${i}" title="${esc(L.scene)} ${i + 1}">${i + 1}${c.nome ? ' · ' + esc(c.nome) : ''}<small>${fmt(c.fim - c.inicio)}</small></button>`).join('')}</div>
 <div class="pl-agora"><span class="pl-ag-cena"></span><span class="pl-ag-leg"></span></div>
 <div class="pl-row pl-transp">
  <button data-a="prev" title="${esc(L.prev)} ( [ )" aria-label="${esc(L.prev)}">⏮</button>
  <button data-a="restart" title="${esc(L.restart)} (R)" aria-label="${esc(L.restart)}">⟲</button>
  <button data-a="back" class="pl-txt" title="${esc(L.back)} (←)">−5 s</button>
  <button data-a="fprev" title="${esc(L.fprev)} ( , )" aria-label="${esc(L.fprev)}">‹</button>
  <button data-a="play" class="pl-play">${esc(L.play)}</button>
  <button data-a="fnext" title="${esc(L.fnext)} ( . )" aria-label="${esc(L.fnext)}">›</button>
  <button data-a="fwd" class="pl-txt" title="${esc(L.fwd)} (→)">+5 s</button>
  <button data-a="next" title="${esc(L.next)} ( ] )" aria-label="${esc(L.next)}">⏭</button>
 </div>
 <div class="pl-tempo"><span><b class="pl-t"></b> / ${fmt(D)}</span><span class="pl-tc"></span></div>
 <div class="pl-opc">
 <div class="pl-row">
  <label>${esc(L.repeat)} <select data-o="rep">
   <option value="nada">${esc(L.rNone)}</option><option value="cena">${esc(L.rScene)}</option>
   <option value="ab">${esc(L.rAB)}</option><option value="tudo">${esc(L.rAll)}</option></select></label>
  <button data-a="A" title="${esc(L.markA)}">A</button><button data-a="B" title="${esc(L.markB)}">B</button>
  <label>${esc(L.speed)} <select data-o="vel">${VEL.map(v => `<option value="${v}"${v === 1 ? ' selected' : ''}>${String(v).replace('.', L.dec)}×</option>`).join('')}</select></label>
 </div>
 <div class="pl-row">
  <label><input type="checkbox" data-o="mudo"> ${esc(L.mute)}</label>
  <label><input type="checkbox" data-o="leg" checked> ${esc(L.caption)}</label>
  <label><input type="checkbox" data-o="safe"> ${esc(L.safe)}</label>
 </div>
 <div class="pl-row">
  <button data-a="copy">${esc(L.copy)}</button><button data-a="disp" title="${esc(L.dTitle)}"></button><button data-a="full">${esc(L.full)}</button><button data-a="help" aria-label="${esc(L.help)}">?</button>
 </div>
 </div>
 ${op.nota ? `<p class="pl-nota">${esc(op.nota)}</p>` : ''}
 <div class="pl-ajuda" hidden><div role="dialog" aria-label="${esc(L.help)}"><h2>${esc(L.help)}</h2><table>
  ${L.keys.map(([k, d]) => `<tr><td>${k.split(' ').map(x => x === '·' || x === '…' ? x : `<kbd>${esc(x)}</kbd>`).join(' ')}</td><td>${esc(d)}</td></tr>`).join('')}
 </table><button data-a="help">${esc(L.close)}</button></div></div>`;

 const q = s => ui.querySelector(s), qa = s => [...ui.querySelectorAll(s)];
 const tl = q('.pl-tl'), head = q('.pl-head'), prog = q('.pl-prog'), tip = q('.pl-tip'), abEl = q('.pl-ab');
 const bands = qa('.pl-band'), btnCena = qa('.pl-cenas button'), btnPlay = q('[data-a=play]');
 const selRep = q('[data-o=rep]'), selVel = q('[data-o=vel]'), cbMudo = q('[data-o=mudo]'), cbLeg = q('[data-o=leg]'), cbSafe = q('[data-o=safe]');
 const btnA = q('[data-a=A]'), btnB = q('[data-a=B]'), btnCopy = q('[data-a=copy]'), ajuda = q('.pl-ajuda');
 const elT = q('.pl-t'), elTC = q('.pl-tc'), elAgC = q('.pl-ag-cena'), elAgL = q('.pl-ag-leg');

 // ---------- estado ----------
 let t = 0, playing = false, last = 0, rate = 1, rep = 'nada', repCena = 0, A = null, B = null;
 const DISP = ['auto', 'abaixo', 'lado'], lerDisp = () => { try { return localStorage.getItem('pl-disposicao'); } catch (e) { return null; } };
 let disp = [lerDisp(), op.disposicao].find(v => DISP.includes(v)) || 'auto';
 let leg = true, sujo = true, drawnT = -1, drawnLeg = null, hashT = 0, arrastando = false;
 const au = op.audio ? new Audio(op.audio) : null; let audioOK = false;
 if (au) { au.preload = 'auto'; au.addEventListener('error', () => { audioOK = false; }); }
 else { cbMudo.disabled = true; cbMudo.parentNode.append(' (' + L.noAudio + ')'); }

 const cenaEm = x => { let i = 0; for (let k = 0; k < cenas.length; k++) if (x >= cenas[k].inicio) i = k; return i; };
 const palavraEm = x => { let r = -1; for (let k = 0; k < palavras.length; k++) { if (palavras[k].i <= x) r = k; else break; } return r; };

 // ---------- ações ----------
 function salvaHash() { clearTimeout(hashT); hashT = setTimeout(() => { try { history.replaceState(null, '', '#t=' + t.toFixed(2)); } catch (e) {} }, 300); }
 function seek(x) {
  t = clamp(x, 0, FIM); last = performance.now(); sujo = true;
  if (rep === 'cena') repCena = cenaEm(t);
  if (au && playing) { au.currentTime = t; if (au.paused) au.play().catch(() => {}); }
  if (!playing) salvaHash();
 }
 function play() {
  if (t >= FIM - .05) t = 0;
  playing = true; last = performance.now(); btnPlay.textContent = L.pause;
  if (au) { au.currentTime = t; au.playbackRate = rate; au.muted = cbMudo.checked;
   au.play().then(() => { audioOK = true; au.currentTime = t; }).catch(() => { audioOK = false; }); }
 }
 function pause() { playing = false; if (au) au.pause(); btnPlay.textContent = L.play; salvaHash(); sujo = true; }
 const toggle = () => playing ? pause() : play();
 function quadro(d) { if (playing) pause(); seek((Math.round(t * FPS) + d) / FPS); }
 function irCena(i) { if (i < 0 || i >= cenas.length) return; repCena = i; seek(cenas[i].inicio); }
 const cenaRel = d => irCena(clamp(cenaEm(t) + d, 0, cenas.length - 1));
 function setRep(v) { if (v === 'ab' && (A === null || B === null)) v = 'nada'; rep = v; selRep.value = v; repCena = cenaEm(t); sujo = true; }
 function marca(qual) {
  if (qual === 'A') { A = t; if (B !== null && B <= A) B = null; }
  else { B = t; if (A === null || A >= B) A = cenas[cenaEm(t)].inicio; if (A >= B) A = Math.max(0, B - 1); }
  if (A !== null && B !== null) setRep('ab');
  btnA.classList.toggle('pl-set', A !== null); btnB.classList.toggle('pl-set', B !== null); sujo = true;
 }
 function limpaAB() { A = B = null; btnA.classList.remove('pl-set'); btnB.classList.remove('pl-set'); if (rep === 'ab') setRep('nada'); sujo = true; }
 function cicloRep() { const o = ['nada', 'cena', 'ab', 'tudo']; let i = o.indexOf(rep);
  do { i = (i + 1) % o.length; } while (o[i] === 'ab' && (A === null || B === null)); setRep(o[i]); }
 function vel(d) { const i = clamp(VEL.indexOf(rate) + d, 0, VEL.length - 1); rate = VEL[i]; selVel.value = String(rate); if (au) au.playbackRate = rate; }
 function tela() { if (document.fullscreenElement) document.exitFullscreen(); else if (wrap.requestFullscreen) wrap.requestFullscreen(); }
 function texto() {
  const i = cenaEm(t), c = cenas[i], w = palavraEm(t);
  return `${L.scene} ${i + 1}${c.nome ? ' (' + c.nome + ')' : ''} · ${seg(t)} s · +${seg(t - c.inicio)} s · ${L.frame} ${Math.round(t * FPS)}`
   + (w >= 0 ? ` · ${L.word} "${palavras[w].p.replace(/[^\p{L}\p{N}'-]/gu, '')}"` : '');
 }
 function copiar() {
  const s = texto(), ok = () => { btnCopy.textContent = L.copied; setTimeout(() => { btnCopy.textContent = L.copy; }, 1400); };
  const velho = () => { const a = document.createElement('textarea'); a.value = s; document.body.appendChild(a); a.select();
   try { document.execCommand('copy'); ok(); } catch (e) {} a.remove(); };
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(s).then(ok, velho); else velho();
 }
 const btnDisp = q('[data-a=disp]');
 const rotDisp = () => { btnDisp.textContent = L.disp + ': ' + { auto:L.dAuto, abaixo:L.dBelow, lado:L.dSide }[disp]; };
 function trocaDisp() { disp = DISP[(DISP.indexOf(disp) + 1) % DISP.length]; try { localStorage.setItem('pl-disposicao', disp); } catch (e) {} rotDisp(); fit(); }
 rotDisp();
 const abreAjuda = v => { ajuda.hidden = !v; };
 const marcaCb = (cb, v) => { cb.checked = v; cb.dispatchEvent(new Event('change')); };

 const ACOES = { play:toggle, prev:() => cenaRel(-1), next:() => cenaRel(1), restart:() => irCena(cenaEm(t)),
  back:() => seek(t - 5), fwd:() => seek(t + 5), fprev:() => quadro(-1), fnext:() => quadro(1),
  A:() => marca('A'), B:() => marca('B'), copy:copiar, disp:trocaDisp, full:tela, help:() => abreAjuda(ajuda.hidden) };
 ui.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.c !== undefined) irCena(+b.dataset.c); else if (ACOES[b.dataset.a]) ACOES[b.dataset.a]();
  b.blur();
 });
 ajuda.addEventListener('click', e => { if (e.target === ajuda) abreAjuda(false); });
 wrap.addEventListener('click', toggle);
 selRep.addEventListener('change', () => setRep(selRep.value));
 selVel.addEventListener('change', () => { rate = +selVel.value; if (au) au.playbackRate = rate; });
 cbMudo.addEventListener('change', () => { if (au) au.muted = cbMudo.checked; });
 cbLeg.addEventListener('change', () => { leg = cbLeg.checked; });
 cbSafe.addEventListener('change', () => { safe.style.display = cbSafe.checked ? 'block' : 'none'; });

 // linha do tempo: arrastar para buscar; passar o mouse mostra tempo e cena
 const xParaT = e => { const r = tl.getBoundingClientRect(); return clamp((e.clientX - r.left) / r.width, 0, 1) * D; };
 tl.addEventListener('pointerdown', e => { arrastando = true; tl.setPointerCapture(e.pointerId); seek(xParaT(e)); });
 tl.addEventListener('pointermove', e => {
  const x = xParaT(e); if (arrastando) seek(x);
  const c = cenas[cenaEm(x)];
  tip.style.display = 'block'; tip.style.left = (x / D * 100) + '%';
  tip.textContent = fmt(x) + ' · ' + (cenaEm(x) + 1) + (c.nome ? ' ' + c.nome : '');
 });
 tl.addEventListener('pointerup', () => { arrastando = false; });
 tl.addEventListener('pointerleave', () => { if (!arrastando) tip.style.display = 'none'; });

 addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  const k = e.key;
  if (e.target && e.target.tagName === 'SELECT' && k !== 'Escape') return;
  if (!ajuda.hidden) { if (k === 'Escape' || k === '?' || k === 'h' || k === 'H') { abreAjuda(false); e.preventDefault(); } return; }
  let ok = true;
  switch (k) {
   case ' ': case 'k': case 'K': toggle(); break;
   case 'ArrowLeft': seek(t - 5); break; case 'ArrowRight': seek(t + 5); break;
   case ',': case '<': quadro(-1); break; case '.': case '>': quadro(1); break;
   case '[': cenaRel(-1); break; case ']': cenaRel(1); break;
   case 'r': case 'R': irCena(cenaEm(t)); break;
   case 'Home': seek(0); break; case 'End': seek(FIM); break;
   case 'a': case 'A': marca('A'); break; case 'b': case 'B': marca('B'); break;
   case 'Escape': limpaAB(); break;
   case 'l': case 'L': cicloRep(); break;
   case '-': case '_': vel(-1); break; case '=': case '+': vel(1); break;
   case 'm': case 'M': if (au) marcaCb(cbMudo, !cbMudo.checked); break;
   case 'c': case 'C': marcaCb(cbLeg, !cbLeg.checked); break;
   case 'g': case 'G': marcaCb(cbSafe, !cbSafe.checked); break;
   case 'f': case 'F': tela(); break;
   case 'p': case 'P': copiar(); break;
   case 'd': case 'D': trocaDisp(); break;
   case '?': case 'h': case 'H': abreAjuda(true); break;
   default: if (/^[1-9]$/.test(k)) irCena(+k - 1); else ok = false;
  }
  if (ok) e.preventDefault();
 });

 // ---------- encaixe na janela ----------
 function fit() {
  const fs = document.fullscreenElement === wrap;
  let k, ox = 0, oy = 0;
  if (fs) { k = Math.min(innerWidth / W, innerHeight / H); ox = (innerWidth - W * k) / 2; oy = (innerHeight - H * k) / 2; }
  else {
   const lado = disp === 'lado' || (disp === 'auto' && innerWidth >= 860);
   root.classList.toggle('pl-lado', lado); root.classList.toggle('pl-abaixo', !lado);
   k = lado ? Math.min((innerHeight - 24) / H, (innerWidth - ui.offsetWidth - 52) / W, 1)
            : Math.min(Math.max((innerHeight - ui.offsetHeight - 44) / H, innerHeight * .58 / H), (innerWidth - 24) / W, 1);   // abaixo: o vídeo fica com pelo menos 58% da altura; o resto rola
   k = Math.max(.12, k);
   wrap.style.width = W * k + 'px'; wrap.style.height = H * k + 'px';
  }
  for (const el of [palco, safe]) el.style.transform = `translate(${ox}px,${oy}px) scale(${k})`;
 }
 addEventListener('resize', fit); document.addEventListener('fullscreenchange', fit);

 // ---------- relógio e desenho ----------
 function desenha() {
  if (t !== drawnT || leg !== drawnLeg) { op.renderAt(t, { legenda: leg }); drawnT = t; drawnLeg = leg; sujo = true; }
  if (!sujo) return; sujo = false;
  const i = cenaEm(t), c = cenas[i], p = t / D * 100;
  head.style.left = p + '%'; prog.style.width = p + '%'; tl.setAttribute('aria-valuenow', t.toFixed(2));
  bands.forEach((b, k) => b.classList.toggle('on', k === i)); btnCena.forEach((b, k) => b.classList.toggle('on', k === i));
  elT.textContent = fmt(t);
  elTC.textContent = `${L.scene} ${i + 1} +${fmt(t - c.inicio)} · ${L.frame} ${Math.round(t * FPS)}`;
  elAgC.textContent = `${L.scene} ${i + 1}${c.nome ? ' · ' + c.nome : ''}`;
  const lg = tm.legendaEm(t);
  elAgL.innerHTML = lg ? lg.palavras.map(w => w.on ? `<b>${esc(w.p)}</b>` : esc(w.p)).join(' ') : '&nbsp;';
  if (A !== null && B !== null) { abEl.style.display = 'block'; abEl.style.left = A / D * 100 + '%'; abEl.style.width = (B - A) / D * 100 + '%'; }
  else if (A !== null) { abEl.style.display = 'block'; abEl.style.left = A / D * 100 + '%'; abEl.style.width = '2px'; }
  else abEl.style.display = 'none';
 }
 function tick(now) {
  if (playing) {
   // o áudio é o relógio; se ele se afastar do esperado (busca recusada pelo servidor, áudio mais curto), vale o relógio interno
   const tc = t + (now - last) / 1000 * rate;
   if (au && audioOK && !au.paused && Math.abs(au.currentTime - tc) < .25) t = au.currentTime;
   else { t = tc; if (au && audioOK && !au.paused && !au.ended) au.currentTime = tc; }
   last = now;
   let lo = null, hi = null;
   if (rep === 'cena') { lo = cenas[repCena].inicio; hi = cenas[repCena].fim; }
   else if (rep === 'ab' && A !== null && B !== null) { lo = A; hi = B; }
   else if (rep === 'tudo') { lo = 0; hi = FIM; }
   if (hi !== null && t >= hi) seek(lo);
   else if (t >= FIM) { t = FIM; pause(); }
  }
  desenha();
  requestAnimationFrame(tick);
 }

 const inicio = () => {
  fit();
  const h = location.hash, mt = h.match(/t=([\d.]+)/), mc = h.match(/cena=(\d+)/);
  if (mt) seek(+mt[1]); else if (mc) irCena(+mc[1] - 1);
  requestAnimationFrame(tick);
 };
 fontesProntas().then(inicio, inicio);

 return { seek, play, pause, tempo: () => t, cena: () => cenaEm(t) };
}

global.Player = { montar, tempos, textos: TXT, mat: { clamp, lerp, ease, eIn, eOut, mix, rng } };
})(window);
