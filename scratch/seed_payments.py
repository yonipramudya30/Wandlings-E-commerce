import os
import sys
import django

# Add the project root to sys.path
sys.path.append(os.getcwd())

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'byeksentrik.settings')
django.setup()

from store.models import PaymentMethod

methods = [
    {'name': 'COD (Bayar di Tempat)', 'details': 'Bayar tunai saat kurir sampai.'},
    {'name': 'Transfer Bank BCA', 'details': 'Rekening: 1234567890 a/n Byeksentrik'},
    {'name': 'DANA / OVO / GoPay', 'details': 'Nomor: 08123456789 (Byeksentrik)'},
]

for m in methods:
    obj, created = PaymentMethod.objects.get_or_create(name=m['name'], defaults={'details': m['details']})
    if created:
        print(f"Created payment method: {m['name']}")
    else:
        print(f"Payment method already exists: {m['name']}")
