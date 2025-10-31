import pytest
import sys
import os
from unittest.mock import Mock, patch, MagicMock

# Добавляем src в путь для импорта
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from sentiment_analyzer import SentimentAnalyzer, process_feedback

class TestSentimentAnalyzer:
    
    def test_initialization(self):
        """Тест инициализации класса"""
        analyzer = SentimentAnalyzer(api_key="test_key")
        assert analyzer is not None
        assert hasattr(analyzer, 'logger')
    
    @patch('src.sentiment_analyzer.openai.ChatCompletion.create')
    def test_positive_sentiment(self, mock_openai):
        """Тест анализа позитивного отзыва"""
        # Мокаем ответ API
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = '{"sentiment": "positive", "confidence": 0.95}'
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_openai.return_value = mock_response
        
        analyzer = SentimentAnalyzer(api_key="test_key")
        result = analyzer.analyze_sentiment("Отличный сервис!")
        
        assert result['sentiment'] == 'positive'
        assert result['confidence'] == 0.95
        mock_openai.assert_called_once()
    
    @patch('src.sentiment_analyzer.openai.ChatCompletion.create')
    def test_negative_sentiment(self, mock_openai):
        """Тест анализа негативного отзыва"""
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = '{"sentiment": "negative", "confidence": 0.89}'
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_openai.return_value = mock_response
        
        analyzer = SentimentAnalyzer(api_key="test_key")
        result = analyzer.analyze_sentiment("Ужасный сервис!")
        
        assert result['sentiment'] == 'negative'
        assert result['confidence'] == 0.89
    
    @patch('src.sentiment_analyzer.openai.ChatCompletion.create')
    def test_api_error(self, mock_openai):
        """Тест обработки ошибки API"""
        mock_openai.side_effect = Exception("API Error")
        
        analyzer = SentimentAnalyzer(api_key="test_key")
        result = analyzer.analyze_sentiment("Какой-то текст")
        
        assert result['sentiment'] == 'neutral'
        assert result['confidence'] == 0.0
    
    @patch('src.sentiment_analyzer.SentimentAnalyzer.analyze_sentiment')
    def test_feedback_processing_high_priority(self, mock_analyze):
        """Тест обработки отзыва с высоким приоритетом"""
        test_data = {'sentiment': 'negative', 'confidence': 0.9}
        mock_analyze.return_value = test_data
        
        result = process_feedback('Ужасный сервис!', 'user123')
        
        assert result['priority'] == 'high'
        assert result['action_required'] == 'send_alert'
        assert result['user_id'] == 'user123'
        assert result['sentiment'] == 'negative'
    
    @patch('src.sentiment_analyzer.SentimentAnalyzer.analyze_sentiment')
    def test_feedback_processing_low_priority(self, mock_analyze):
        """Тест обработки позитивного отзыва"""
        test_data = {'sentiment': 'positive', 'confidence': 0.95}
        mock_analyze.return_value = test_data
        
        result = process_feedback('Отличный сервис!')
        
        assert result['priority'] == 'low'
        assert result['action_required'] == 'store_only'
        assert result['user_id'] is None

def test_create_analyzer():
    """Тест фабричной функции"""
    from sentiment_analyzer import create_analyzer
    analyzer = create_analyzer()
    assert isinstance(analyzer, SentimentAnalyzer)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])