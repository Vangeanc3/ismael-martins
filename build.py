#!/usr/bin/env python3
"""Gera o site (pasta docs/) a partir dos arquivos .md.

  python3 build.py

Antes (só na primeira vez): pip3 install markdown
Opções no topo de cada arquivo .md (todas opcionais):
  titulo: ...         título (senão usa o primeiro # do texto)
  descricao: ...      frase que aparece no cartão
  tipo: linha         mostra a seção "Linha do tempo" como uma linha do tempo visual
  destaque: sim       aparece em destaque na capa
  senha: sim          conteúdo pesado: o texto é criptografado e só abre com a senha
                      (a senha é pedida na hora do build, ou vem de SENHA_SITE; ela NÃO fica salva em arquivo)
"""
import sys, re, html, shutil, os, base64, getpass
from pathlib import Path
import markdown

RAIZ = Path(__file__).parent
SAIDA = RAIZ / "docs"
SECOES = [
    ("diario", "Diário", "O que aconteceu, ano a ano.", "Comece por um ano e conte do seu jeito."),
    ("artigos", "Artigos", "Textos para pensar a fundo.", "Ideias e reflexões que eu quero guardar. Ainda não escrevi nenhum."),
    ("historias", "Histórias", "Momentos contados com detalhe.", "As histórias que fizeram quem eu sou. Ainda não escrevi nenhuma."),
    ("dicas", "Dicas", "Conselhos de mim para mim.", "O que fazer e o que não fazer."),
    ("saude", "Saúde e treino", "Treino, saúde e as minhas dúvidas.", "O que eu aprendo sobre treino e saúde."),
    ("organizacao", "Organização", "Dinheiro e rotina, tudo no lugar.", "Como eu organizo o meu dinheiro e a minha semana."),
    ("objetivos", "Objetivos", "O que eu quero conquistar, e se eu consegui.", "Meus objetivos e o resultado de cada um."),
]
MESES = ["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"]

