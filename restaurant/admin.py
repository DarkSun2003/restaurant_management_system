from django.contrib import admin
from .models import (
    Table, Reservation, InventoryItem, 
    MenuItem, MenuItemIngredient, Order, OrderItem
)

class MenuItemIngredientInline(admin.TabularInline):
    model = MenuItemIngredient
    extra = 1

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'is_available')
    inlines = [MenuItemIngredientInline]
    search_fields = ('name',)

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'table', 'status', 'total_price', 'created_at')
    inlines = [OrderItemInline]
    list_filter = ('status', 'created_at')

@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'quantity', 'unit', 'reorder_threshold')
    search_fields = ('name',)
    list_filter = ('unit',)

@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ('number', 'capacity')

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('table', 'customer_name', 'date', 'time', 'guests')
    list_filter = ('date', 'table')
