from django import forms
from .models import ContactMessage, Product1

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Your Full Name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control', 'placeholder': 'Your Email Address'
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Subject'
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 5, 'placeholder': 'Write your message here...'
            }),
        }

class Product1Form(forms.ModelForm):
    class Meta:
        model = Product1
        fields = ['name', 'sku', 'description', 'price', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Product name'}),
            'sku': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'SKU'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Product description', 'rows': 4}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Product price'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }
