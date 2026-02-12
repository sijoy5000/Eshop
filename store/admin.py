from django.contrib import admin
from .models import *

#views

admin.site.site_header = "My E-Shop Admin"       # Top header
admin.site.site_title = "E-Shop Admin Portal"    # Browser tab title
admin.site.index_title = "Welcome to E-Shop Admin Dashboard"  # Main index page title


class CustomerAdmin(admin.ModelAdmin):
    list_display = ["id","user", "name", "email", "mobile"]
    list_display_links = ["id","user", "name", "email",'mobile']
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["id","name", "image", "slug"]
    list_display_links = ["id","name", "image", "slug"]
class ProductAdmin(admin.ModelAdmin):
    list_display = ["id","name", "category", "price", "digital", "image"]   
    list_display_links = ["id","name", "category", "price", "digital", "image"]
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id","customer", "date_ordered", "complete","total_price", "shipped", "paid", "transaction_id"]
    list_display_links = ["id","customer", "date_ordered", "complete","total_price","shipped", "paid", "transaction_id"]
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ["id","order", "product", "quantity"]
    list_display_links = ["id","order", "product", "quantity"]
class ShippingAddressAdmin(admin.ModelAdmin):
    list_display = ["id","customer", "order","address", "city", "state", "zipcode"]
    list_display_links = ["id","customer","order", "address", "city", "state", "zipcode"]

# Register your models here.
admin.site.register(Customer, CustomerAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem, OrderItemAdmin)
admin.site.register(ShippingAddress, ShippingAddressAdmin)
