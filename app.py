import os
import sys
import logging
import requests
import json
import random
import re
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Configurações
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key')

# Cache simples
cache = {}
user_sessions = {}

class ZapSmartGeral:
    """ZapSmart Bot Geral - 9 Áreas com Respostas Relevantes"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # Dados para respostas relevantes
        self.tarot_cartas = [
            "🌟 O Mago - Representa poder pessoal e manifestação. Momento ideal para novos projetos!",
            "💫 A Estrela - Esperança e renovação. Seus sonhos estão se aproximando da realidade.",
            "🌙 A Lua - Intuição e mistério. Confie em seus instintos neste momento.",
            "☀️ O Sol - Sucesso e alegria. Período de conquistas e realizações pessoais.",
            "⚖️ A Justiça - Equilíbrio e decisões importantes. Seja justo em suas escolhas.",
            "🎭 O Louco - Novos começos e aventuras. Hora de arriscar e seguir seu coração.",
            "👑 O Imperador - Liderança e autoridade. Assuma o controle da sua vida.",
            "🌸 A Imperatriz - Criatividade e abundância. Momento fértil para criar e prosperar."
        ]
        
        self.signos_previsoes = {
            "áries": "♈ Energia em alta! Semana favorável para liderança e novos projetos. Amor: conversas importantes.",
            "touro": "♉ Estabilidade financeira em foco. Momento de consolidar conquistas. Saúde: cuide da alimentação.",
            "gêmeos": "♊ Comunicação fluindo bem. Ótimo período para estudos e networking. Viagens curtas favorecidas.",
            "câncer": "♋ Família em destaque. Momento de cuidar do lar e das emoções. Intuição aguçada.",
            "leão": "♌ Criatividade em alta! Período de brilho pessoal e reconhecimento. Romance favorecido.",
            "virgem": "♍ Organização e praticidade. Semana ideal para resolver pendências. Trabalho em foco.",
            "libra": "♎ Relacionamentos em harmonia. Momento de parcerias e decisões equilibradas.",
            "escorpião": "♏ Transformações profundas. Período de renovação e descobertas importantes.",
            "sagitário": "♐ Aventura e expansão. Ótimo momento para viagens e novos conhecimentos.",
            "capricórnio": "♑ Ambições realizáveis. Período de conquistas profissionais e reconhecimento.",
            "aquário": "♒ Inovação e amizades. Momento de ideias revolucionárias e grupos.",
            "peixes": "♓ Sensibilidade e espiritualidade. Período de conexão com o divino e arte."
        }
        
        self.exercicios_bemestar = [
            "🧘 Respiração 4-7-8: Inspire 4s, segure 7s, expire 8s. Repita 4 vezes para relaxar.",
            "💪 Alongamento cervical: Incline a cabeça para cada lado, 30s cada. Alivia tensão.",
            "🌊 Visualização: Imagine-se em uma praia calma por 5 minutos. Reduz ansiedade.",
            "🤸 Rotação de ombros: 10 movimentos para frente e 10 para trás. Alivia estresse.",
            "🧘‍♀️ Meditação 5-4-3-2-1: 5 coisas que vê, 4 que toca, 3 que ouve, 2 que cheira, 1 que saboreia."
        ]
        
        self.receitas_saudaveis = [
            "🥗 Salada Detox: Rúcula + tomate cereja + pepino + azeite + limão. Rica em antioxidantes!",
            "🍳 Omelete Fitness: 2 ovos + espinafre + tomate + queijo cottage. Proteína completa!",
            "🥤 Smoothie Verde: Couve + banana + maçã + água de coco. Energia natural!",
            "🐟 Salmão Grelhado: Salmão + brócolis + batata doce. Ômega 3 e vitaminas!",
            "🥙 Wrap Integral: Tortilha integral + frango + alface + cenoura + molho iogurte."
        ]
        
        self.treinos_corrida = [
            "🏃 Iniciante: 5min aquecimento + 20min corrida leve + 5min caminhada + alongamento",
            "🏃‍♀️ Intermediário: 10min aquecimento + 30min ritmo moderado + 5min desaquecimento",
            "⚡ Intervalado: 5min aquecimento + 8x(2min forte + 1min leve) + 5min volta à calma",
            "🏃 Longo: 45-60min ritmo conversação. Desenvolve resistência aeróbica.",
            "🏔️ Subida: 6x(1min subida forte + 2min descida leve). Fortalece pernas."
        ]
        
        self.filmes_cinema = [
            "🎬 Oppenheimer - Drama biográfico sobre o criador da bomba atômica. Nota: 9.0/10",
            "🎭 Barbie - Comédia colorida sobre a boneca mais famosa do mundo. Nota: 8.5/10",
            "🚗 Velozes e Furiosos 10 - Ação e adrenalina com carros. Nota: 7.8/10",
            "🦸 Guardiões da Galáxia 3 - Aventura espacial da Marvel. Nota: 8.7/10",
            "👑 A Pequena Sereia - Remake live-action do clássico Disney. Nota: 7.5/10"
        ]
        
        self.games_lancamentos = [
            "🎮 Baldur's Gate 3 - RPG épico com escolhas que importam. Nota: 9.5/10",
            "🕷️ Spider-Man 2 - Aventura do Homem-Aranha exclusivo PS5. Nota: 9.0/10",
            "🏎️ Forza Motorsport - Simulador de corrida realista. Nota: 8.5/10",
            "🍄 Super Mario Wonder - Plataforma inovador do Nintendo Switch. Nota: 9.2/10",
            "⚔️ Mortal Kombat 1 - Luta brutal com gráficos incríveis. Nota: 8.0/10"
        ]
        
    def get_cached_data(self, key, timeout=300):
        """Recupera dados do cache"""
        if key in cache:
            data, timestamp = cache[key]
            if datetime.now().timestamp() - timestamp < timeout:
                return data
        return None
    
    def set_cached_data(self, key, data):
        """Armazena dados no cache"""
        cache[key] = (data, datetime.now().timestamp())
    
    def call_openai(self, prompt, max_tokens=150):
        """Chama OpenAI API"""
        try:
            api_key = os.environ.get('OPENAI_API_KEY')
            if not api_key:
                return "IA temporariamente indisponível. Digite 'menu' para ver opções."
            
            import openai
            openai.api_key = api_key
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Erro OpenAI: {e}")
            return "IA temporariamente indisponível. Digite 'menu' para ver opções."
    
    def get_menu_principal(self):
        """Menu principal com 9 áreas"""
        return """🤖 *ZAPSMART GERAL - 9 ÁREAS ATIVAS*

