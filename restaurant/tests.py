from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from decimal import Decimal
from .models import Table, Reservation, InventoryItem, MenuItem, MenuItemIngredient, Order, OrderItem
import datetime

class RestaurantAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_superuser(username='admin', password='password')
        self.client.force_authenticate(user=self.admin)

        self.table = Table.objects.create(number=1, capacity=4)
        
        # Create inventory
        self.cheese = InventoryItem.objects.create(name='Cheese', quantity=10.0, unit='kg', reorder_threshold=2.0)
        self.dough = InventoryItem.objects.create(name='Dough', quantity=5.0, unit='kg', reorder_threshold=1.0)
        
        # Create menu item
        self.pizza = MenuItem.objects.create(name='Pizza', price=Decimal('15.00'))
        
        # Add ingredients
        MenuItemIngredient.objects.create(menu_item=self.pizza, inventory_item=self.cheese, required_quantity=0.2)
        MenuItemIngredient.objects.create(menu_item=self.pizza, inventory_item=self.dough, required_quantity=0.5)

    def test_reservation_creation(self):
        response = self.client.post('/api/reservations/', {
            'table': self.table.id,
            'customer_name': 'John Doe',
            'date': '2026-08-25',
            'time': '19:00:00',
            'guests': 2
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Prevent double booking
        response2 = self.client.post('/api/reservations/', {
            'table': self.table.id,
            'customer_name': 'Jane Doe',
            'date': '2026-08-25',
            'time': '19:00:00',
            'guests': 2
        })
        self.assertEqual(response2.status_code, status.HTTP_400_BAD_REQUEST)

    def test_order_creation_deducts_inventory(self):
        response = self.client.post('/api/orders/', {
            'table': self.table.id,
            'items': [
                {'menu_item': self.pizza.id, 'quantity': 2}
            ]
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Decimal(response.data['total_price']), Decimal('30.00'))
        
        # Check inventory deductions
        self.cheese.refresh_from_db()
        self.dough.refresh_from_db()
        self.assertEqual(self.cheese.quantity, 9.6)  # 10 - (0.2 * 2)
        self.assertEqual(self.dough.quantity, 4.0)   # 5 - (0.5 * 2)