CSS = r"""
:root{--bg:#fbf8f3;--bg2:#f3ece1;--fg:#2a2420;--mut:#7d7167;--ac:#c2542d;--ac2:#e9a46a;--card:#fffdf9;--bd:#eadfce;--sh:0 1px 2px rgba(60,40,20,.05),0 10px 30px -12px rgba(60,40,20,.18)}
@media(prefers-color-scheme:dark){:root{--bg:#161311;--bg2:#1d1916;--fg:#efe8de;--mut:#a0958a;--ac:#f0905f;--ac2:#b6623a;--card:#201c19;--bd:#322b25;--sh:0 1px 2px rgba(0,0,0,.3),0 14px 34px -14px rgba(0,0,0,.6)}}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--fg);font:18px/1.75 'Newsreader','Georgia',serif;-webkit-font-smoothing:antialiased}
h1,h2,h3,.display{font-family:'Fraunces','Georgia',serif;font-weight:600;letter-spacing:-.015em;line-height:1.15}
.ui,nav,.pill,.eyebrow,footer{font-family:'Inter',system-ui,-apple-system,sans-serif}
a{color:var(--ac)}
.wrap{max-width:62rem;margin:auto;padding:0 1.4rem}
.top{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--bd)}
.top nav{max-width:62rem;margin:auto;padding:.85rem 1.4rem;display:flex;gap:1.4rem;align-items:center;font-size:.92rem}
.top nav a{color:var(--mut);text-decoration:none;font-weight:500}.top nav a:hover{color:var(--ac)}
.top nav .logo{font:600 1.25rem 'Fraunces',Georgia,serif;color:var(--fg);margin-right:auto}
.top nav .logo span{color:var(--ac)}
@media(max-width:560px){.top nav{gap:.9rem;font-size:.82rem;flex-wrap:wrap}.top nav .logo{width:100%}}
/* capa */
.hero{position:relative;overflow:hidden;padding:5.5rem 0 4rem;background:radial-gradient(60rem 28rem at 85% -10%,color-mix(in srgb,var(--ac2) 35%,transparent),transparent 70%),radial-gradient(40rem 22rem at -5% 20%,color-mix(in srgb,var(--ac) 18%,transparent),transparent 70%)}
.eyebrow{text-transform:uppercase;letter-spacing:.16em;font-size:.74rem;color:var(--ac);font-weight:600;margin:0 0 1rem}
.hero h1{font-size:clamp(2.8rem,8vw,5.2rem);margin:0 0 1rem;max-width:12ch}
.hero h1 em{font-style:italic;color:var(--ac);font-weight:500}
.hero p.lead{font-size:1.3rem;color:var(--mut);max-width:34rem;margin:0}
.hero .cta{margin-top:2rem;display:flex;gap:.8rem;flex-wrap:wrap}
.btn{display:inline-block;padding:.75rem 1.3rem;border-radius:999px;font:600 .92rem 'Inter',system-ui,sans-serif;text-decoration:none;background:var(--ac);color:#fff}
.btn.sec{background:transparent;color:var(--fg);border:1px solid var(--bd)}.btn:hover{filter:brightness(1.07)}
section.bloco{padding:2.6rem 0}
.bloco h2{font-size:1.9rem;margin:0 0 .3rem}.bloco .sub{color:var(--mut);margin:0 0 1.5rem}
/* destaque */
.destaque{display:block;text-decoration:none;color:var(--fg);border-radius:26px;padding:2.4rem;background:linear-gradient(135deg,color-mix(in srgb,var(--ac) 16%,var(--card)),var(--card));border:1px solid var(--bd);box-shadow:var(--sh);transition:transform .25s}
.destaque:hover{transform:translateY(-3px)}.destaque h3{font-size:clamp(1.7rem,4vw,2.5rem);margin:.2rem 0 .6rem}.destaque p{margin:0;color:var(--mut);max-width:36rem}
.destaque .seta{display:inline-block;margin-top:1.1rem;font:600 .9rem 'Inter',sans-serif;color:var(--ac)}
/* cartões */
.grade{display:grid;gap:1rem;grid-template-columns:repeat(auto-fill,minmax(15rem,1fr))}
.card{display:flex;flex-direction:column;gap:.35rem;text-decoration:none;color:var(--fg);background:var(--card);border:1px solid var(--bd);border-radius:20px;padding:1.4rem;box-shadow:var(--sh);transition:transform .22s,border-color .22s}
.card:hover{transform:translateY(-3px);border-color:var(--ac)}
.card .ano{font:600 2.3rem 'Fraunces',Georgia,serif;color:var(--ac);line-height:1}
.card h3{margin:.2rem 0 0;font-size:1.3rem}.card p{margin:0;color:var(--mut);font-size:.98rem;line-height:1.5}
.card.vazio{background:transparent;border-style:dashed;box-shadow:none}.card.vazio .ano{color:var(--mut);opacity:.55}
.pill{align-self:flex-start;font-size:.72rem;font-weight:600;padding:.2rem .6rem;border-radius:999px;background:var(--bg2);color:var(--mut)}
.convite{border:1.5px dashed var(--bd);border-radius:20px;padding:1.6rem;color:var(--mut);text-align:center}
.convite strong{display:block;color:var(--fg);font:600 1.15rem 'Fraunces',serif;margin-bottom:.3rem}
/* páginas */
.cab{padding:3.2rem 0 1.6rem;border-bottom:1px solid var(--bd);margin-bottom:2rem;background:radial-gradient(36rem 14rem at 90% 0,color-mix(in srgb,var(--ac2) 22%,transparent),transparent 70%)}
.cab h1{font-size:clamp(2.2rem,6vw,3.6rem);margin:0}.cab p{color:var(--mut);margin:.7rem 0 0;font-size:1.15rem}
.cab .voltar{font:500 .85rem 'Inter',sans-serif;text-decoration:none;color:var(--mut)}
article{max-width:40rem;margin:0 auto 4rem}
article h1{display:none}
article h2{font-size:1.7rem;margin:2.4em 0 .6em}article h3{font-size:1.3rem}
article blockquote{margin:1.6em 0;padding:.9rem 1.3rem;border-left:3px solid var(--ac);background:var(--bg2);border-radius:0 14px 14px 0;color:var(--mut)}
article blockquote p{margin:.2em 0}
article ul{padding-left:1.2rem}article li{margin:.35em 0}article li::marker{color:var(--ac)}
article em{color:var(--mut)}
.mini{font:600 .8rem 'Inter',sans-serif;text-transform:uppercase;letter-spacing:.12em;color:var(--mut);margin:3rem 0 1rem}
/* linha do tempo */
.tl{position:relative;margin:1.6rem 0 2rem;padding-left:2.2rem}
.tl::before{content:"";position:absolute;left:.55rem;top:.4rem;bottom:.4rem;width:2px;background:linear-gradient(var(--ac),var(--bd))}
.tl-item{position:relative;background:var(--card);border:1px solid var(--bd);border-radius:18px;padding:1.1rem 1.3rem;margin:0 0 1rem;box-shadow:var(--sh)}
.tl-item::before{content:"";position:absolute;left:-2.03rem;top:1.45rem;width:.9rem;height:.9rem;border-radius:50%;background:var(--ac);border:3px solid var(--bg)}
.tl-item h3{margin:0 0 .4rem;font-size:1.15rem;text-transform:capitalize}
.tl-item ul{margin:.2rem 0 .4rem}.tl-item p{margin:.3rem 0}
.tl-item.vazio{background:transparent;border-style:dashed;box-shadow:none;padding:.8rem 1.3rem}
.tl-item.vazio::before{background:var(--bg);border:2px solid var(--bd)}.tl-item.vazio h3{margin:0;color:var(--mut);font-size:1rem}
.tl-item.vazio p{display:none}
.tl-item p>em:only-child{font-size:.92rem}
.reflexoes ul{list-style:none;padding:0;display:grid;gap:.7rem}
.reflexoes li{position:relative;margin:0;background:var(--card);border:1px solid var(--bd);border-radius:16px;padding:1rem 1.2rem;box-shadow:var(--sh);transition:transform .2s,border-color .2s}
.reflexoes li:hover{transform:translateY(-2px);border-color:var(--ac)}
.reflexoes li a{font:600 1.05rem 'Fraunces',Georgia,serif;text-decoration:none;color:var(--fg)}
.reflexoes li a::after{content:"";position:absolute;inset:0}
.reflexoes li::after{content:"→";position:absolute;right:1.1rem;top:1rem;color:var(--ac);font-family:'Inter',sans-serif}
.reflexoes li{padding-right:2.6rem}
/* lista de entradas */
.entradas{display:grid;gap:.7rem;margin:1rem 0}
.entrada{display:flex;justify-content:space-between;gap:1rem;text-decoration:none;color:var(--fg);background:var(--card);border:1px solid var(--bd);border-radius:14px;padding:.85rem 1.1rem}
.entrada:hover{border-color:var(--ac)}.entrada small{font:500 .8rem 'Inter',sans-serif;color:var(--mut);white-space:nowrap}
.cofre{background:var(--card);border:1px solid var(--bd);border-radius:18px;padding:1.6rem;margin:2rem 0;text-align:center}
.cofre input{font:inherit;padding:.6rem .9rem;border-radius:999px;border:1px solid var(--bd);background:var(--bg);color:var(--fg);margin:.4rem 0}
.cofre button{border:0;cursor:pointer}.cofre .erro{color:var(--ac);min-height:1.4em;margin:.2rem 0 0;font:500 .9rem 'Inter',sans-serif}
/* organização: tabelas, painéis e barras */
table{width:100%;border-collapse:separate;border-spacing:0;margin:1.2rem 0;background:var(--card);border:1px solid var(--bd);border-radius:14px;overflow:hidden;font-size:.95rem}
th,td{padding:.6rem .9rem;text-align:left;border-bottom:1px solid var(--bd)}th{font:600 .8rem 'Inter',sans-serif;text-transform:uppercase;letter-spacing:.04em;color:var(--mut);background:var(--bg2)}tr:last-child td{border-bottom:0}
.painel{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.8rem;margin:1.5rem 0}
.num{background:var(--card);border:1px solid var(--bd);border-radius:16px;padding:1rem 1.1rem;box-shadow:var(--sh)}
.num small{display:block;font:600 .75rem 'Inter',sans-serif;text-transform:uppercase;letter-spacing:.05em;color:var(--mut)}
.num b{display:block;font:600 1.4rem 'Fraunces',serif;white-space:nowrap;color:var(--fg);margin:.2rem 0}.num span{font-size:.85rem;color:var(--mut)}
.num.alerta b{color:var(--ac)}
.barra{display:flex;height:46px;border-radius:14px;overflow:hidden;margin:1.4rem 0 .6rem;box-shadow:var(--sh)}
.barra div{display:flex;align-items:center;justify-content:center;color:#fff;font:600 .85rem 'Inter',sans-serif}
.c1{background:#5b7f6e}.c2{background:#c2542d}.c3{background:#d99a3d}.c4{background:#7a6aa8}
.legenda{display:grid;gap:.5rem;margin:.4rem 0 1.6rem;padding:0;list-style:none}
.legenda li{display:flex;align-items:center;gap:.6rem;background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:.55rem .9rem}
.legenda i{width:14px;height:14px;border-radius:4px;flex:none}.legenda b{margin-left:auto;font-family:'Inter',sans-serif;white-space:nowrap}
.dia{display:grid;gap:.5rem;margin:1.4rem 0}
.dia .bloco{display:grid;grid-template-columns:6.5rem 1fr;gap:.9rem;align-items:center;background:var(--card);border:1px solid var(--bd);border-left:6px solid var(--c,var(--ac));border-radius:12px;padding:.7rem 1rem}
.dia .bloco small{font:600 .85rem 'Inter',sans-serif;color:var(--mut)}.dia .bloco b{font-weight:600}
.semana{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:.8rem;margin:1.4rem 0}
.semana div{background:var(--card);border:1px solid var(--bd);border-radius:16px;padding:1rem 1.1rem}
.semana h4{margin:0 0 .4rem;font-family:'Fraunces',serif}.semana p{margin:.2rem 0;font-size:.95rem}
.cartoes{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:.9rem;margin:2rem 0}
.cartao{display:block;width:100%;text-align:left;font:inherit;color:inherit;position:relative;cursor:pointer;padding:1.1rem 2.6rem 1.1rem 1.2rem;background:var(--card);border:1px solid var(--bd);border-radius:18px;box-shadow:var(--sh);transition:border-color .2s,transform .2s}
.cartao:hover{border-color:var(--ac);transform:translateY(-2px)}
.cartao b,.modal header b{display:block;font:600 1.15rem 'Fraunces',serif}.cartao small,.modal header small{display:block;color:var(--mut);font-size:.9rem;margin-top:.25rem}
.cartao i{position:absolute;right:1rem;top:1rem;font:600 1.3rem 'Inter',sans-serif;font-style:normal;color:var(--ac)}
.modal{width:min(720px,calc(100vw - 1.5rem));max-height:88vh;padding:0;border:1px solid var(--bd);border-radius:20px;background:var(--card);color:var(--fg);box-shadow:0 30px 80px -20px rgba(0,0,0,.45);overscroll-behavior:contain}
.modal::backdrop{background:rgba(30,20,14,.55);backdrop-filter:blur(3px)}
.modal header{position:sticky;top:0;z-index:1;display:flex;justify-content:space-between;align-items:flex-start;gap:1rem;padding:1.1rem 1.3rem;background:var(--card);border-bottom:1px solid var(--bd)}
.modal .fechar{flex:none;width:2.2rem;height:2.2rem;border-radius:999px;border:1px solid var(--bd);background:var(--bg);color:var(--fg);font:600 1.3rem 'Inter',sans-serif;line-height:1;cursor:pointer}
.modal .dentro{padding:0 1.3rem 1.2rem}
body:has(.modal[open]){overflow:hidden}
.potes{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:.7rem;margin:1.6rem 0 2rem}
.pote{position:relative;background:var(--card);border:1px solid var(--bd);border-radius:18px;padding:1rem .95rem 1.05rem;box-shadow:var(--sh);overflow:hidden}
.pote::before{content:"";position:absolute;inset:0 0 auto 0;height:4px;background:var(--c)}
.pote .topo{display:flex;justify-content:space-between;align-items:center;margin-bottom:.7rem}
.pote .ic{width:2.4rem;height:2.4rem;border-radius:12px;display:grid;place-items:center;font-size:1.2rem;background:color-mix(in srgb,var(--c) 14%,transparent)}
.pote .pct{font:600 .75rem 'Inter',sans-serif;color:var(--c);background:color-mix(in srgb,var(--c) 12%,transparent);padding:.2rem .55rem;border-radius:999px}
.pote small{display:block;font:600 .75rem 'Inter',sans-serif;text-transform:uppercase;letter-spacing:.05em;color:var(--mut)}
.pote b{display:block;font:600 1.45rem 'Fraunces',serif;margin:.15rem 0 .1rem;white-space:nowrap}
.pote p{margin:0 0 .8rem;font-size:.9rem;color:var(--mut);line-height:1.35}
.pote .trilho{height:6px;border-radius:999px;background:var(--bg2)}.pote .trilho i{display:block;height:100%;border-radius:999px;background:var(--c)}
@media(min-width:760px){.potes{grid-template-columns:repeat(5,minmax(0,1fr));margin-bottom:1rem}
article:has(.cartoes){max-width:none}.cartoes{grid-template-columns:repeat(5,minmax(0,1fr));gap:.7rem;margin:1rem 0 2rem}.cartao{display:flex;flex-direction:column;justify-content:flex-start;padding:1rem 1.8rem 1rem 1rem}.cartao small{line-height:1.45}
.potes .pote{display:flex;flex-direction:column;padding:.95rem .85rem 1rem}.potes .pote p{flex:1}.potes .pote small{min-height:2.6em;font-size:.7rem}}
@media(max-width:759px){.potes{grid-template-columns:repeat(2,minmax(0,1fr))}.potes .pote:last-child:nth-child(odd){grid-column:1/-1}}
div.mini{display:grid;gap:0;margin:1rem 0 1.2rem;border:1px solid var(--bd);border-radius:14px;overflow:hidden;background:var(--bg)}
div.mini div{display:flex;justify-content:space-between;padding:.6rem .95rem;border-bottom:1px solid var(--bd)}div.mini div:last-child{border-bottom:0}
div.mini b{font-family:'Inter',sans-serif}div.mini .total{background:var(--bg2);font-weight:600}
div.sec{display:flex;align-items:baseline;gap:.7rem;margin:2.8rem 0 1rem;padding-bottom:.6rem;border-bottom:2px solid var(--fg);font:600 1.35rem 'Fraunces',serif}
div.sec span{margin-left:auto;font:500 .8rem 'Inter',sans-serif;color:var(--mut)}
.gastos{display:grid;grid-template-columns:2fr 3fr;border-radius:16px;overflow:hidden;background:var(--bg2)}
.gtotal{padding:1.6rem 1.8rem;background:var(--ac);color:#fff;display:flex;flex-direction:column;justify-content:center}
.gtotal small{font:600 .8rem 'Inter',sans-serif;text-transform:uppercase;letter-spacing:.06em}.gtotal b{font:600 3.2rem 'Fraunces',serif;line-height:1.1;color:#fff}.gtotal p{margin:0;opacity:.9}
.gastos ul{list-style:none;margin:0;padding:.6rem 1.6rem}.gastos li{display:flex;justify-content:space-between;gap:1rem;margin:0;padding:.65rem 0;border-bottom:1px solid var(--bd)}
.gastos li:last-child{border-bottom:0}.gastos li::before,.gastos li::marker{content:none}.gastos li b{font-family:'Inter',sans-serif;white-space:nowrap}
.gastos em{font:500 .75rem 'Inter',sans-serif;color:var(--mut);font-style:normal;margin-left:.4rem}
.faixa{display:grid;grid-template-columns:repeat(2,1fr);margin-top:1.2rem}
.faixa>div{padding:.2rem 1.1rem;border-left:4px solid var(--c)}
.faixa small{display:block;font:600 .72rem 'Inter',sans-serif;text-transform:uppercase;letter-spacing:.05em;color:var(--mut)}.faixa b{display:block;font:600 1.6rem 'Fraunces',serif}.faixa p{margin:0;font-size:.9rem;color:var(--mut);line-height:1.35}
ol.passos{display:grid;grid-template-columns:repeat(4,1fr);gap:1.4rem;list-style:none;padding:0;margin:0;counter-reset:p}
ol.passos li{counter-increment:p;margin:0;padding:0}ol.passos li::before{content:counter(p);position:static;display:grid;place-items:center;width:2rem;height:2rem;border-radius:999px;background:var(--fg);color:var(--bg);font:600 .9rem 'Inter',sans-serif;margin-bottom:.6rem}
ol.passos b{display:block;line-height:1.3}ol.passos p{margin:.3rem 0 0;font-size:.95rem;color:var(--mut);line-height:1.45}
.nota{font-size:.95rem;color:var(--mut);margin:1.2rem 0 0}
@media(max-width:759px){.gastos{grid-template-columns:1fr}.faixa,ol.passos{grid-template-columns:repeat(2,1fr);gap:1rem}}
article:has(.cartoes) .cartoes{grid-template-columns:repeat(auto-fit,minmax(215px,1fr));margin:0 0 2rem}
article:has(.cartoes) .cartao{box-shadow:none;border-radius:12px;padding:.85rem 2.2rem .85rem 1rem;justify-content:center}
.cartao b{font-size:1rem}.cartao small{font-size:.82rem}
article:has(.cartoes) .cartao i{content:"";top:50%;transform:translateY(-50%);font-size:0}
article:has(.cartoes) .cartao i::after{content:"›";font:600 1.6rem 'Inter',sans-serif;color:var(--ac)}
.gastos>ul>li{padding:0}.gastos li button{display:flex;align-items:center;gap:.8rem;width:100%;padding:.55rem .2rem;background:none;border:0;font:inherit;color:inherit;text-align:left;cursor:pointer}
.gastos li button span{margin-right:auto}.gastos li button i{font:600 1.4rem 'Inter',sans-serif;font-style:normal;color:var(--ac)}.gastos li button:hover span{color:var(--ac)}
.metas{display:grid;grid-template-columns:repeat(4,1fr);border:1px solid var(--bd);border-radius:14px;overflow:hidden;background:var(--card)}
.meta{position:relative;text-align:left;font:inherit;color:inherit;background:none;border:0;border-left:1px solid var(--bd);padding:1rem 1.1rem;cursor:pointer}.meta:first-child{border-left:0}.meta:hover{background:var(--bg2)}
.meta small{display:block;font:600 .75rem 'Inter',sans-serif;text-transform:uppercase;letter-spacing:.06em;color:var(--ac)}.meta b{display:block;line-height:1.3;margin:.25rem 0}.meta span{font:600 1.35rem 'Fraunces',serif}.meta i{position:absolute;right:.8rem;top:.8rem;font:600 1.4rem 'Inter',sans-serif;font-style:normal;color:var(--ac)}
.meta.ano{display:flex;align-items:center;gap:1rem;width:100%;margin-top:.8rem;border:1px solid var(--bd);border-radius:14px;background:var(--card);padding:.8rem 1.1rem}.meta.ano b{margin:0 auto 0 0}.meta.ano i{position:static}
.modal table{font-size:.9rem}
@media(max-width:759px){.metas{grid-template-columns:repeat(2,1fr)}}
footer{text-align:center;color:var(--mut);font-size:.85rem;padding:3rem 1rem}
.aviso{background:var(--ac);color:#fff;text-align:center;font:600 .8rem 'Inter',sans-serif;padding:.4rem}
"""