Escolha uma área de interesse:

3️⃣ 🏃 *Corrida* - Treinos, pace, eventos
4️⃣ 🥗 *Dieta* - Receitas, IMC, nutrição  
5️⃣ 🔮 *Horóscopo* - Previsões, signos
6️⃣ 🧘 *Saúde Mental* - Meditação, bem-estar
7️⃣ 🎮 *Games* - Lançamentos, reviews
8️⃣ 🎬 *Filmes* - Cinema, streaming
9️⃣ 🎓 *Educação* - ENEM, cursos
🔟 ✈️ *Viagens* - Passagens, roteiros
1️⃣1️⃣ 🛍️ *Promoções* - Ofertas, cashback

*Para áreas premium (Finanças, Futebol, Apostas):*
💰 *ZapSmart Finanças:* wa.me/5511999999998
⚽ *ZapSmart Futebol:* wa.me/5511999999997  
🎰 *ZapSmart Apostas:* wa.me/5511999999996

*Digite o número da área ou faça qualquer pergunta!*"""

    def get_menu_corrida(self):
        """Menu de corrida"""
        return """🏃 *CORRIDA & ATLETISMO*

🎯 *6 SERVIÇOS DISPONÍVEIS:*

1️⃣ *Treinos* - Digite 'treinos'
2️⃣ *Calculadora Pace* - Digite 'pace'
3️⃣ *Maratona* - Digite 'maratona'
4️⃣ *Nutrição* - Digite 'nutricao corrida'
5️⃣ *Lesões* - Digite 'lesoes'
6️⃣ *Equipamentos* - Digite 'equipamentos'

