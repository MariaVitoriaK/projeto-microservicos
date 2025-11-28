import json
import uuid
from datetime import datetime
from typing import Dict, Any

# Define a fila ou Exchange padrão para os eventos de Pedido
ORDER_EVENTS_EXCHANGE = "order_events" 

class EventPublisher:
    """
    Simula um Publicador de Eventos para o Broker (RabbitMQ/Kafka).
    Em produção, esta classe usaria uma biblioteca de broker (ex: pika).
    """
    def __init__(self, broker_url: str):
        self.broker_url = broker_url
        # Inicialização da conexão real seria aqui (ex: pika.BlockingConnection)
        print(f"INFO: Event Publisher inicializado com URL: {self.broker_url}")
        
    def _create_event_message(self, event_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Cria a estrutura padronizada de evento de domínio."""
        return {
            "eventId": str(uuid.uuid4()),
            "type": event_type,
            "timestamp": datetime.now().isoformat(),
            "payload": payload
        }

    def publish_event(self, event_type: str, payload: Dict[str, Any]):
        """
        Publica um evento padronizado no Exchange/Tópico de Pedidos.
        """
        event_message = self._create_event_message(event_type, payload)
        message_json = json.dumps(event_message, default=str)
        
        # Lógica real de envio para o Broker aconteceria aqui.
        print(f"\n--- [EVENTO PUBLICADO] ---")
        print(f" EXCHANGE: {ORDER_EVENTS_EXCHANGE}")
        print(f" TYPE: {event_type}")
        print(f" PAYLOAD: {message_json[:200]}...") # Loga apenas o início para brevidade
        print("--------------------------\n")

        # Em um cenário real com pika: 
        # channel.basic_publish(exchange=ORDER_EVENTS_EXCHANGE, routing_key=event_type, body=message_json)
        
        return event_message