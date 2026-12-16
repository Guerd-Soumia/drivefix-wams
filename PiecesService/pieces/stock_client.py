import requests

from .permissions import GATEWAY_URL

STOCK_BY_PIECE_URL = GATEWAY_URL + "/api/stock/piece/{piece_id}/"


def delete_stock_of_piece(piece_id, authorization):
    """Demande à StockService de supprimer le stock d'une pièce. Renvoie True si c'est fait."""
    try:
        r = requests.delete(
            STOCK_BY_PIECE_URL.format(piece_id=piece_id),
            headers={"Authorization": authorization},
            timeout=10,
        )
    except requests.RequestException:
        return False
    return r.status_code == 204