🏃‍♂️ *Treino do Dia:*
Intervalado: 8x(2min forte + 1min leve)

*Digite o comando ou 'menu' para voltar*"""

    def get_menu_dieta(self):
        """Menu de dieta"""
        return """🥗 *DIETA & NUTRIÇÃO*

🎯 *6 SERVIÇOS DISPONÍVEIS:*

1️⃣ *Receitas* - Digite 'receitas'
2️⃣ *Calculadora IMC* - Digite 'imc'
3️⃣ *Detox* - Digite 'detox'
4️⃣ *Proteínas* - Digite 'proteinas'
5️⃣ *Jejum* - Digite 'jejum'
6️⃣ *Hidratação* - Digite 'hidratacao'

🥗 *Receita do Dia:*
Salada Detox com rúcula e tomate cereja!

*Digite o comando ou 'menu' para voltar*"""

    def get_menu_horoscopo(self):
        """Menu de horóscopo"""
        return """🔮 *HORÓSCOPO & ASTROLOGIA*

🎯 *6 SERVIÇOS DISPONÍVEIS:*

1️⃣ *Previsão Diária* - Digite 'previsao'
2️⃣ *Compatibilidade* - Digite 'compatibilidade'
3️⃣ *Mapa Astral* - Digite 'mapa astral'
4️⃣ *Numerologia* - Digite 'numerologia'
5️⃣ *Tarot* - Digite 'tarot'
6️⃣ *Rituais* - Digite 'rituais'

🌟 *Energia do Dia:*
Dia favorável para novos projetos!

*Digite o comando ou 'menu' para voltar*"""

    def get_menu_saude(self):
        """Menu de saúde mental"""
        return """🧘 *SAÚDE MENTAL & BEM-ESTAR*

🎯 *6 SERVIÇOS DISPONÍVEIS:*

1️⃣ *Meditação* - Digite 'meditacao'
2️⃣ *Exercícios* - Digite 'exercicios'
3️⃣ *Motivação* - Digite 'motivacao'
4️⃣ *Ansiedade* - Digite 'ansiedade'
5️⃣ *Autoestima* - Digite 'autoestima'
6️⃣ *Relacionamentos* - Digite 'relacionamentos'

🧘‍♀️ *Técnica do Dia:*
Respiração 4-7-8 para relaxar!

*Digite o comando ou 'menu' para voltar*"""

    def get_menu_games(self):
        """Menu de games"""
        return """🎮 *GAMES & ESPORTS*

🎯 *6 SERVIÇOS DISPONÍVEIS:*

1️⃣ *Lançamentos* - Digite 'lancamentos'
2️⃣ *Reviews* - Digite 'reviews'
3️⃣ *eSports* - Digite 'esports'
4️⃣ *PC Games* - Digite 'pc games'
5️⃣ *Mobile* - Digite 'mobile games'
6️⃣ *Console* - Digite 'console'

🎮 *Game da Semana:*
Baldur's Gate 3 - RPG épico!

*Digite o comando ou 'menu' para voltar*"""

    def get_menu_filmes(self):
        """Menu de filmes"""
        return """🎬 *FILMES & SÉRIES*

🎯 *6 SERVIÇOS DISPONÍVEIS:*

1️⃣ *Cinema* - Digite 'cinema'
2️⃣ *Netflix* - Digite 'netflix'
3️⃣ *Prime Video* - Digite 'prime'
4️⃣ *Disney+* - Digite 'disney'
5️⃣ *Reviews* - Digite 'reviews filmes'
6️⃣ *Indicações* - Digite 'indicacoes'

🎬 *Filme da Semana:*
Oppenheimer - Drama biográfico!

*Digite o comando ou 'menu' para voltar*"""

    def get_menu_educacao(self):
        """Menu de educação"""
        return """🎓 *EDUCAÇÃO & VESTIBULARES*

🎯 *6 SERVIÇOS DISPONÍVEIS:*

