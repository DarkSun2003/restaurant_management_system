from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    # Auth
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Menu & Tables
    path('menu/', views.MenuListView.as_view(), name='menu-list'),
    path('tables/', views.TableListView.as_view(), name='table-list'),

    # Reservations
    path('reservations/', views.ReservationListCreateView.as_view(), name='reservation-list'),

    # Orders
    path('orders/', views.OrderListCreateView.as_view(), name='order-list'),
    path('orders/<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),

    # Inventory
    path('inventory/', views.InventoryListView.as_view(), name='inventory-list'),
    path('inventory/<int:pk>/', views.InventoryDetailView.as_view(), name='inventory-detail'),

    # Reports
    path('reports/sales/', views.DailySalesReportView.as_view(), name='daily-sales-report'),
    path('reports/alerts/', views.StockAlertsView.as_view(), name='stock-alerts-report'),
]
