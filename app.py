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
    """ZapSmart Bot Geral - 9 Áreas Funcionais"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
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

🏃‍♂️ *Dica do Dia:*
Hidrate-se 2h antes do treino!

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
Salada de quinoa com legumes!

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
        """Processa comandos específicos das áreas"""
        comando = comando.lower().strip()
        
        # Corrida
        if comando in ['treinos', 'treino']:
            return """🏃 *TREINOS DE CORRIDA*

📋 *PLANO SEMANAL INICIANTE:*
• *Segunda:* 30min caminhada
• *Quarta:* 20min corrida leve
• *Sexta:* 25min intervalado
• *Domingo:* 40min caminhada

🎯 *DICAS:*
• Aqueça sempre 5-10min
• Hidrate-se durante o treino
• Respeite os dias de descanso

*Para treinos personalizados, digite 'treino personalizado'*"""

        elif comando == 'pace':
            return """🏃 *CALCULADORA DE PACE*

📊 *PACES POPULARES:*
• *5km em 25min:* 5:00/km
• *5km em 30min:* 6:00/km
• *10km em 50min:* 5:00/km
• *10km em 60min:* 6:00/km

🎯 *COMO CALCULAR:*
Pace = Tempo Total ÷ Distância

*Exemplo:* 30min ÷ 5km = 6min/km

*Para cálculo personalizado, digite 'calcular pace'*"""

        elif comando == 'maratona':
            return """🏃 *PREPARAÇÃO PARA MARATONA*

📅 *PLANO 16 SEMANAS:*
• *Semanas 1-4:* Base aeróbica
• *Semanas 5-8:* Aumento gradual
• *Semanas 9-12:* Treinos intensos
• *Semanas 13-16:* Polimento

🎯 *DICAS ESSENCIAIS:*
• Aumente 10% da distância por semana
• Faça 1 longão por semana
• Inclua treinos de velocidade

*Para plano personalizado, digite 'plano maratona'*"""

        # Dieta
        elif comando in ['receitas', 'receita']:
            return """🥗 *RECEITAS SAUDÁVEIS*

🍳 *CAFÉ DA MANHÃ:*
• Omelete de espinafre (2 ovos + espinafre)
• Aveia com frutas vermelhas
• Smoothie verde (couve + banana + água)

🥙 *ALMOÇO:*
• Salada de quinoa com legumes
• Frango grelhado com batata doce
• Peixe assado com brócolis

🥗 *JANTAR:*
• Sopa de legumes
• Salada com proteína
• Omelete de vegetais