1️⃣ *ENEM* - Digite 'enem'
2️⃣ *Vestibulares* - Digite 'vestibulares'
3️⃣ *Cursos Online* - Digite 'cursos'
4️⃣ *Redação* - Digite 'redacao'
5️⃣ *Matemática* - Digite 'matematica'
6️⃣ *Idiomas* - Digite 'idiomas'

📚 *Dica de Estudo:*
Técnica Pomodoro: 25min foco + 5min pausa!

*Digite o comando ou 'menu' para voltar*"""

    def get_menu_viagens(self):
        """Menu de viagens"""
        return """✈️ *VIAGENS & TURISMO*

🎯 *6 SERVIÇOS DISPONÍVEIS:*

1️⃣ *Passagens* - Digite 'passagens'
2️⃣ *Hotéis* - Digite 'hoteis'
3️⃣ *Roteiros* - Digite 'roteiros'
4️⃣ *Documentos* - Digite 'documentos'
5️⃣ *Seguro* - Digite 'seguro viagem'
6️⃣ *Destinos* - Digite 'destinos'

✈️ *Oferta da Semana:*
Rio de Janeiro: R$ 180 (ida/volta)!

*Digite o comando ou 'menu' para voltar*"""

    def get_menu_promocoes(self):
        """Menu de promoções"""
        return """🛍️ *PROMOÇÕES & OFERTAS*

🎯 *6 SERVIÇOS DISPONÍVEIS:*

1️⃣ *Cupons* - Digite 'cupons'
2️⃣ *Cashback* - Digite 'cashback'
3️⃣ *Black Friday* - Digite 'black friday'
4️⃣ *Eletrônicos* - Digite 'eletronicos'
5️⃣ *Moda* - Digite 'moda'
6️⃣ *Casa* - Digite 'casa'

🛍️ *Oferta do Dia:*
iPhone 15: 20% OFF + frete grátis!

*Digite o comando ou 'menu' para voltar*"""

    def processar_comando_especifico(self, comando):
        """Processa comandos específicos das áreas com respostas relevantes"""
        comando = comando.lower().strip()
        
        # Horóscopo - Respostas relevantes
        if comando in ['tarot']:
            carta = random.choice(self.tarot_cartas)
            return f"""🔮 *TAROT - SUA CARTA DO DIA*

{carta}

🎯 *INTERPRETAÇÃO:*
Esta carta sugere que você está em um momento de transformação. Confie em sua intuição e mantenha-se aberto às oportunidades.

🌟 *CONSELHO:*
Medite sobre esta mensagem e observe os sinais ao seu redor hoje.

*Para nova tiragem, digite 'tarot' novamente*
*Voltar: Digite 'menu'*"""

        elif comando in ['mapa astral', 'mapa']:
            return """🔮 *MAPA ASTRAL BÁSICO*

Para um mapa astral completo, preciso de:
📅 *Data de nascimento*
🕐 *Horário exato*
📍 *Local de nascimento*

🌟 *ELEMENTOS BÁSICOS:*
• *Sol:* Sua essência e personalidade
• *Lua:* Suas emoções e instintos
• *Ascendente:* Como você se apresenta ao mundo

📱 *APPS RECOMENDADOS:*
• Co-Star (gratuito)
• TimePassages (completo)
• Astro.com (profissional)

*Para previsão do seu signo, digite 'previsao'*
*Voltar: Digite 'menu'*"""

        elif comando in ['previsao', 'previsao diaria']:
            return """🔮 *PREVISÃO DIÁRIA POR SIGNO*

Digite seu signo para ver a previsão:

♈ *Áries* - Digite 'aries'
♉ *Touro* - Digite 'touro'  
♊ *Gêmeos* - Digite 'gemeos'
♋ *Câncer* - Digite 'cancer'
♌ *Leão* - Digite 'leao'
♍ *Virgem* - Digite 'virgem'
♎ *Libra* - Digite 'libra'
♏ *Escorpião* - Digite 'escorpiao'
♐ *Sagitário* - Digite 'sagitario'
♑ *Capricórnio* - Digite 'capricornio'
♒ *Aquário* - Digite 'aquario'
♓ *Peixes* - Digite 'peixes'

