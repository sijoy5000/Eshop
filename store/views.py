import json
from pyexpat.errors import messages
from urllib import request
from django.shortcuts import get_object_or_404, redirect, render
from django.http import JsonResponse
from .models import *
import datetime
from .utils import cookieCart, guestOrder
from django.db.models import Count, Q
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm
from django.contrib import messages





# Create your views here.
def store(request):

    if request.user.is_authenticated:
        customer = request.user.customer
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:
        cookieData = cookieCart(request)
        cartItems = cookieData['cartItems']
        order = cookieData['order']
        items = cookieData['items']

    q = request.GET.get('q')
    products = Product.objects.all()
    if q:
        products = products.filter(
            Q(name__icontains=q) |
            Q(category__name__icontains=q)
        )
    categorys = Category.objects.all()

    context = {'products':products, 'cartItems':cartItems, 'categorys':categorys}
    return render(request, 'store/store.html', context)

def products_by_category(request, slug):
    if request.user.is_authenticated:
        customer = request.user.customer
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        cartItems = order.get_cart_items
    else:
        cookieData = cookieCart(request)
        cartItems = cookieData['cartItems']
        order = cookieData['order']
        items = cookieData['items']
    categorys = Category.objects.all()
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category)
    q = request.GET.get('q')
    if q:
        products = products.filter(
            Q(name__icontains=q) |
            Q(category__name__icontains=q)
        )
    context = {'products': products, 'cartItems':cartItems, 'categorys': categorys}
    return render(request, 'store/store.html', context)




def cart(request):
    if request.user.is_authenticated:
        customer = request.user.customer
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:
        #Create empty cart for now for non-logged in user
        cookieData = cookieCart(request)
        cartItems = cookieData['cartItems']
        order = cookieData['order']
        items = cookieData['items']
    context = {'items':items, 'order':order, 'cartItems':cartItems}
    return render(request, 'store/cart.html', context)

@login_required(login_url='login')
def checkout(request):
    if request.user.is_authenticated:
        customer = request.user.customer
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:
        #Create empty cart for now for non-logged in user
        cookieData = cookieCart(request)
        cartItems = cookieData['cartItems']
        order = cookieData['order']
        items = cookieData['items']
    context = {'items':items, 'order':order, 'cartItems':cartItems}
    return render(request, 'store/checkout.html', context)
def updateItem(request):
    data = json.loads(request.body)
    productId = data['productId']
    action = data['action']
    print('Action:', action)
    print('Product:', productId)

    customer = request.user.customer
    product = Product.objects.get(id=productId)
    order, created = Order.objects.get_or_create(customer=customer, complete=False)

    orderItem, created = OrderItem.objects.get_or_create(order=order, product=product)

    if action == 'add':
        orderItem.quantity = (orderItem.quantity + 1)
    elif action == 'remove':
        orderItem.quantity = (orderItem.quantity - 1)

    orderItem.save()

    if orderItem.quantity <= 0:
        orderItem.delete()

    return JsonResponse('Item was added', safe=False)

def processOrder(request):
    transaction_id = datetime.datetime.now().timestamp()
    data = json.loads(request.body)

    if request.user.is_authenticated:
        customer = request.user.customer
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
    else:
        customer, order = guestOrder(request, data)

    total = float(data['form']['total'])
    order.transaction_id = transaction_id

    if total == order.get_cart_total:
        order.complete = True
        order.total_price = total
    order.save()

    if order.shipping == True:
        ShippingAddress.objects.create(
        customer=customer,
        order=order,
        address=data['shipping']['address'],
        city=data['shipping']['city'],
        state=data['shipping']['state'],
        zipcode=data['shipping']['zipcode'],
        )

    return JsonResponse('Payment submitted..', safe=False)

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("store")  # change to your home page
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "registration/login.html")

def logout_view(request):
    logout(request)
    return redirect("login")

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            #Create a customer profile for the new user
            Customer.objects.create(
                user=user,
                name=f"{user.first_name} {user.last_name}",
                email=user.email,
                mobile=form.cleaned_data.get('mobile')
            )
            login(request, user)   # auto login after register
            return redirect('store')
    else:
        form = RegisterForm()

    return render(request, 'registration/register.html', {"form": form})


@login_required(login_url='login')
def dashboard(request, shipping_list=None):
    customer = request.user.customer
    print(customer)
    orders = Order.objects.filter(customer=customer)
    print(orders)
    shippings = ShippingAddress.objects.filter(customer=customer)
    print(shippings)
    ordersItems = OrderItem.objects.filter(order__customer=customer, order__complete=True)
    print(ordersItems)
    
    return render(request, 'user/dashboard.html', {'orders': orders, 'shippings': shippings, 'ordersItems': ordersItems})