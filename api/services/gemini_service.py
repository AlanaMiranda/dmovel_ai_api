# services/gemini_service.py
import logging
from api.config import settings
from google.genai.errors import APIError
from langchain_google_genai import ChatGoogleGenerativeAI
from api.config import Settings

"""
Serviço para interagir com o modelo de IA do Gemini
"""

# Configuração do logger
logger = logging.getLogger(__name__)

# A API do DMovel espera no máximo 20 s pela resposta do assistente.
GEMINI_TIMEOUT_SECONDS = 15
# Uma tentativa só: repetir não resolve a cota diária e estoura o tempo.
GEMINI_MAX_ATTEMPTS = 1


def is_quota_error(error: Exception) -> bool:
    """Indica se o Gemini recusou a chamada por limite de uso (HTTP 429)."""
    # A LangChain embrulha o erro do Google; o código fica no erro original.
    current: BaseException | None = error
    while current is not None:
        if isinstance(current, APIError) and current.code == 429:
            return True
        current = current.__cause__ or current.__context__
    return False

class GeminiService:
    def __init__(self):
        self.settings = Settings()
        self.model_name = self.settings.MODEL_NAME
        self.google_api_key = self.settings.GOOGLE_API_KEY

        try:
            self.llm = ChatGoogleGenerativeAI(
                model=self.model_name,
                google_api_key=self.google_api_key,
                temperature=0.1,
                timeout=GEMINI_TIMEOUT_SECONDS,
                max_retries=GEMINI_MAX_ATTEMPTS,
            )
        
        except Exception as e:
            logger.error(f"Erro ao inicializar GeminiService: {e}")
            raise
    
    def is_working(self):
        """
        Verifica se o serviço Gemini está funcionando
        """
        return bool(self.llm)

    def get_model_name(self):
        return self.model_name
    
    def close(self):
        """
        Método para encerrar o serviço e limpar recursos
        """
        pass