*Voltar: Digite 'menu'*"""

        elif comando in self.signos_previsoes:
            return f"""🔮 *PREVISÃO PARA HOJE*

{self.signos_previsoes[comando]}

🌟 *NÚMEROS DA SORTE:* {random.randint(1,9)}, {random.randint(10,19)}, {random.randint(20,29)}
🎨 *COR DO DIA:* {'Azul' if random.random() > 0.5 else 'Verde'}

*Para tarot, digite 'tarot'*
*Voltar: Digite 'menu'*"""

        elif comando in ['numerologia']:
            return """🔮 *NUMEROLOGIA BÁSICA*

📱 *CALCULE SEU NÚMERO:*
Some todos os dígitos da sua data de nascimento até chegar a um número de 1 a 9.

*Exemplo:* 15/03/1990
1+5+0+3+1+9+9+0 = 28
2+8 = 10
1+0 = 1

🌟 *SIGNIFICADOS:*
1️⃣ Liderança e independência
2️⃣ Cooperação e diplomacia
3️⃣ Criatividade e comunicação
4️⃣ Estabilidade e organização
5️⃣ Liberdade e aventura

*Para cálculo personalizado, digite 'calcular numerologia'*
*Voltar: Digite 'menu'*"""

        # Saúde Mental - Respostas relevantes
        elif comando in ['exercicios', 'exercicio']:
            exercicio = random.choice(self.exercicios_bemestar)
            return f"""🧘 *EXERCÍCIO DE BEM-ESTAR*

{exercicio}

💡 *BENEFÍCIOS:*
• Reduz ansiedade e estresse
• Melhora foco e concentração
• Promove relaxamento muscular

⏰ *QUANDO FAZER:*
• Ao acordar (energizar)
• Antes de dormir (relaxar)
• Em momentos de tensão

*Para novo exercício, digite 'exercicios'*
*Voltar: Digite 'menu'*"""

        elif comando in ['meditacao', 'meditar']:
            return """🧘 *MEDITAÇÃO GUIADA - 5 MINUTOS*

🌟 *TÉCNICA 5-4-3-2-1:*
• *5 coisas* que você VÊ ao seu redor
• *4 coisas* que você pode TOCAR
• *3 coisas* que você OUVE
• *2 coisas* que você CHEIRA
• *1 coisa* que você SABOREIA

⏰ *RESPIRAÇÃO 4-7-8:*
1. Inspire pelo nariz por 4 segundos
2. Segure a respiração por 7 segundos
3. Expire pela boca por 8 segundos
4. Repita 4 vezes

🎵 *APPS RECOMENDADOS:*
• Headspace • Calm • Insight Timer

*Para exercícios, digite 'exercicios'*
*Voltar: Digite 'menu'*"""

        elif comando in ['motivacao', 'motivacional']:
            frases = [
                "🌟 'O sucesso é a soma de pequenos esforços repetidos dia após dia.' - Robert Collier",
                "💪 'Você é mais forte do que imagina e mais capaz do que acredita.' - Autor desconhecido",
                "🚀 'Cada novo dia é uma oportunidade de recomeçar.' - Paulo Coelho",
                "⭐ 'Acredite em si mesmo e tudo será possível.' - Walt Disney",
                "🎯 'O único limite é aquele que você coloca em sua mente.' - Napoleon Hill",
                "🌈 'Depois da tempestade, sempre vem o arco-íris.' - Provérbio",
                "🔥 'Seja a mudança que você quer ver no mundo.' - Gandhi"
            ]
            frase = random.choice(frases)
            return f"""💪 *MOTIVAÇÃO DIÁRIA*

{frase}

🎯 *REFLEXÃO:*
Dedique alguns minutos para pensar em como esta frase se aplica à sua vida hoje.

🌟 *AÇÃO:*
Escolha uma pequena ação que você pode fazer agora para se aproximar dos seus objetivos.

