from django.contrib import admin
from django import forms
from .models import Product, PageView
from .views import safe_image
class ProductForm(forms.ModelForm):
    class Meta:
        model=Product
        fields=('name','description','price','image_url')
    def clean_price(self):
        p=self.cleaned_data['price']
        if p<0: raise forms.ValidationError('Price must be nonnegative')
        return p
    def clean_image_url(self):
        url=self.cleaned_data.get('image_url')
        if url and not safe_image(url): raise forms.ValidationError('Use the original secure public product image storage URL.')
        return url
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form=ProductForm
    list_display=('name','price','updated_at')
    search_fields=('name','description')
    fields=('name','description','price','image_url','order_count')
    readonly_fields=('order_count',)
admin.site.site_header='Radhe Kunjika Creations | Catalogue'
