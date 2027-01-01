from django.test import TestCase,Client
from django.contrib.auth import get_user_model
from .models import Product
from unittest.mock import patch
from django.core.files.uploadedfile import SimpleUploadedFile
from io import BytesIO
from PIL import Image
class StoreTests(TestCase):
    def setUp(self):
        self.p=Product.objects.create(name='<script>alert(1)</script>',description='A test',price='15',image_url='https://example.com/untrusted.png')
    def test_home(self):
        r=self.client.get('/');self.assertContains(r,'Honda keychain');self.assertContains(r,'I love Mom');self.assertContains(r,'Enquire on WhatsApp')
    def test_catalogue_escapes(self):
        r=self.client.get('/products/');self.assertContains(r,'&lt;script&gt;');self.assertNotContains(r,'https://example.com/untrusted.png')
    def test_search(self):
        self.assertEqual(len(self.client.get('/search-products/?query=15').json()['products']),1)
        self.assertEqual(self.client.get('/search-products/?query=no-match').json()['products'],[])
    def test_api_safe(self):
        self.assertEqual(self.client.get('/all-products/').json()['products'][0]['image_url'],'')
    def test_mutations_anon(self):
        for path in ['/upload/','/submit_product/',f'/delete-product/{self.p.pk}/',f'/products/edit/{self.p.pk}/']:
            self.assertEqual(self.client.post(path).status_code,302)
        self.assertTrue(Product.objects.filter(pk=self.p.pk).exists())
    def test_staff_only(self):
        user=get_user_model().objects.create_user(username='normal',password='test-user-pass')
        self.client.force_login(user)
        self.assertEqual(self.client.get('/upload/').status_code,302)
    def test_no_fake_orders(self):
        self.assertEqual(self.client.get(f'/order-button-click/{self.p.pk}/').status_code,405)
        self.client.post(f'/order-button-click/{self.p.pk}/')
        self.p.refresh_from_db();self.assertEqual(self.p.order_count,0)
    def test_staff_upload(self):
        u=get_user_model().objects.create_user(username='staff',is_staff=True,is_superuser=True,password='test-user-pass')
        self.client.force_login(u)
        self.assertContains(self.client.get('/upload/'),'Save product')
        self.assertEqual(self.client.post('/submit_product/',{'name':'new','description':'desc','price':'-1'}).status_code,400)
        buf=BytesIO();Image.new('RGB',(10,10)).save(buf,'PNG')
        with patch('yr_app.views.store_image',return_value='https://ehtjgdywsyvlshqpxbum.supabase.co/storage/v1/object/public/images/images/test.jpg') as m:
            r=self.client.post('/submit_product/',{'name':'new','description':'desc','price':'1.25','image':SimpleUploadedFile('test.png',buf.getvalue(),'image/png')})
            self.assertEqual(r.status_code,302);m.assert_called_once()
            self.assertTrue(Product.objects.filter(name='new').exists())
    def test_csrf(self):
        c=Client(enforce_csrf_checks=True)
        self.assertEqual(c.post('/submit_product/').status_code,403)
    def test_unavailable(self):
        from django.db import DatabaseError
        with patch('yr_app.views.catalog',side_effect=DatabaseError):
            self.assertContains(self.client.get('/products/'),'temporarily unavailable',status_code=503)