*Para nova motivação, digite 'motivacao'*
*Voltar: Digite 'menu'*"""

        # Dieta - Respostas relevantes
        elif comando in ['receitas', 'receita']:
            receita = random.choice(self.receitas_saudaveis)
            return f"""🥗 *RECEITA SAUDÁVEL*

{receita}

👨‍🍳 *MODO DE PREPARO:*
1. Lave bem todos os ingredientes
2. Corte em pedaços uniformes
3. Tempere com sal, azeite e limão
4. Misture delicadamente
5. Sirva imediatamente

⏰ *TEMPO:* 10 minutos
👥 *PORÇÕES:* 2 pessoas
🔥 *CALORIAS:* ~250 kcal

*Para nova receita, digite 'receitas'*
*Voltar: Digite 'menu'*"""

        elif comando == 'imc':
            return """🥗 *CALCULADORA IMC*

📊 *FÓRMULA:*
IMC = Peso (kg) ÷ Altura² (m)

📋 *CLASSIFICAÇÃO:*
• *Abaixo do peso:* < 18,5
• *Peso normal:* 18,5 - 24,9
• *Sobrepeso:* 25,0 - 29,9
• *Obesidade I:* 30,0 - 34,9
• *Obesidade II:* 35,0 - 39,9
• *Obesidade III:* ≥ 40,0

*Exemplo:* 70kg ÷ 1,70² = 24,2 (Normal)

💡 *DICA:*
O IMC é uma referência. Consulte sempre um nutricionista!

*Para cálculo personalizado, digite 'calcular imc'*
*Voltar: Digite 'menu'*"""

        # Corrida - Respostas relevantes
        elif comando in ['treinos', 'treino']:
            treino = random.choice(self.treinos_corrida)
            return f"""🏃 *TREINO DE CORRIDA*

{treino}

🎯 *DICAS IMPORTANTES:*
• Aqueça sempre antes de correr
• Mantenha hidratação constante
• Respeite os sinais do seu corpo
• Use tênis adequado para corrida

📱 *APPS RECOMENDADOS:*
• Nike Run Club (gratuito)
• Strava (social)
• Adidas Running (completo)

*Para novo treino, digite 'treinos'*
*Voltar: Digite 'menu'*"""

        elif comando == 'pace':
            return """🏃 *CALCULADORA DE PACE*

📊 *PACES POPULARES:*
• *5km em 25min:* 5:00/km (iniciante)
• *5km em 22min:* 4:24/km (intermediário)
• *5km em 20min:* 4:00/km (avançado)
• *10km em 50min:* 5:00/km (iniciante)
• *10km em 45min:* 4:30/km (intermediário)
• *10km em 40min:* 4:00/km (avançado)

🎯 *COMO CALCULAR:*
Pace = Tempo Total ÷ Distância

*Exemplo:* 30min ÷ 5km = 6min/km

🏃‍♀️ *ZONAS DE TREINO:*
• Leve: Conversação normal
• Moderado: Respiração controlada
• Forte: Respiração ofegante

*Para treinos, digite 'treinos'*
*Voltar: Digite 'menu'*"""

        # Games - Respostas relevantes
        elif comando in ['lancamentos', 'lancamento']:
            game = random.choice(self.games_lancamentos)
            return f"""🎮 *LANÇAMENTOS DE GAMES*

{game}

🔥 *OUTROS LANÇAMENTOS:*
• Alan Wake 2 - Terror psicológico
• Cities Skylines 2 - Construção de cidades
• Assassin's Creed Mirage - Ação/Aventura

💰 *ONDE COMPRAR:*
• Steam (PC)
• PlayStation Store (PS5)
• Xbox Game Pass (Xbox/PC)
• Nintendo eShop (Switch)

*Para reviews, digite 'reviews'*
*Voltar: Digite 'menu'*"""

        elif comando in ['pc games', 'pc']:
            return """🎮 *PC GAMES*

🔥 *MAIS JOGADOS (Steam):*
• Counter-Strike 2 - FPS competitivo
• Dota 2 - MOBA estratégico
• Baldur's Gate 3 - RPG épico
• Apex Legends - Battle Royale
• Cyberpunk 2077 - RPG futurista

