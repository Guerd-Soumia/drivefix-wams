from unittest.mock import patch

from rest_framework.test import APITestCase

from .models import Piece


@patch("pieces.permissions.fetch_user_info", return_value={"role": "admin"})
class PieceTests(APITestCase):
    def setUp(self):
        for i in range(12):
            Piece.objects.create(
                reference=f"REF-{i}", nom="Test", categorie="Test", prix_achat=1, prix_vente=2)
        self.url = f"/api/pieces/{Piece.objects.first().pk}/"

    @patch("pieces.views.delete_stock_of_piece", return_value=True)
    def test_delete_also_deletes_the_stock(self, delete_stock, _):
        self.assertEqual(self.client.delete(self.url).status_code, 204)
        delete_stock.assert_called_once()
        self.assertEqual(Piece.objects.count(), 11)

    @patch("pieces.views.delete_stock_of_piece", return_value=False)
    def test_piece_is_kept_when_stock_service_fails(self, *_):
        self.assertEqual(self.client.delete(self.url).status_code, 503)
        self.assertEqual(Piece.objects.count(), 12)

    def test_second_page_returns_the_remaining_pieces(self, _):
        data = self.client.get("/api/pieces/?page=2").json()
        self.assertEqual((data["count"], len(data["results"])), (12, 2))
