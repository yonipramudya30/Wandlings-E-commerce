import os
import sys
import django

# Add the project root to sys.path
sys.path.append(os.getcwd())

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'byeksentrik.settings')
django.setup()

from store.models import PaymentMethod

seen = set()
for pm in PaymentMethod.objects.all():
    if pm.name in seen:
        print(f"Deleting duplicate: {pm.name} (ID: {pm.id})")
        pm.delete()
    else:
        seen.add(pm.name)
        print(f"Keeping: {pm.name} (ID: {pm.id})")