*Para receita específica, digite o nome do prato*"""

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

*Para cálculo personalizado, digite 'calcular imc'*"""

        # Saúde Mental
        elif comando in ['meditacao', 'meditar']:
            return """🧘 *MEDITAÇÃO GUIADA*

🌟 *TÉCNICA 5-4-3-2-1:*
• *5 coisas* que você vê
• *4 coisas* que você toca
• *3 coisas* que você ouve
• *2 coisas* que você cheira
• *1 coisa* que você saboreia

⏰ *RESPIRAÇÃO 4-7-8:*
• Inspire por 4 segundos
• Segure por 7 segundos
• Expire por 8 segundos
• Repita 4 vezes

*Para meditação guiada completa, digite 'meditacao completa'*"""

        elif comando in ['exercicios', 'exercicio']:
            return """🧘 *EXERCÍCIOS DE BEM-ESTAR*

💪 *ALONGAMENTO (5min):*
• Pescoço: 30s cada lado
• Ombros: 10 rotações
• Braços: 30s cada
• Pernas: 1min cada

🧘 *RELAXAMENTO:*
• Respiração profunda: 2min
• Tensão e relaxamento muscular
• Visualização positiva

*Para rotina personalizada, digite 'exercicios personalizados'*"""

        elif comando in ['motivacao', 'motivacional']:
            frases = [
                "🌟 'O sucesso é a soma de pequenos esforços repetidos dia após dia.'",
                "💪 'Você é mais forte do que imagina e mais capaz do que acredita.'",
                "🚀 'Cada novo dia é uma oportunidade de recomeçar.'",
                "⭐ 'Acredite em si mesmo e tudo será possível.'",
                "🎯 'O único limite é aquele que você coloca em sua mente.'"
            ]
            return random.choice(frases)

        # Games
        elif comando in ['lancamentos', 'lancamento']:
            return """🎮 *LANÇAMENTOS DE GAMES*

🔥 *DESTA SEMANA:*
• *Spider-Man 2* (PS5) - Ação/Aventura
• *Super Mario Wonder* (Switch) - Plataforma
• *Forza Motorsport* (Xbox/PC) - Corrida

📅 *PRÓXIMOS LANÇAMENTOS:*
• *Call of Duty MW3* - Nov 2024
• *GTA VI* - 2025
• *The Elder Scrolls VI* - TBA

⭐ *MAIS AGUARDADOS:*
• Cyberpunk 2077 DLC
• Baldur's Gate 3 (Console)

*Para reviews detalhados, digite 'review' + nome do jogo*"""

        elif comando in ['pc games', 'pc']:
            return """🎮 *PC GAMES*

🔥 *MAIS JOGADOS (Steam):*
• Counter-Strike 2
• Dota 2
• PUBG
• Apex Legends
• Baldur's Gate 3

💻 *REQUISITOS POPULARES:*
• *Mínimo:* GTX 1060, 8GB RAM
• *Recomendado:* RTX 3070, 16GB RAM
• *Ultra:* RTX 4080, 32GB RAM

🎯 *PROMOÇÕES:*
• Steam Sale: até 90% OFF
• Epic Games: jogos grátis semanais

*Para requisitos específicos, digite 'requisitos' + nome do jogo*"""

        # Filmes
        elif comando == 'cinema':
            return """🎬 *FILMES EM CARTAZ*

🔥 *LANÇAMENTOS:*
• *Oppenheimer* - Drama/Biografia (9.0/10)
• *Barbie* - Comédia/Fantasia (8.5/10)
• *Missão Impossível 7* - Ação (8.8/10)
• *Indiana Jones 5* - Aventura (7.5/10)

🎭 *GÊNEROS EM ALTA:*
• Ação e Aventura
• Comédia Romântica
• Terror/Suspense
• Animação

*Para horários e ingressos, digite 'ingressos' + nome do filme*"""

        elif comando == 'netflix':
            return """🎬 *NETFLIX - NOVIDADES*

🔥 *SÉRIES EM ALTA:*
• *Wednesday* - Terror/Comédia
• *Stranger Things 5* - Ficção Científica
• *The Crown* - Drama Histórico
• *Bridgerton* - Romance/Drama

🎬 *FILMES POPULARES:*
• *Extraction 3* - Ação
• *Glass Onion* - Mistério
• *Red Notice* - Comédia/Ação

*Para recomendações personalizadas, digite 'recomendar netflix'*"""

        # Educação
        elif comando == 'enem':
            return """🎓 *ENEM 2024*

📅 *DATAS IMPORTANTES:*
• *Inscrições:* Maio 2024
• *Provas:* Novembro 2024
• *Resultado:* Janeiro 2025

📚 *ÁREAS DE CONHECIMENTO:*
• Linguagens e Códigos
• Ciências Humanas
• Ciências da Natureza
• Matemática
• Redação

🎯 *DICAS DE ESTUDO:*
• Faça simulados semanais
• Treine redação regularmente
• Revise atualidades

*Para cronograma de estudos, digite 'cronograma enem'*"""

        elif comando in ['vestibulares', 'vestibular']:
            return """🎓 *VESTIBULARES 2024*

🏛️ *PRINCIPAIS UNIVERSIDADES:*
• *USP* - Fuvest (Nov/Dez)
• *UNICAMP* - Comvest (Out/Nov)
• *UNESP* - Vunesp (Nov)
• *UERJ* - Uerj (Set/Out)

📋 *CALENDÁRIO:*
• Inscrições: Ago-Set
• Provas: Out-Dez
• Resultados: Jan-Fev

*Para edital específico, digite o nome da universidade*"""

        # Viagens
        elif comando in ['passagens', 'passagem']:
            return """✈️ *PASSAGENS AÉREAS*

🔥 *OFERTAS DA SEMANA:*
• *São Paulo → Rio:* R$ 180
• *São Paulo → Salvador:* R$ 220
• *São Paulo → Fortaleza:* R$ 280
• *São Paulo → Recife:* R$ 250

🎯 *DICAS PARA ECONOMIZAR:*
• Compre com antecedência
• Seja flexível com datas
• Use milhas e pontos
• Compare preços

*Para busca personalizada, digite 'buscar passagem'*"""

        elif comando in ['hoteis', 'hotel']:
            return """🏨 *HOTÉIS E HOSPEDAGEM*

🔥 *OFERTAS:*
• *Rio de Janeiro:* R$ 120/noite
• *Salvador:* R$ 80/noite
• *Florianópolis:* R$ 150/noite
• *Gramado:* R$ 200/noite

⭐ *TIPOS DE HOSPEDAGEM:*
• Hotéis de luxo
• Pousadas charmosas
• Hostels econômicos
• Airbnb

*Para reservas, digite 'reservar hotel'*"""

        # Promoções
        elif comando in ['cupons', 'cupom']:
            return """🛍️ *CUPONS DE DESCONTO*

🔥 *ATIVOS HOJE:*
• *Amazon:* SAVE20 (20% OFF)
• *Magazine Luiza:* MAGALU15 (15% OFF)
• *Americanas:* AMER10 (10% OFF)
• *Submarino:* SUB25 (25% OFF)

💳 *CASHBACK:*
• Méliuz: até 15%
• Picpay: até 10%
• Ame Digital: até 12%

*Para cupons específicos, digite a loja desejada*"""

        elif comando == 'cashback':
            return """💰 *CASHBACK E RECOMPENSAS*

🏆 *MELHORES APPS:*
• *Méliuz:* até 15% cashback
• *Picpay:* até 10% + cartão
• *Ame Digital:* até 12%
• *Rappi:* até 8%

💳 *CARTÕES CASHBACK:*
• Nubank: 1% sem anuidade
• Inter: até 2%
• C6 Bank: até 1,5%

*Para ativar cashback, digite 'ativar cashback'*"""

        else:
            # Se não reconhecer o comando, usar IA
            prompt = f"Responda de forma útil e concisa sobre: {comando}. Mantenha a resposta em até 200 caracteres e seja prático."
            return self.call_openai(prompt)

    def processar_mensagem(self, mensagem, user_id):
        """Processa mensagem do usuário"""
        try:
            mensagem = mensagem.strip()
            
            # Normalizar comando
            comando = re.sub(r'[^\w\s]', '', mensagem.lower())
            
            # Menu principal
            if comando in ['menu', 'inicio', 'oi', 'olá', 'ola']:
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
        "service": "ZapSmart Bot Geral",
        "version": "1.0.0",
        "status": "running",
        "areas": 9,
        "features": [
            "9 Áreas Funcionais",
            "OpenAI Integration", 
            "Simple & Stable",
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
        "timestamp": datetime.now().isoformat()
    })

@app.route('/whatsapp/webhook', methods=['POST'])
def whatsapp_webhook():
    """Webhook do WhatsApp via Twilio"""
    try:
        # Dados da mensagem
        from_number = request.form.get('From', '')
        message_body = request.form.get('Body', '')
        
        logger.info(f"Mensagem recebida de {from_number}: {message_body}")
        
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
        "version": "1.0.0",
        "features": ["WhatsApp", "Web Chat", "OpenAI"],
        "cache_size": len(cache),
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

