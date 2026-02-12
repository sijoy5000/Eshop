from django.test import TestCase
from .models import *

products = Product.objects.all()
context = {'products': products}
print(context)

# Create your tests here.
