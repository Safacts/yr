from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode, urlsplit
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import permission_required
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.db import DatabaseError
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.http import require_GET, require_POST
from .models import Product

MEDIA='https://ehtjgdywsyvlshqpxbum.supabase.co/storage/v1/object/public/images/'
FEATURED=[
 {'name':'Honda keychain','description':'A classic automotive design.','price':'15','image_url':MEDIA+'honda%20key%20chain.jpg'},
 {'name':'I love Mom','description':'A little token of affection.','price':'24','image_url':MEDIA+'i%20love%20mom.jpg'},
 {'name':'Jai Shree Shyam','description':'A devotional keychain.','price':'15','image_url':MEDIA+'jai%20shree%20shyam.jpg'},
]
def safe_image(value):
    if not value: return ''
    try:
        URLValidator(schemes=['https'])(value)
        return value if urlsplit(value).hostname=='ehtjgdywsyvlshqpxbum.supabase.co' else ''
    except (ValidationError,ValueError): return ''
def present(row):
    name=row['name']; price=str(row['price'])
    return {**row,'price':price,'image_url':safe_image(row.get('image_url')),'enquiry':'https://wa.me/918882076378?'+urlencode({'text':f'Hello Radhe Kunjika Creations! I would like to enquire about {name} (listed ₹{price}). Please confirm availability and final price.'})}
def catalog(query=''):
    qs=Product.objects.all()
    if query:
        filt=Q(name__icontains=query)|Q(description__icontains=query)
        try:
            price=Decimal(query)
            if price.is_finite(): filt |= Q(price=price)
        except InvalidOperation: pass
        qs=qs.filter(filt)
    return [present(row) for row in qs.order_by('name','pk').values('id','name','description','price','image_url')[:200]]
@require_GET
def homepage(request):
    return render(request,'storefront.html',{'products':[present(x) for x in FEATURED],'featured':True})
@require_GET
def product_list(request):
    q=request.GET.get('q','').strip()[:100]
    try: products=catalog(q); unavailable=False
    except DatabaseError: products=[]; unavailable=True
    return render(request,'storefront.html',{'products':products,'query':q,'unavailable':unavailable},status=503 if unavailable else 200)
@require_GET
def search(request):
    try: return JsonResponse(catalog(request.GET.get('q','').strip()[:100]),safe=False)
    except DatabaseError: return JsonResponse({'error':'Catalogue temporarily unavailable'},status=503)
@require_GET
def search_products(request):
    try: return JsonResponse({'products':catalog(request.GET.get('query','').strip()[:100])})
    except DatabaseError: return JsonResponse({'error':'Catalogue temporarily unavailable'},status=503)
@require_GET
def all_products(request): return search_products(request)
# No order-counter mutation on clicking an enquiry; WhatsApp is an enquiry, not a sale.
@require_POST
def order_button_click(request,product_id): return JsonResponse({'message':'Open WhatsApp to enquire; no order has been placed.'})
def password(request): return redirect('/admin/login/?next=/admin/yr_app/product/')
@staff_member_required
@require_POST
def delete_product(request,product_id): return JsonResponse({'error':'Use authenticated product admin to confirm deletion.'},status=410)
@staff_member_required
@require_POST
def edit_product(request,product_id): return JsonResponse({'error':'Use authenticated product admin to edit.'},status=410)
products=product_list

# Explicit authenticated image upload workflow; validate full image and use
# the existing bucket. No secrets or provider response body reach clients.
from io import BytesIO
from uuid import uuid4
from urllib.request import Request, urlopen
from django import forms
from PIL import Image, ImageOps
import os
class ProductUpload(forms.Form):
    name=forms.CharField(max_length=255)
    description=forms.CharField(max_length=4000,widget=forms.Textarea)
    price=forms.DecimalField(max_digits=10,decimal_places=2,min_value=0)
    image=forms.ImageField(required=False)
    def clean_image(self):
        image=self.cleaned_data.get('image')
        if image and image.size>4*1024*1024: raise forms.ValidationError('Maximum image size is 4 MB.')
        return image
def store_image(image):
    service_key=os.environ.get('SUPABASE_SERVICE_KEY')
    if not service_key: raise RuntimeError('Image storage unavailable')
    with Image.open(image) as im:
        if im.width*im.height>16000000: raise ValueError('Image dimensions exceed limit')
        im=ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail((1400,1400))
        data=BytesIO(); im.save(data,format='JPEG',quality=86,optimize=True)
    path='images/'+uuid4().hex+'.jpg'
    req=Request('https://ehtjgdywsyvlshqpxbum.supabase.co/storage/v1/object/images/'+path,data=data.getvalue(),method='POST',headers={'Authorization':'Bearer '+service_key,'apikey':service_key,'Content-Type':'image/jpeg','x-upsert':'false'})
    with urlopen(req,timeout=10) as resp:
        if resp.status not in (200,201): raise RuntimeError('Upload unavailable')
    return MEDIA+path
@staff_member_required
@permission_required("yr_app.add_product",raise_exception=True)
def upload(request):
    form=ProductUpload()
    return render(request,'staff_upload.html',{'form':form})
@staff_member_required
@permission_required("yr_app.add_product",raise_exception=True)
@require_POST
def submit_product(request):
    form=ProductUpload(request.POST,request.FILES)
    if form.is_valid():
        try:
            image=form.cleaned_data['image']
            data={k:form.cleaned_data[k] for k in ('name','description','price')}
            if image: data['image_url']=store_image(image)
            Product.objects.create(**data)
            return redirect('/admin/yr_app/product/')
        except (OSError,RuntimeError,ValueError,DatabaseError):
            form.add_error(None,'Unable to save product. Check the storage and catalogue configuration.')
    return render(request,'staff_upload.html',{'form':form},status=400)
