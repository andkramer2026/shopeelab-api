"""
╔══════════════════════════════════════════════════════╗
║         SHOPEELAB BACKEND — Teologia Tabu            ║
║         FastAPI + Gemini 2.0 Flash                   ║
║         3 Módulos: Auto | Print | URL                ║
╚══════════════════════════════════════════════════════╝

DEPLOY NO RAILWAY:
1. Crie conta em railway.app
2. New Project → Deploy from GitHub ou "Empty Project"
3. Cole este arquivo como main.py
4. Cole o requirements.txt
5. Configure as variáveis de ambiente:
   GEMINI_API_KEY = sua-key-aqui
6. Deploy automático — pega a URL gerada
7. Cole a URL no frontend HTML

"""

import os
import base64
import httpx
import json
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

# ── INIT ──────────────────────────────────────────────
app = FastAPI(title="ShopeeLab API", version="1.0.0")

# CORS — permite o frontend do teologiatabu.com.br chamar
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção: ["https://teologiatabu.com.br"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}"


# ── FUNÇÃO CORE GEMINI ─────────────────────────────────
async def chamar_gemini(
    system: str,
    prompt: str,
    imagem_base64: str = None,
    imagem_mime: str = "image/jpeg",
    max_tokens: int = 4000
) -> str:
    """Chama Gemini com ou sem imagem"""

    parts = []

    # Adiciona imagem se existir (Modo 2 — análise de print)
    if imagem_base64:
        parts.append({
            "inline_data": {
                "mime_type": imagem_mime,
                "data": imagem_base64
            }
        })

    parts.append({"text": prompt})

    payload = {
        "system_instruction": {"parts": [{"text": system}]},
        "contents": [{"parts": parts}],
        "generationConfig": {
            "maxOutputTokens": max_tokens,
            "temperature": 0.75
        }
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.post(GEMINI_URL, json=payload)
        data = r.json()

        if "error" in data:
            raise HTTPException(status_code=400, detail=data["error"]["message"])

        return data["candidates"][0]["content"]["parts"][0]["text"]


# ── PROMPTS DOS AGENTES ────────────────────────────────
SISTEMA_SHOPEE = """Você é o melhor especialista em vendas na Shopee Brasil.
Domina neuromarketing, psicologia do consumidor, SEO de marketplace e copywriting de alta conversão.
Conhece profundamente as técnicas dos top vendedores de Singapura e SEA.
Sempre entrega resultados práticos, específicos e prontos para usar.
Use emojis como ícones de seção. Seja detalhado mas escaneável."""

SISTEMA_VISUAL = """Você é especialista em análise visual de e-commerce e neuromarketing.
Analisa anúncios da Shopee identificando exatamente o que faz o comprador parar o scroll.
Você vê uma imagem e extrai: estrutura visual, técnicas psicológicas usadas, copy, cores, badges.
Depois cria uma versão melhorada aplicando todas as técnicas validadas dos top vendedores."""


# ══════════════════════════════════════════════════════
# MÓDULO 1 — PIPELINE AUTOMÁTICO
# Nicho → Produto Campeão → Anúncio Completo
# ══════════════════════════════════════════════════════

class PipelineRequest(BaseModel):
    nicho: str
    orcamento: str = "R$ 1.000"
    risco: str = "moderado"
    contexto: Optional[str] = ""


@app.post("/api/pipeline")
async def pipeline_automatico(req: PipelineRequest):
    """
    MÓDULO 1: Pipeline completo automático
    Pesquisa → Valida → Fornecedor → Anúncio → Lançamento
    """

    prompt = f"""
EXECUTE O PIPELINE COMPLETO SHOPEE BRASIL

Nicho: {req.nicho}
Orçamento: {req.orcamento}
Perfil de risco: {req.risco}
{f"Contexto: {req.contexto}" if req.contexto else ""}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔍 ETAPA 1 — RADAR DE PRODUTOS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Liste os 3 produtos mais vendáveis no nicho "{req.nicho}" para Shopee Brasil AGORA.
Para cada um:
• Score de oportunidade (0-100)
• Faixa de preço de venda (R$)
• Margem estimada (%)
• Nível de concorrência (Baixa/Média/Alta)
• Por que está quente agora (1 frase)

→ Declare o PRODUTO CAMPEÃO (maior score + menor concorrência)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📦 ETAPA 2 — VALIDAÇÃO FINANCEIRA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Para o produto campeão:
• Custo real: produto + frete importado + taxa Shopee (20%) + embalagem
• Preço mínimo de venda para lucro real
• Margem líquida estimada após tudo
• Top 3 DORES do comprador (o que ele sente antes de comprar)
• Top 3 DESEJOS do comprador (o que ele quer sentir depois)
• Veredicto: AVANÇAR ✅ / AJUSTAR ⚠️ / DESCARTAR ❌

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🏭 ETAPA 3 — FORNECEDOR IDEAL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Plataforma ideal (Aliexpress/1688) e link de busca sugerido
• Faixa de preço unitário esperado
• MOQ recomendado para começar
• 3 perguntas essenciais ao fornecedor
• Como negociar amostra grátis
• Cálculo: custo total → preço de venda → break-even com {req.orcamento}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📝 ETAPA 4 — ANÚNCIO MAGNÉTICO COMPLETO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**TÍTULO** (exatamente 150 chars):
Fórmula: [Keyword Exata de Busca] + [Diferencial Técnico] + [Benefício Emocional] – [Para Quem É]
(O título deve fazer o cérebro PARAR o scroll automaticamente)

**BRIEFING DAS 9 IMAGENS DO CARROSSEL:**
Slide 1 — THUMBNAIL (a que para o scroll):
• O que mostrar: [descreva a cena exata]
• Texto overlay: [frase de benefício em destaque]
• Cor de fundo: [cor específica e por que contrasta com concorrentes]
• Badge: [ex: "1.200 vendidos" ou "Garantia 30 dias"]
• Técnica de neuromarketing aplicada: [explique]

Slide 2 — PROBLEMA (dor do comprador):
• Visual: [descreva]
• Texto: [copy exato]

Slide 3 — SOLUÇÃO (seu produto como herói):
• Visual: [descreva]
• Texto: [copy exato]

Slide 4 — BENEFÍCIO PRINCIPAL em close:
• Visual: [descreva]
• Texto: [copy exato]

Slide 5 — PROVA SOCIAL (avaliações/números):
• Visual: [descreva]
• Texto: [copy exato]

Slide 6 — COMO USAR (passo a passo visual):
• Visual: [descreva]
• Texto: [copy exato]

Slide 7 — COMPARATIVO (seu produto vs genérico):
• Visual: [descreva]
• Texto: [copy exato]

Slide 8 — GARANTIA + CONFIANÇA:
• Visual: [descreva]
• Texto: [copy exato]

Slide 9 — CTA FINAL (call to action):
• Visual: [descreva]
• Texto: [copy exato urgente]

**DESCRIÇÃO COMPLETA** (mobile-escaneável, blocos curtos):
[Escreva a descrição completa pronta para copiar e colar na Shopee]

**HASHTAGS SEO**: [5 hashtags principais]

**PREÇO ESTRATÉGICO**:
• Preço de lançamento: R$ [valor]
• Preço após primeiras 20 avaliações: R$ [valor]
• Justificativa da estratégia

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚀 ETAPA 5 — PLANO DE LANÇAMENTO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
**Semana 1** — Geração de velocidade:
[Ações específicas dia a dia]

**Semana 2** — Primeiras avaliações:
[Como conseguir as 10 primeiras avaliações]

**Semana 3** — Ativação de tráfego:
[Quando ativar Boost, Flash Deal, Shopee Ads]

**Mês 2** — Escala para R$ 2.000/dia:
[Estratégia de escala com dados]
"""

    resultado = await chamar_gemini(SISTEMA_SHOPEE, prompt, max_tokens=5000)
    return {"status": "ok", "modulo": "pipeline", "resultado": resultado}


# ══════════════════════════════════════════════════════
# MÓDULO 2 — ANÁLISE DE PRINT
# Upload de imagem → Análise → Versão Melhorada
# ══════════════════════════════════════════════════════

@app.post("/api/analisar-print")
async def analisar_print(
    imagem: UploadFile = File(...),
    contexto: str = Form(default="")
):
    """
    MÓDULO 2: Analisa print de anúncio concorrente
    e cria versão melhorada com neuromarketing
    """

    # Lê e converte imagem para base64
    conteudo = await imagem.read()
    img_b64 = base64.b64encode(conteudo).decode("utf-8")
    mime = imagem.content_type or "image/jpeg"

    prompt = f"""
Analise este anúncio da Shopee que estou enviando.
{f"Contexto adicional: {contexto}" if contexto else ""}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔬 ANÁLISE DO ANÚNCIO CONCORRENTE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**O QUE ESTÁ FUNCIONANDO:**
• Técnicas de neuromarketing identificadas
• Por que este anúncio para o scroll
• Estrutura visual que converte
• Copy e palavras que ativam o cérebro
• Badges e elementos de confiança usados
• Estratégia de preço visível

**O QUE ESTÁ FRACO:**
• Oportunidades perdidas
• O que poderia converter mais
• Elementos que geram fricção

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚡ VERSÃO MELHORADA — PRONTA PARA USAR
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**TÍTULO MELHORADO** (150 chars):
[Título otimizado baseado no que você viu]

**BRIEFING DO THUMBNAIL MELHORADO:**
• Conceito visual: [descreva exatamente]
• Texto overlay: [copy exato]
• Cor de fundo: [cor + justificativa]
• Badge: [badge específico]
• Por que vai converter mais que o original: [explique]

**BRIEFING DOS 9 SLIDES MELHORADOS:**
[Descreva cada slide com o que mostrar e o texto exato]

**DESCRIÇÃO MELHORADA:**
[Descrição completa pronta para copiar]

**ESTRATÉGIA DE PREÇO:**
[Baseado no preço visto, sugira estratégia]

**HASHTAGS**: [5 principais]
"""

    resultado = await chamar_gemini(
        SISTEMA_VISUAL, prompt,
        imagem_base64=img_b64,
        imagem_mime=mime,
        max_tokens=4000
    )

    return {"status": "ok", "modulo": "print", "resultado": resultado}


# ══════════════════════════════════════════════════════
# MÓDULO 3 — ANÁLISE DE URL
# URL do Aliexpress → Extrai info → Anúncio Shopee
# ══════════════════════════════════════════════════════

class UrlRequest(BaseModel):
    url: str
    contexto: Optional[str] = ""


@app.post("/api/analisar-url")
async def analisar_url(req: UrlRequest):
    """
    MÓDULO 3: Analisa produto via URL do Aliexpress
    Extrai informações e cria anúncio otimizado para Shopee Brasil
    """

    # Busca conteúdo da página
    try:
        async with httpx.AsyncClient(
            timeout=30.0,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept-Language": "pt-BR,pt;q=0.9"
            },
            follow_redirects=True
        ) as client:
            r = await client.get(req.url)
            html_content = r.text[:8000]  # Primeiros 8k chars
    except Exception as e:
        html_content = f"Não foi possível carregar a página: {str(e)}"

    prompt = f"""
URL analisada: {req.url}
{f"Contexto: {req.contexto}" if req.contexto else ""}

Conteúdo extraído da página:
{html_content}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📦 ANÁLISE DO PRODUTO ALIEXPRESS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Baseado na URL e no conteúdo extraído, identifique:

**PRODUTO:**
• Nome real do produto
• Categoria
• Preço do fornecedor (USD e BRL estimado)
• Avaliação e número de pedidos (se visível)
• Principais características técnicas
• Fornecedor tem dropshipping? (envio direto ao cliente)

**ANÁLISE DE VIABILIDADE:**
• Margem estimada para venda na Shopee Brasil
• Preço de venda ideal
• Nível de concorrência no Brasil
• Pontos fortes do produto
• Riscos/pontos fracos

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🛒 ANÚNCIO SHOPEE BRASIL — PRONTO PARA USAR
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**TÍTULO** (150 chars, neuromarketing aplicado):
[Título otimizado]

**BRIEFING DAS 9 IMAGENS:**
[Slide 1 a 9 com descrição visual + texto exato de cada um]
(Baseado nas fotos disponíveis no produto do Aliexpress)

**DESCRIÇÃO COMPLETA:**
[Pronta para copiar e colar na Shopee]

**PREÇO DE LANÇAMENTO:** R$ [valor]
**HASHTAGS:** [5 principais]

**LINK DAS FOTOS DO FORNECEDOR:**
[Instrua como baixar as fotos da página do Aliexpress]
"""

    resultado = await chamar_gemini(SISTEMA_SHOPEE, prompt, max_tokens=4000)
    return {"status": "ok", "modulo": "url", "resultado": resultado}


# ── HEALTH CHECK ──────────────────────────────────────
@app.get("/")
async def root():
    return {
        "app": "ShopeeLab API",
        "versao": "1.0.0",
        "status": "online",
        "modulos": ["pipeline", "analisar-print", "analisar-url"],
        "gemini": "configurado" if GEMINI_KEY else "⚠️ GEMINI_API_KEY não configurada"
    }


@app.get("/health")
async def health():
    return {"status": "ok"}
