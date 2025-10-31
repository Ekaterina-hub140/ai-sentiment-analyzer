// Function Node в n8n для интеграции с анализатором тональности
// Этот код используется в JavaScript Function Node n8n

/**
 * Обрабатывает массив отзывов через анализатор тональности
 * @param {Array} items - Входные данные из предыдущих нод n8n
 * @returns {Array} Обработанные элементы с результатами анализа
 */
const items = $input.all();

// В реальном сценарии здесь был бы вызов Python скрипта
// через n8n Python ноду или внешний API

const processedItems = items.map((item, index) => {
  const feedback = item.json.feedback_text || item.json.text || '';
  const userId = item.json.user_id || item.json.customer_id || `user_${index + 1}`;
  
  try {
    // В реальной реализации здесь происходит вызов Python функции
    // Для примера используем заглушку с простой логикой
    const sentimentResult = analyzeSentimentStub(feedback);
    
    const result = {
      user_id: userId,
      text: feedback,
      sentiment: sentimentResult.sentiment,
      confidence: sentimentResult.confidence,
      priority: sentimentResult.priority,
      action_required: sentimentResult.action,
      processed_at: new Date().toISOString()
    };
    
    return {
      json: {
        ...item.json,
        ...result,
        processed: true,
        success: true
      }
    };
  } catch (error) {
    console.error(`Error processing feedback from user ${userId}:`, error);
    
    return {
      json: {
        ...item.json,
        error: error.message,
        processed: false,
        success: false,
        user_id: userId,
        text: feedback
      }
    };
  }
});

// Заглушка для демонстрации (в реальности заменяется на вызов Python)
function analyzeSentimentStub(text) {
  const lowerText = text.toLowerCase();
  
  if (lowerText.includes('отличный') || lowerText.includes('прекрасный') || lowerText.includes('супер')) {
    return { sentiment: 'positive', confidence: 0.95, priority: 'low', action: 'store_only' };
  } else if (lowerText.includes('ужасный') || lowerText.includes('кошмар') || lowerText.includes('плохой')) {
    return { sentiment: 'negative', confidence: 0.89, priority: 'high', action: 'send_alert' };
  } else {
    return { sentiment: 'neutral', confidence: 0.75, priority: 'medium', action: 'review_later' };
  }
}

return processedItems;