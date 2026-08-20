from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Sum
from django.utils import timezone
from .models import (
    Table, Reservation, InventoryItem, 
    MenuItem, Order
)
from .serializers import (
    TableSerializer, ReservationSerializer, InventoryItemSerializer, 
    MenuItemSerializer, OrderSerializer
)

class TableListView(generics.ListCreateAPIView):
    queryset = Table.objects.all()
    serializer_class = TableSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class ReservationListCreateView(generics.ListCreateAPIView):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer

    def create(self, request, *args, **kwargs):
        table_id = request.data.get('table')
        date = request.data.get('date')
        time = request.data.get('time')
        
        if Reservation.objects.filter(table_id=table_id, date=date, time=time).exists():
            return Response({"detail": "Table is already reserved for this time."}, status=status.HTTP_400_BAD_REQUEST)
            
        return super().create(request, *args, **kwargs)

class InventoryListView(generics.ListCreateAPIView):
    queryset = InventoryItem.objects.all()
    serializer_class = InventoryItemSerializer
    permission_classes = [permissions.IsAdminUser]

class InventoryDetailView(generics.RetrieveUpdateAPIView):
    queryset = InventoryItem.objects.all()
    serializer_class = InventoryItemSerializer
    permission_classes = [permissions.IsAdminUser]

class MenuListView(generics.ListCreateAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class OrderListCreateView(generics.ListCreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    
    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]

class OrderDetailView(generics.RetrieveUpdateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAdminUser]

class DailySalesReportView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        today = timezone.now().date()
        orders = Order.objects.filter(created_at__date=today, status='Completed')
        total_sales = orders.aggregate(Sum('total_price'))['total_price__sum'] or 0.00
        return Response({
            "date": today,
            "total_orders": orders.count(),
            "total_sales": total_sales
        })

class StockAlertsView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        low_stock_items = []
        for item in InventoryItem.objects.all():
            if item.quantity <= item.reorder_threshold:
                low_stock_items.append({
                    "id": item.id,
                    "name": item.name,
                    "quantity": item.quantity,
                    "threshold": item.reorder_threshold,
                    "unit": item.unit
                })
        return Response({"low_stock_alerts": low_stock_items})