💻 *REQUISITOS POPULARES:*
• *Mínimo:* GTX 1060, 8GB RAM, i5-8400
• *Recomendado:* RTX 3070, 16GB RAM, i7-10700
• *Ultra:* RTX 4080, 32GB RAM, i9-12900K

🎯 *PROMOÇÕES:*
• Steam Sale: até 90% OFF
• Epic Games: jogos grátis semanais
• Game Pass PC: biblioteca ilimitada

*Para requisitos específicos, digite 'requisitos'*
*Voltar: Digite 'menu'*"""

        # Filmes - Respostas relevantes
        elif comando == 'cinema':
            filme = random.choice(self.filmes_cinema)
            return f"""🎬 *FILMES EM CARTAZ*

{filme}

🎭 *OUTROS EM CARTAZ:*
• Transformers: O Despertar das Feras
• Elementos (Pixar)
• John Wick 4: Baba Yaga
• Scream 6

🎫 *ONDE ASSISTIR:*
• Cinemark • Cinépolis • UCI
• Ingresso.com • Fandango

💰 *PROMOÇÕES:*
• Terça-feira: meia entrada
• Matinê: preços reduzidos
• Cartão fidelidade: descontos

*Para streaming, digite 'netflix'*
*Voltar: Digite 'menu'*"""

        elif comando == 'netflix':
            return """🎬 *NETFLIX - NOVIDADES*

🔥 *SÉRIES EM ALTA:*
• Wednesday - Terror/Comédia (Jenna Ortega)
• Stranger Things 4 - Ficção Científica
• The Crown - Drama Histórico
• Bridgerton - Romance/Drama
• La Casa de Papel - Crime/Drama

🎬 *FILMES POPULARES:*
• Extraction 2 - Ação (Chris Hemsworth)
• Glass Onion - Mistério (Daniel Craig)
• Red Notice - Comédia/Ação
• Enola Holmes 2 - Aventura

🌟 *RECOMENDAÇÃO:*
Baseado no seu histórico, experimente "Dark" - série alemã de ficção científica!

