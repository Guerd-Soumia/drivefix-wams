from unittest.mock import patch

from rest_framework.test import APITestCase

from .models import Stock, StockMovement


class StockByPieceTests(APITestCase):
    def setUp(self):
        for piece_id, location in ((1, "A"), (1, "B"), (2, "A")):
            stock = Stock.objects.create(piece_id=piece_id, location=location, quantity=5)
            StockMovement.objects.create(
                stock=stock, movement_type="IN", quantity=5, previous_quantity=0, new_quantity=5)

    @patch("stock.permissions.fetch_user_info", return_value={"role": "admin"})
    def test_admin_deletes_only_the_stock_of_that_piece(self, _):
        self.assertEqual(self.client.delete("/api/stock/piece/1/").status_code, 204)
        self.assertEqual(list(Stock.objects.values_list("piece_id", flat=True)), [2])
        self.assertEqual(StockMovement.objects.count(), 1)

    @patch("stock.permissions.fetch_user_info", return_value={"role": "magasinier"})
    def test_magasinier_is_refused(self, _):
        self.assertIn(self.client.delete("/api/stock/piece/1/").status_code, (401, 403))
        self.assertEqual(Stock.objects.count(), 3)
