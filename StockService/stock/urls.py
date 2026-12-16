# stock/urls.py
from django.urls import path
from .views import (
    StockListCreateView,
    StockDetailView,
    StockByPieceView,
    StockMovementCreateView,
    StockMovementListView,
    StockHealthView,
)

urlpatterns = [
    path("stock/", StockListCreateView.as_view(), name="stock_list_create"),
    path("stock/<int:pk>/", StockDetailView.as_view(), name="stock_detail"),
    path("stock/piece/<int:piece_id>/", StockByPieceView.as_view(), name="stock_by_piece"),
    path("stock/movement/", StockMovementCreateView.as_view(), name="stock_movement"),
    path("stock/movements/", StockMovementListView.as_view(), name="stock_movements"),
    path("health/", StockHealthView.as_view(), name="stock_health"),
]
