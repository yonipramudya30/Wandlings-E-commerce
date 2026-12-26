from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from store.models import PaymentMethod, Product

class Command(BaseCommand):
    help = 'Initialize data for Byeksentrik marketplace'

    def handle(self, *args, **kwargs):
        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@byeksentrik.co', 'admin123')
            self.stdout.write(self.style.SUCCESS('Successfully created admin user.'))
        else:
            self.stdout.write(self.style.WARNING('Admin user already exists.'))

        # Create Payment Methods
        if not PaymentMethod.objects.exists():
            PaymentMethod.objects.create(name='Cash On Delivery (COD)', details='Bayar saat barang diterima di tempat.')
            PaymentMethod.objects.create(name='Transfer Bank', details='BCA 123456789 a.n Byeksentrik')
            self.stdout.write(self.style.SUCCESS('Successfully created Default Payment Methods.'))
        else:
            self.stdout.write(self.style.WARNING('Payment methods already exist.'))

        # Create mock products
        if not Product.objects.exists():
            p1 = Product.objects.create(
                name='Byeksentrik Essential Tee - Black',
                description='Kaos Signature Byeksentrik berwarna hitam dengan bahan premium cotton.',
                price=150000.00,
            )
            from store.models import ProductSize
            ProductSize.objects.create(product=p1, size='S', stock=20)
            ProductSize.objects.create(product=p1, size='M', stock=40)
            ProductSize.objects.create(product=p1, size='L', stock=40)

            p2 = Product.objects.create(
                name='Byeksentrik Classic Hoodie - White',
                description='Hoodie klasik Byeksentrik berwarna putih, cocok untuk segala kondisi.',
                price=350000.00,
            )
            ProductSize.objects.create(product=p2, size='M', stock=25)
            ProductSize.objects.create(product=p2, size='L', stock=25)
            
            self.stdout.write(self.style.SUCCESS('Successfully created mock products with sizes.'))
