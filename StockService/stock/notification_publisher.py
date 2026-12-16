from django.utils import timezone
import json
import logging
import pika
from django.conf import settings

logger = logging.getLogger(__name__)

#Config & connexion avec RabbitMQ
RABBITMQ_HOST = getattr(settings, "RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = getattr(settings, "RABBITMQ_PORT", 5672)
RABBITMQ_USER = getattr(settings, "RABBITMQ_USER", "guest")
RABBITMQ_PASSWORD = getattr(settings, "RABBITMQ_PASSWORD", "guest")
RABBITMQ_ALERT_QUEUE = getattr(settings, "RABBITMQ_ALERT_QUEUE", "stock_alerts")


def _get_connection():
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD)
    params = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=credentials,
        socket_timeout=3,
        stack_timeout=5,
    )
    return pika.BlockingConnection(params)


def publish_stock_alert(alert: dict) -> None:
    connection = _get_connection()
    channel = connection.channel()
    channel.queue_declare(queue=RABBITMQ_ALERT_QUEUE, durable=True)

    body = json.dumps(alert)
    channel.basic_publish(
        exchange="",
        routing_key=RABBITMQ_ALERT_QUEUE,
        body=body,
        properties=pika.BasicProperties(
            delivery_mode=2,
            content_type="application/json",
        ),
    )
    connection.close()


def check_and_send_stock_alert(stock):
    # Sécurité : si pas de min_quantity, on ne fait rien
    min_qty = getattr(stock, "min_quantity", None)
    current_qty = getattr(stock, "quantity", None)

    if min_qty is None or current_qty is None:
        return

    level = None
    message = None

    # Cas 2 : ZERO / RESTOCKAGE
    if current_qty == 0:
        level = "ZERO"
        message = "Stock épuisé, restockage nécessaire."
    # Cas 1 : LOW
    elif 0 < current_qty <= min_qty:
        level = "LOW"
        message = "Stock bas, pensez à restocker."

    if level is None:
        # Aucun problème de stock, on sort
        return

    #  ICI la différence importante : on utilise piece_id (champ IntegerField)
    piece_id = getattr(stock, "piece_id", None)

    alert_payload = {
        "type": "STOCK_ALERT",
        "level": level,          # 'LOW' ou 'ZERO'
        "message": message,
        "stock_id": stock.id,
        "piece_id": piece_id,    # => plus jamais None si ton Stock a bien une piece_id
        "piece_reference": None, # on laisse pour plus tard si besoin
        "piece_name": None,
        "location": getattr(stock, "location", "") or "",
        "quantity": current_qty,
        "min_quantity": min_qty,
        "timestamp": timezone.now().isoformat(),
    }

    try:
        publish_stock_alert(alert_payload)
    except (pika.exceptions.AMQPError, OSError):
        # RabbitMQ en panne : le mouvement reste enregistré, seule l'alerte est perdue.
        logger.exception("Alerte de stock non envoyée à RabbitMQ")