ITER = 200000
_senha = None

def desc(meta, padrao=""):
    if meta.get("senha", "").lower() in ("sim", "s", "true"):
        return "Conteúdo pesado, protegido por senha."
    return meta.get("descricao", padrao)

def proteger(meta, corpo):
    """Se a página tiver 'senha: sim', criptografa o texto (AES-GCM) e deixa só um cadeado na página."""
    global _senha
    if meta.get("senha", "").lower() not in ("sim", "s", "true"):
        return corpo
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    if _senha is None:
        _senha = os.environ.get("SENHA_SITE") or getpass.getpass("Senha das páginas protegidas: ")
    salt, iv = os.urandom(16), os.urandom(12)
    chave = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(_senha.encode())
    dados = base64.b64encode(salt + iv + AESGCM(chave).encrypt(iv, corpo.encode(), None)).decode()
    js = """(async()=>{const el=document.querySelector('.cofre');const d=Uint8Array.from(atob(el.dataset.c),c=>c.charCodeAt(0));
const salt=d.slice(0,16),iv=d.slice(16,28),ct=d.slice(28);const f=el.querySelector('form'),er=el.querySelector('.erro');
async function abrir(s){const k0=await crypto.subtle.importKey('raw',new TextEncoder().encode(s),'PBKDF2',false,['deriveKey']);
const k=await crypto.subtle.deriveKey({name:'PBKDF2',salt,iterations:%d,hash:'SHA-256'},k0,{name:'AES-GCM',length:256},false,['decrypt']);
const pt=await crypto.subtle.decrypt({name:'AES-GCM',iv},k,ct);sessionStorage.setItem('s',s);el.outerHTML=new TextDecoder().decode(pt);}
f.addEventListener('submit',async e=>{e.preventDefault();er.textContent='';try{await abrir(f.s.value)}catch(x){er.textContent='Senha incorreta.'}});
const s=sessionStorage.getItem('s');if(s){try{await abrir(s)}catch(x){}}})();""" % ITER
    return (f'<div class="cofre" data-c="{dados}"><p><strong>Este conteúdo é pesado e está protegido por senha.</strong></p>'
            f'<form><input type="password" name="s" placeholder="Senha" autocomplete="off" autofocus> <button class="btn" type="submit">Abrir</button></form>'
            f'<p class="erro"></p></div><script>{js}</script>')