*Para outras plataformas, digite 'prime' ou 'disney'*
*Voltar: Digite 'menu'*"""

        # Comandos gerais que não foram implementados especificamente
        else:
            # Se não reconhecer o comando, usar IA
            prompt = f"Responda de forma útil e prática sobre: {comando}. Seja conciso e informativo, máximo 200 caracteres."
            return self.call_openai(prompt)

    def processar_mensagem(self, mensagem, user_id):
        """Processa mensagem do usuário"""
        try:
            mensagem = mensagem.strip()
            
            # Normalizar comando
            comando = re.sub(r'[^\w\s]', '', mensagem.lower())
            
            # Menu principal
            if comando in ['menu', 'inicio', 'oi', 'olá', 'ola', 'start']:
                return self.get_menu_principal()
            
            # Menus das áreas
            elif comando in ['3', 'corrida']:
                return self.get_menu_corrida()
            elif comando in ['4', 'dieta']:
                return self.get_menu_dieta()
            elif comando in ['5', 'horoscopo']:
                return self.get_menu_horoscopo()
            elif comando in ['6', 'saude mental', 'saude']:
                return self.get_menu_saude()
            elif comando in ['7', 'games']:
                return self.get_menu_games()
            elif comando in ['8', 'filmes']:
                return self.get_menu_filmes()
            elif comando in ['9', 'educacao']:
                return self.get_menu_educacao()
            elif comando in ['10', 'viagens']:
                return self.get_menu_viagens()
            elif comando in ['11', 'promocoes']:
                return self.get_menu_promocoes()
            
            # Comandos específicos
            else:
                return self.processar_comando_especifico(mensagem)
                
        except Exception as e:
            logger.error(f"Erro ao processar mensagem: {e}")
            return "Desculpe, ocorreu um erro. Digite 'menu' para ver as opções."

# Instância global
zapsmart = ZapSmartGeral()

@app.route('/')
def home():
    """Página inicial"""
    return jsonify({
        "service": "ZapSmart Bot Geral CORRIGIDO",
        "version": "1.1.0",
        "status": "running",
        "areas": 9,
        "features": [
            "9 Áreas Funcionais",
            "Respostas Relevantes", 
            "OpenAI Integration",
            "WhatsApp Ready",
            "Web Chat"
        ],
        "areas_ativas": [
            "Corrida", "Dieta", "Horóscopo", "Saúde Mental",
            "Games", "Filmes", "Educação", "Viagens", "Promoções"
        ],
        "areas_premium": [
            "Finanças (ZapSmart Finanças)",
            "Futebol (ZapSmart Futebol)", 
            "Apostas (ZapSmart Apostas)"
        ],
        "melhorias": [
            "Tarot com cartas específicas",
            "Mapa astral com orientações",
            "Exercícios de bem-estar detalhados",
            "Receitas com modo de preparo",
            "Treinos de corrida específicos"
        ],
        "timestamp": datetime.now().isoformat()
    })

@app.route('/whatsapp/webhook', methods=['POST'])
def whatsapp_webhook():
    """Webhook do WhatsApp via Twilio"""
    try:
        # Log da requisição completa
        logger.info(f"Webhook recebido - Headers: {dict(request.headers)}")
        logger.info(f"Webhook recebido - Form data: {dict(request.form)}")
        
        # Dados da mensagem
        from_number = request.form.get('From', '')
        message_body = request.form.get('Body', '')
        
        logger.info(f"Mensagem recebida de {from_number}: {message_body}")
        
        if not message_body:
            logger.warning("Mensagem vazia recebida")
            return "OK", 200
        
        # Processar mensagem
        response_text = zapsmart.processar_mensagem(message_body, from_number)
        
        # Resposta TwiML
        from twilio.twiml.messaging import MessagingResponse
        
        twiml_response = MessagingResponse()
        twiml_response.message(response_text)
        
        logger.info(f"Resposta enviada: {response_text[:100]}...")
        
        return str(twiml_response), 200, {'Content-Type': 'text/xml'}
        
    except Exception as e:
        logger.error(f"Erro no webhook WhatsApp: {e}")
        
        # Resposta de erro em TwiML
        from twilio.twiml.messaging import MessagingResponse
        twiml_response = MessagingResponse()
        twiml_response.message("Desculpe, ocorreu um erro. Digite 'menu' para tentar novamente.")
        
        return str(twiml_response), 200, {'Content-Type': 'text/xml'}

@app.route('/web/chat', methods=['POST'])
def web_chat():
    """Endpoint para chat web"""
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({"error": "Mensagem não fornecida"}), 400
        
        message = data['message']
        user_id = data.get('user_id', 'web_user')
        
        logger.info(f"Chat web - Usuário {user_id}: {message}")
        
        # Processar mensagem
        response_text = zapsmart.processar_mensagem(message, user_id)
        
        logger.info(f"Resposta chat web: {response_text[:100]}...")
        
        return jsonify({
            "response": response_text,
            "user_id": user_id,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Erro no chat web: {e}")
        return jsonify({
            "response": "Desculpe, ocorreu um erro. Digite 'menu' para tentar novamente.",
            "error": str(e)
        }), 500

@app.route('/whatsapp/status')
def whatsapp_status():
    """Status do serviço WhatsApp"""
    return jsonify({
        "status": "ready",
        "webhook": "active",
        "areas": 9,
        "version": "1.1.0",
        "features": ["WhatsApp", "Web Chat", "OpenAI", "Respostas Relevantes"],
        "cache_size": len(cache),
        "melhorias": [
            "Tarot funcional",
            "Mapa astral orientativo", 
            "Exercícios específicos",
            "Receitas detalhadas"
        ],
        "timestamp": datetime.now().isoformat()
    })

@app.route('/test')
def test():
    """Endpoint de teste"""
    return jsonify({
        "message": "ZapSmart Bot Geral funcionando!",
        "test_commands": [
            "tarot", "mapa astral", "exercicios", 
            "receitas", "treinos", "lancamentos"
        ],
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
