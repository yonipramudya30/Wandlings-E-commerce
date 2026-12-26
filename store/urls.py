from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # User
    path('', views.landing_view, name='landing'),
    path('products/', views.home_view, name='home'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/<str:action>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('cart/', views.cart_view, name='cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('orders/', views.order_list, name='order_list'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),

    # Admin
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/product/add/', views.add_product, name='add_product'),
    path('dashboard/product/edit/<int:product_id>/', views.edit_product, name='edit_product'),
    path('dashboard/product/delete/<int:product_id>/', views.delete_product, name='delete_product'),
    
    # Banner Management
    path('dashboard/banner/add/', views.add_banner, name='add_banner'),
    path('dashboard/banner/edit/<int:banner_id>/', views.edit_banner, name='edit_banner'),
    path('dashboard/banner/delete/<int:banner_id>/', views.delete_banner, name='delete_banner'),
    
    path('dashboard/order/<int:order_id>/approve/', views.approve_order, name='approve_order'),
    path('dashboard/order/<int:order_id>/reject/', views.reject_order, name='reject_order'),
    path('dashboard/order/<int:order_id>/delete/', views.delete_order, name='delete_order'),
]