def ler(p):
    t = p.read_text(encoding="utf-8")
    meta = {}
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
    if m:
        for l in m.group(1).splitlines():
            if ":" in l:
                k, v = l.split(":", 1); meta[k.strip()] = v.strip()
        t = t[m.end():]
    h = re.search(r"^# (.+)$", t, re.M)
    titulo = meta.get("titulo") or (h.group(1) if h else p.stem)
    return meta, t, titulo

def esc(s): return html.escape(s)

def arquivos(h):
    """Links para pastas viram links para o index.html (funciona abrindo direto do disco)."""
    h = re.sub(r'href="([^"#:]*/)"', r'href="\1index.html"', h)
    return h.replace('href=""', 'href="index.html"')

def pagina(titulo, corpo, prof=0):
    pre = "../" * prof
    links = "".join(f'<a href="{pre}{s}/">{n}</a>' for s, n, _, _ in SECOES)
    aviso = ""
    return arquivos(f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#c2542d">
<title>{esc(titulo)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,600;1,9..144,500&family=Inter:wght@500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}estilo.css"></head><body>{aviso}
<header class="top"><nav><a class="logo" href="{pre}">Minha <span>vida</span></a>{links}</nav></header>
{corpo}
<footer>Escrito por mim, para mim.</footer></body></html>""")

def cabecalho(titulo, sub="", voltar=None):
    v = f'<a class="voltar" href="{voltar[0]}">← {esc(voltar[1])}</a><br><br>' if voltar else ""
    s = f"<p>{esc(sub)}</p>" if sub else ""
    return f'<div class="cab"><div class="wrap">{v}<h1>{esc(titulo)}</h1>{s}</div></div>'

def cartoes(corpo):
    """Transforma cada <h2> em um cartão que abre uma janela (modal)."""
    partes = re.split(r'(?=<h2)', corpo)
    topo, cards = partes[0], []
    for n, p in enumerate(partes[1:]):
        m = re.match(r'<h2[^>]*>(.*?)</h2>(.*)', p, re.S)
        if not m: topo += p; continue
        titulo, sub = (m.group(1).split(" · ", 1) + [""])[:2]
        cards.append(f'<button type="button" class="cartao" data-m="m{n}"><b>{titulo}</b><small>{sub}</small><i>+</i></button>'
                     f'<dialog class="modal" id="m{n}" aria-label="{re.sub("<[^>]+>", "", titulo)}"><header><div><b>{titulo}</b><small>{sub}</small></div>'
                     f'<button type="button" class="fechar" aria-label="Fechar">×</button></header><div class="dentro">{m.group(2)}</div></dialog>')
    js = ("<script>document.querySelectorAll('[data-m]').forEach(function(c){var d=document.getElementById(c.dataset.m);"
          "c.addEventListener('click',function(){d.showModal();d.scrollTop=0});"
          "d.querySelector('.fechar').addEventListener('click',function(){d.close()});"
          "d.addEventListener('click',function(e){if(e.target===d)d.close()})})</script>")
    return topo + '<div class="cartoes">' + "".join(cards) + '</div>' + js


def linha_do_tempo(corpo):
    """Transforma os <h3> da seção 'Linha do tempo' em cartões numa linha vertical."""
    m = re.search(r'(<h2[^>]*>Linha do tempo</h2>)(.*?)(?=<h2|\Z)', corpo, re.S)
    if not m: return corpo
    partes = re.split(r'(?=<h3)', m.group(2))
    itens = []
    for p in partes:
        if not p.strip().startswith("<h3"): continue
        miolo = re.sub(r'^<h3[^>]*>.*?</h3>', '', p, flags=re.S)
        vazio = re.fullmatch(r'\s*<p><em>[^<]*</em></p>\s*', miolo) is not None
        itens.append(f'<div class="tl-item{" vazio" if vazio else ""}">{p}</div>')
    novo = m.group(1) + '<div class="tl">' + "".join(itens) + "</div>"
    return corpo[:m.start()] + novo + corpo[m.end():]

def excerto(texto):
    m = re.search(r"## O que aconteceu\s*\n(.*?)(?=\n## |\Z)", texto, re.S)
    if not m: return ""
    for l in m.group(1).splitlines():
        l = l.strip()
        if l.startswith("- "):
            return re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", l[2:]).split(". ")[0].rstrip(".") + "."
    return ""

def data_bonita(nome):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", nome)
    return f"{int(m.group(3))} de {MESES[int(m.group(2))-1]}" if m else ""

def main():
    if SAIDA.exists():
        try:
            shutil.rmtree(SAIDA)
        except PermissionError:
            print("Aviso: não consegui apagar docs/ antes; vou só sobrescrever os arquivos.")
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "estilo.css").write_text(CSS, encoding="utf-8")
    (SAIDA / ".nojekyll").write_text("")
    md = markdown.Markdown(extensions=["extra", "sane_lists"])
    def render(t):
        md.reset(); return re.sub(r'href="([^"#:]+)\.md"', r'href="\1.html"', md.convert(t))

    destaques, contagem, cartoes_secao = [], {}, {}
    anos = {}

    # ---- diário: uma página por ano
    for pasta_ano in sorted((RAIZ / "diario").iterdir()):
        if not (pasta_ano.is_dir() and pasta_ano.name.isdigit()): continue
        ano = pasta_ano.name
        resumo_txt, resumo_meta, entradas, outras = "", {}, [], []
        for p in sorted(pasta_ano.glob("*.md")):
            meta, texto, titulo = ler(p)
            if p.name == "resumo.md":
                resumo_meta, resumo_txt = meta, texto; continue
            destino = SAIDA / "diario" / ano / (p.stem + ".html")
            destino.parent.mkdir(parents=True, exist_ok=True)
            corpo = render(texto)
            if meta.get("tipo") == "linha": corpo = linha_do_tempo(corpo)
            if meta.get("tipo") == "cartoes": corpo = cartoes(corpo)
            d = data_bonita(p.name)
            destino.write_text(pagina(titulo, cabecalho(titulo, desc(meta, d), (f"./", f"Diário de {ano}")) + f'<div class="wrap"><article>{proteger(meta, corpo)}</article></div>', 2), encoding="utf-8")
            item = (p.stem + ".html", titulo, desc(meta), d)
            (outras if not re.match(r"\d{4}-\d{2}-\d{2}", p.name) else entradas).append(item)
            if meta.get("destaque", "").lower() in ("sim", "s", "true"):
                destaques.append((f"diario/{ano}/{p.stem}.html", titulo, desc(meta), "Diário · " + ano))
        ex = excerto(resumo_txt)
        anos[ano] = ex
        corpo = render(resumo_txt) if resumo_txt else ""
        extra = ""
        if outras:
            extra += '<p class="mini">Histórias deste ano</p><div class="grade">' + "".join(
                f'<a class="card" href="{u}"><h3>{esc(t)}</h3><p>{esc(d or "Ler")}</p></a>' for u, t, d, _ in outras) + "</div>"
        if entradas:
            extra += '<p class="mini">Entradas</p><div class="entradas">' + "".join(
                f'<a class="entrada" href="{u}"><span>{esc(t)}</span><small>{esc(d)}</small></a>' for u, t, _, d in entradas) + "</div>"
        sub = ex or "Um ano ainda em branco, esperando eu contar."
        (SAIDA / "diario" / ano).mkdir(parents=True, exist_ok=True)
        (SAIDA / "diario" / ano / "index.html").write_text(pagina(f"Diário de {ano}",
            cabecalho(ano, sub, ("../", "Diário")) + f'<div class="wrap"><article>{corpo}{extra}</article></div>', 2), encoding="utf-8")

    cards = ""
    for ano in sorted(anos, reverse=True):
        ex = anos[ano]
        cards += (f'<a class="card{"" if ex else " vazio"}" href="{ano}/"><span class="ano">{ano}</span>'
                  f'<p>{esc(ex) if ex else "Ainda em branco."}</p></a>')
    (SAIDA / "diario").mkdir(exist_ok=True)
    (SAIDA / "diario" / "index.html").write_text(pagina("Diário",
        cabecalho("Diário", "O que aconteceu, ano a ano.") + f'<div class="wrap"><div class="grade">{cards}</div><p></p></div>', 1), encoding="utf-8")
    contagem["diario"] = sum(1 for v in anos.values() if v)

    # ---- artigos, histórias, dicas
    for pasta, nome, sub, convite in SECOES[1:]:
        itens = []
        for p in sorted((RAIZ / pasta).rglob("*.md")):
            meta, texto, titulo = ler(p)
            corpo = render(texto)
            if meta.get("tipo") == "linha": corpo = linha_do_tempo(corpo)
            if meta.get("tipo") == "cartoes": corpo = cartoes(corpo)
            rel = p.relative_to(RAIZ / pasta)
            destino = SAIDA / pasta / rel.with_suffix(".html")
            destino.parent.mkdir(parents=True, exist_ok=True)
            sub_pagina = len(rel.parts) > 1
            voltar = (f"../{rel.parts[0]}.html", "Voltar ao artigo") if sub_pagina else ("./", nome)
            destino.write_text(pagina(titulo,
                cabecalho(titulo, desc(meta), voltar) + f'<div class="wrap"><article>{proteger(meta, corpo)}</article></div>', len(rel.parts)), encoding="utf-8")
            if sub_pagina: continue
            itens.append((f"{p.stem}.html", titulo, desc(meta)))
            if meta.get("destaque", "").lower() in ("sim", "s", "true"):
                destaques.append((f"{pasta}/{p.stem}.html", titulo, desc(meta), nome))
        contagem[pasta] = len(itens)
        cartoes_secao[pasta] = itens
        if itens:
            g = '<div class="grade">' + "".join(f'<a class="card" href="{u}"><h3>{esc(t)}</h3><p>{esc(d or "Ler")}</p></a>' for u, t, d in itens) + "</div>"
        else:
            g = f'<div class="convite"><strong>Ainda não tem nada aqui</strong>{esc(convite)}</div>'
        (SAIDA / pasta).mkdir(exist_ok=True)
        (SAIDA / pasta / "index.html").write_text(pagina(nome, cabecalho(nome, sub) + f'<div class="wrap">{g}</div>', 1), encoding="utf-8")

    # ---- capa
    dest = "".join(f'<a class="destaque" href="{u}"><p class="eyebrow">{esc(k)}</p><h3>{esc(t)}</h3><p>{esc(d)}</p><span class="seta">Ler →</span></a>' for u, t, d, k in destaques[:2])
    bloco_dest = f'<section class="bloco"><div class="wrap"><h2>Em destaque</h2><p class="sub">O que mais me marca agora.</p><div style="display:grid;gap:1rem">{dest}</div></div></section>' if dest else ""
    anos_html = "".join(
        f'<a class="card{"" if anos[a] else " vazio"}" href="diario/{a}/"><span class="ano">{a}</span><p>{esc(anos[a]) if anos[a] else "Ainda em branco."}</p></a>'
        for a in sorted(anos, reverse=True))
    sec_html = ""
    for pasta, nome, sub, convite in SECOES[1:]:
        n = contagem.get(pasta, 0)
        pill = f'<span class="pill">{n} {"texto" if n == 1 else "textos"}</span>' if n else '<span class="pill">Em breve</span>'
        sec_html += f'<a class="card{"" if n else " vazio"}" href="{pasta}/">{pill}<h3>{nome}</h3><p>{esc(sub if n else convite)}</p></a>'
    capa = f"""<section class="hero"><div class="wrap">
<p class="eyebrow">Meu espaço pessoal</p><h1>Minha <em>vida</em>, contada por mim.</h1>
<p class="lead">O que aconteceu, o que aprendi e para onde eu vou. Escrito para eu ler hoje e daqui a muitos anos.</p>
<div class="cta"><a class="btn" href="diario/">Abrir o diário</a><a class="btn sec" href="dicas/">Dicas para mim</a></div></div></section>
{bloco_dest}
<section class="bloco"><div class="wrap"><h2>Ano a ano</h2><p class="sub">Cada ano tem a sua página.</p><div class="grade">{anos_html}</div></div></section>
<section class="bloco"><div class="wrap"><h2>Para ler e escrever</h2><p class="sub">Textos que são só meus.</p><div class="grade">{sec_html}</div></div></section>"""
    (SAIDA / "index.html").write_text(pagina("Minha vida", capa, 0), encoding="utf-8")
    # Se o GitHub Pages estiver apontando para a raiz (e não para docs/), a raiz leva para o site.
    (RAIZ / ".nojekyll").write_text("")
    (RAIZ / "index.html").write_text(
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta http-equiv="refresh" content="0; url=docs/index.html">'
        '<title>Minha vida</title></head><body>'
        '<p><a href="docs/index.html">Abrir o site</a></p>'
        '<script>location.replace("docs/index.html")</script></body></html>', encoding="utf-8")
    print(f"Site gerado em {SAIDA.name}/ -> {contagem}")

main()
