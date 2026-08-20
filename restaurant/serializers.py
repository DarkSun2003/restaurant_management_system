from rest_framework import serializers
from .models import (
    Table, Reservation, InventoryItem, 
    MenuItem, MenuItemIngredient, Order, OrderItem
)

class TableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = '__all__'

class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = '__all__'

class InventoryItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryItem
        fields = '__all__'

class MenuItemIngredientSerializer(serializers.ModelSerializer):
    inventory_item_name = serializers.ReadOnlyField(source='inventory_item.name')

    class Meta:
        model = MenuItemIngredient
        fields = ('inventory_item', 'inventory_item_name', 'required_quantity')

class MenuItemSerializer(serializers.ModelSerializer):
    ingredients = MenuItemIngredientSerializer(many=True, read_only=True)

    class Meta:
        model = MenuItem
        fields = ('id', 'name', 'description', 'price', 'is_available', 'ingredients')

class OrderItemSerializer(serializers.ModelSerializer):
    menu_item_name = serializers.ReadOnlyField(source='menu_item.name')

    class Meta:
        model = OrderItem
        fields = ('menu_item', 'menu_item_name', 'quantity')

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ('id', 'table', 'status', 'created_at', 'total_price', 'items')
        read_only_fields = ('total_price', 'created_at')

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        order = Order.objects.create(**validated_data)
        
        total_price = 0
        for item_data in items_data:
            menu_item = item_data['menu_item']
            quantity = item_data['quantity']
            
            # Deduct inventory
            for ingredient in menu_item.ingredients.all():
                inv_item = ingredient.inventory_item
                inv_item.quantity -= (ingredient.required_quantity * quantity)
                inv_item.save()

            OrderItem.objects.create(order=order, **item_data)
            total_price += (menu_item.price * quantity)
        
        order.total_price = total_price
        order.save()
        return order
