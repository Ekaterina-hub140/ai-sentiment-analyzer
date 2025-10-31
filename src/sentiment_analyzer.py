import os
import logging
from typing import Dict, Optional
from dotenv import load_dotenv
import openai
from datetime import datetime

# Загрузка переменных окружения
load_dotenv()

class SentimentAnalyzer:
    """
    Анализатор тональности текста с использованием OpenAI API
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        openai.api_key = self.api_key
        self.setup_logging()
        
    def setup_logging(self):
        """Настройка логирования"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    def analyze_sentiment(self, text: str) -> Dict:
        """
        Анализирует тональность текста
        Возвращает: {'sentiment': 'positive/negative/neutral', 'confidence': 0.95}
        """
        if not self.api_key:
            self.logger.error("OpenAI API key not configured")
            return {"sentiment": "neutral", "confidence": 0.0}
            
        try:
            prompt = f"""
            Проанализируй тональность этого текста и верни ТОЛЬКО JSON в формате:
            {{"sentiment": "positive|negative|neutral", "confidence": число от 0 до 1}}
            
            Текст: {text}
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Ты - анализатор тональности. Возвращай только JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=50
            )
            
            result = eval(response.choices[0].message.content)
            self.logger.info(f"Успешно проанализирован текст: {result}")
            return result
            
        except openai.error.AuthenticationError:
            self.logger.error("Ошибка аутентификации OpenAI API")
            return {"sentiment": "neutral", "confidence": 0.0}
        except openai.error.RateLimitError:
            self.logger.error("Превышен лимит запросов к OpenAI API")
            return {"sentiment": "neutral", "confidence": 0.0}
        except Exception as e:
            self.logger.error(f"Ошибка анализа: {e}")
            return {"sentiment": "neutral", "confidence": 0.0}

def process_feedback(feedback_text: str, user_id: Optional[str] = None) -> Dict:
    """
    Функция для интеграции в n8n - обработка одного отзыва
    """
    analyzer = SentimentAnalyzer()
    
    # Анализ тональности
    sentiment_result = analyzer.analyze_sentiment(feedback_text)
    
    # Логика обработки результатов
    if sentiment_result['sentiment'] == 'negative' and sentiment_result['confidence'] > 0.8:
        priority = 'high'
        action = 'send_alert'
    elif sentiment_result['sentiment'] == 'positive':
        priority = 'low' 
        action = 'store_only'
    else:
        priority = 'medium'
        action = 'review_later'
    
    return {
        'user_id': user_id,
        'text': feedback_text,
        'sentiment': sentiment_result['sentiment'],
        'confidence': round(sentiment_result['confidence'], 2),
        'priority': priority,
        'action_required': action,
        'processed_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

def create_analyzer():
    """Фабричная функция для создания анализатора"""
    return SentimentAnalyzer()

# Тестовые примеры
if __name__ == "__main__":
    # Тестирование с разными отзывами
    test_reviews = [
        "Отличный сервис! Быстро и качественно.",
        "Ужасное обслуживание, никогда больше не обращусь.",
        "Нормально, но есть куда расти."
    ]
    
    analyzer = SentimentAnalyzer()
    
    print("=== Тестирование анализатора тональности ===")
    for i, review in enumerate(test_reviews, 1):
        result = process_feedback(review, f"user_{i}")
        print(f"\nОтзыв {i}: {review}")
        print(f"Результат: {result}")
    
    print("\n=== Тестирование завершено ===")