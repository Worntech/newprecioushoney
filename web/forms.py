from django import forms
from django.forms import ModelForm, inlineformset_factory, modelformset_factory
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from .models import *


# ============================================================
# HELPERS
# ============================================================
class BootstrapFormMixin:
    """Apply Bootstrap classes automatically to form fields."""

    text_input_classes = "form-control"
    select_classes = "form-select"
    checkbox_classes = "form-check-input"
    textarea_classes = "form-control"

    def apply_bootstrap(self):
        for name, field in self.fields.items():
            widget = field.widget
            existing_class = widget.attrs.get("class", "")

            if isinstance(widget, forms.CheckboxInput):
                css = self.checkbox_classes
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                css = self.select_classes
            elif isinstance(widget, forms.Textarea):
                css = self.textarea_classes
            else:
                css = self.text_input_classes

            widget.attrs["class"] = f"{existing_class} {css}".strip()


# ============================================================
# ACCESS CONTROL / USERS / ROLES / PERMISSIONS
# Requires updated models.py with Role, AppPermission, and
# Staff.roles / Staff.direct_permissions.
# ============================================================
class MyUserForm(BootstrapFormMixin, UserCreationForm):
    class Meta:
        model = MyUser
        fields = ["email", "username", "password1", "password2"]
        widgets = {
            "email": forms.EmailInput(attrs={"placeholder": "Email address"}),
            "username": forms.TextInput(attrs={"placeholder": "Username"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()
        self.fields["password1"].widget.attrs.update({"placeholder": "Password"})
        self.fields["password2"].widget.attrs.update({"placeholder": "Confirm password"})

from django import forms
from .models import Role, AppPermission, Staff


class RoleForm(forms.ModelForm):
    permissions = forms.ModelMultipleChoiceField(
        queryset=AppPermission.objects.filter(is_active=True).order_by("module", "sort_order", "name"),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Permissions"
    )

    class Meta:
        model = Role
        fields = ["name", "description", "is_active", "permissions"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Mfano: Manager"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class AppPermissionForm(forms.ModelForm):
    class Meta:
        model = AppPermission
        fields = ["code", "name", "module", "description", "is_active", "sort_order"]
        widgets = {
            "code": forms.TextInput(attrs={"class": "form-control", "placeholder": "mfano: farmers.view"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "module": forms.TextInput(attrs={"class": "form-control", "placeholder": "mfano: farmers"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "sort_order": forms.NumberInput(attrs={"class": "form-control"}),
        }


class StaffAccessForm(forms.ModelForm):
    roles = forms.ModelMultipleChoiceField(
        queryset=Role.objects.filter(is_active=True).order_by("name"),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Roles / Designation"
    )

    direct_permissions = forms.ModelMultipleChoiceField(
        queryset=AppPermission.objects.filter(is_active=True).order_by("module", "sort_order", "name"),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Extra Direct Permissions"
    )

    class Meta:
        model = Staff
        fields = ["roles", "direct_permissions"]
        
class StaffForm(BootstrapFormMixin, ModelForm):
    class Meta:
        model = Staff
        fields = [
            "first_name", "middle_name", "last_name", "gender",
            "village", "ward", "district", "region",
            "designation",  # kept for legacy display/backward compatibility
            "mobile_number", "nin_number", "postal_code",
            "email", "username", "profile_picture",
            "roles", "direct_permissions",
        ]
        widgets = {
            "profile_picture": forms.ClearableFileInput(attrs={"accept": "image/*"}),
            "roles": forms.SelectMultiple(attrs={"size": 8}),
            "direct_permissions": forms.SelectMultiple(attrs={"size": 12}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()
        if "roles" in self.fields:
            self.fields["roles"].queryset = Role.objects.filter(is_active=True).order_by("name")
            self.fields["roles"].required = False
            self.fields["roles"].help_text = "Assign one or more roles to this staff member."
        if "direct_permissions" in self.fields:
            self.fields["direct_permissions"].queryset = AppPermission.objects.filter(is_active=True).order_by("module", "name")
            self.fields["direct_permissions"].required = False
            self.fields["direct_permissions"].help_text = "Optional direct permissions in addition to role permissions."


class RoleForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Role
        fields = ["name", "description", "is_active", "permissions"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Role description"}),
            "permissions": forms.SelectMultiple(attrs={"size": 16}),
            "is_active": forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()
        self.fields["permissions"].queryset = AppPermission.objects.filter(is_active=True).order_by("module", "name")
        self.fields["permissions"].required = False


class AppPermissionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = AppPermission
        fields = ["module", "code", "name", "description", "sort_order", "is_active"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Describe this permission"}),
            "sort_order": forms.NumberInput(attrs={"min": 0}),
            "is_active": forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()

    def clean_code(self):
        code = (self.cleaned_data.get("code") or "").strip()
        if "." not in code:
            raise ValidationError("Permission code should look like module.action e.g. users.view")
        return code


class StaffAccessForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Staff
        fields = ["roles", "direct_permissions"]
        widgets = {
            "roles": forms.SelectMultiple(attrs={"size": 10}),
            "direct_permissions": forms.SelectMultiple(attrs={"size": 16}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()
        self.fields["roles"].queryset = Role.objects.filter(is_active=True).order_by("name")
        self.fields["direct_permissions"].queryset = AppPermission.objects.filter(is_active=True).order_by("module", "name")
        self.fields["roles"].required = False
        self.fields["direct_permissions"].required = False


# ============================================================
# FARMERS / ASSETS / PURCHASES
# ============================================================
class FarmerForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Farmer
        fields = [
            "first_name", "middle_name", "last_name", "gender",
            "village", "ward", "district", "region",
            "mobile_number", "nin_number", "postal_code",
            "total_beehives", "ttb_beehives", "tch_beehives", "ktbh_beehives",
            "local_beehives", "colonized_beehives", "uncolonized_beehives",
            "mwanzo", "malengo", "muhamasishaji", "kiasi_mwisho",
            "kufanikisha_nin", "kusaidia_mazingira", "familia_mtazamo",
        ]
        widgets = {
            "mwanzo": forms.Textarea(attrs={"rows": 3}),
            "malengo": forms.Textarea(attrs={"rows": 3}),
            "muhamasishaji": forms.Textarea(attrs={"rows": 3}),
            "kiasi_mwisho": forms.Textarea(attrs={"rows": 3}),
            "kufanikisha_nin": forms.Textarea(attrs={"rows": 3}),
            "kusaidia_mazingira": forms.Textarea(attrs={"rows": 3}),
            "familia_mtazamo": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class AssetForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Asset
        fields = [
            "asset_name",
            "category",
            "assigned_to",
            "location",
            "purchase_date",
            "purchase_cost",
            "current_value",
            "depreciation_rate",
            "expected_life_years",
            "status",
            "condition",
            "warranty_expiry",
            "last_service_date",
            "next_service_due",
        ]
        widgets = {
            "purchase_date": forms.DateInput(attrs={"type": "date"}),
            "warranty_expiry": forms.DateInput(attrs={"type": "date"}),
            "last_service_date": forms.DateInput(attrs={"type": "date"}),
            "next_service_due": forms.DateInput(attrs={"type": "date"}),
            "depreciation_rate": forms.NumberInput(attrs={"step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()

    def clean_purchase_cost(self):
        cost = self.cleaned_data.get("purchase_cost")
        if cost is not None and cost < 0:
            raise forms.ValidationError("Purchase cost cannot be negative.")
        return cost

    def clean_current_value(self):
        value = self.cleaned_data.get("current_value")
        if value is not None and value < 0:
            raise forms.ValidationError("Current value cannot be negative.")
        return value


class AllAssetForm(forms.ModelForm):
    class Meta:
        model = AllAsset
        fields = "__all__"


class FarmerSearchForm(forms.Form):
    query = forms.CharField(label="Tafuta Farmer", max_length=100, required=False)


class PurchaseItemForm(forms.ModelForm):
    class Meta:
        model = PurchaseItem
        fields = ("barcode_data", "product_name", "quantity", "unit_price")
        widgets = {
            "barcode_data": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter barcode (optional)",
                "autocomplete": "off",
            }),
            "product_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Product name",
                "autocomplete": "off",
            }),
            "quantity": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "1",
                "min": "0",
                "placeholder": "Qty",
            }),
            "unit_price": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.01",
                "min": "0",
                "placeholder": "Price",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["barcode_data"].required = False
        self.fields["barcode_data"].widget = forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter barcode (optional)",
            "autocomplete": "off",
        })


PurchaseItemFormSet = inlineformset_factory(
    parent_model=Purchase,
    model=PurchaseItem,
    form=PurchaseItemForm,
    fields=("barcode_data", "product_name", "quantity", "unit_price"),
    extra=0,
    can_delete=True,
)


# ============================================================
# CUSTOMERS / PRODUCTS / SALES
# ============================================================
class CustomerForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Customer
        exclude = ("code", "created_at", "updated_at")
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Maelezo ya ziada"}),
            "payment_terms": forms.Select(),
            "credit_limit": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "is_active": forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()
        self.fields["name"].widget.attrs.setdefault("placeholder", "Jina la mteja / kampuni")


class ProductForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "description", "unit", "stock", "unit_price", "is_active"]
        widgets = {
            # fixed: Product.name is a CharField in your models, not a choices field
            "name": forms.TextInput(attrs={"placeholder": "Product name"}),
            "description": forms.Textarea(attrs={"rows": 2}),
            "unit": forms.Select(),
            "stock": forms.NumberInput(attrs={"min": 0}),
            "unit_price": forms.NumberInput(attrs={"step": "0.01", "min": 0}),
            "is_active": forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class ProductAdditionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ProductAdditionHistory
        fields = ["product", "quantity", "note"]
        widgets = {
            "product": forms.Select(),
            "quantity": forms.NumberInput(attrs={"min": 1}),
            "note": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class SalesOrderForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = SalesOrder
        fields = ("customer", "notes")
        widgets = {
            "customer": forms.Select(),
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Notes (optional)"}),
        }

    def __init__(self, *args, **kwargs):
        disable_customer = kwargs.pop("disable_customer", False)
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()
        if disable_customer and "customer" in self.fields:
            self.fields["customer"].disabled = True


class SalesOrderItemForm(forms.ModelForm):
    class Meta:
        model = SalesOrderItem
        fields = ("product", "quantity", "unit_price")
        widgets = {
            "product": forms.Select(attrs={"class": "form-select"}),
            "quantity": forms.NumberInput(attrs={"class": "form-control", "min": "1", "step": "1", "placeholder": "Qty"}),
            "unit_price": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "0.01", "placeholder": "Price"}),
        }


SalesOrderItemCreateFormSet = modelformset_factory(
    SalesOrderItem,
    form=SalesOrderItemForm,
    fields=("product", "quantity", "unit_price"),
    extra=1,
    can_delete=True,
)


SalesOrderItemInlineFormSet = inlineformset_factory(
    SalesOrder,
    SalesOrderItem,
    form=SalesOrderItemForm,
    fields=("product", "quantity", "unit_price"),
    extra=0,
    can_delete=True,
    fk_name="order",
)


# ============================================================
# PRODUCT SELL / COMMENTS / MONEY / SALARY
# ============================================================
class ProductSellForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ProductSell
        fields = ["seller_name", "product_name", "barcode", "amount", "weight"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class CommentProductSellForm(forms.ModelForm):
    content = forms.CharField(
        label=False,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 4,
            "id": "content",
            "placeholder": "Write Your Comment Here",
        })
    )

    class Meta:
        model = CommentProductSell
        fields = ("content",)


class MasterAmountForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = MasterAmount
        fields = ["amount"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class VendorAmountForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = VendorAmount
        fields = ["amount"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class MoneyRequestForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = MoneyRequest
        fields = ["amount", "purpose"]
        widgets = {
            "purpose": forms.Textarea(attrs={"rows": 3, "placeholder": "Purpose"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class CommentMoneyRequestForm(forms.ModelForm):
    content = forms.CharField(
        label=False,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 4,
            "id": "content",
            "placeholder": "Write Your Comment Here",
        })
    )

    class Meta:
        model = CommentMoneyRequest
        fields = ("content",)


class MoneyinForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Moneyin
        fields = ["amount", "money_source", "money_processor"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class MoneyoutForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Moneyout
        fields = ["amount", "purpose", "money_user"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class SalaryForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Salary
        fields = ["amount", "payed_Name", "paymentperiod"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class CommentProductForm(forms.ModelForm):
    content = forms.CharField(
        label=False,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 4,
            "id": "content",
            "placeholder": "Write Your Comment Here",
        })
    )

    class Meta:
        model = CommentProduct
        fields = ("content",)


class CommentMaterialForm(forms.ModelForm):
    content = forms.CharField(
        label=False,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 4,
            "id": "content",
            "placeholder": "Write Your Comment Here",
        })
    )

    class Meta:
        model = CommentMaterial
        fields = ("content",)


class ProductinForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Productin
        fields = ["honey", "wax"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class ProductoutForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Productout
        fields = ["wax", "honey"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class ContactForm(BootstrapFormMixin, ModelForm):
    class Meta:
        model = Contact
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class QRCodeForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = QRCode
        fields = ["qr_code_name", "image"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


# ============================================================
# MATERIALS
# ============================================================
class MaterialForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Material
        fields = ["name", "unit", "stock", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Material name"}),
            "unit": forms.Select(),
            "stock": forms.NumberInput(attrs={"min": 0}),
            "is_active": forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class MaterialReceiptForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = MaterialReceipt
        fields = ["material", "quantity", "status", "note"]
        widgets = {
            "material": forms.Select(),
            "quantity": forms.NumberInput(attrs={"min": 1}),
            "status": forms.Select(),
            "note": forms.Textarea(attrs={"rows": 3, "placeholder": "Optional note"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class MaterialRequisitionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = MaterialRequisition
        fields = ["material", "quantity", "status", "note"]
        widgets = {
            "material": forms.Select(),
            "quantity": forms.NumberInput(attrs={"min": 1}),
            "status": forms.Select(),
            "note": forms.Textarea(attrs={"rows": 3, "placeholder": "Reason / usage"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


# ============================================================
# PARTY / LOANS / REPAYMENTS
# ============================================================
class PartyForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Party
        fields = ["name", "email", "phone", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Party name"}),
            "email": forms.EmailInput(),
            "phone": forms.TextInput(),
            "is_active": forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class LoanForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Loan
        fields = ["party", "type", "amount", "note"]
        widgets = {
            "party": forms.Select(),
            "type": forms.Select(),
            "amount": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "note": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class RepaymentForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Repayment
        fields = ["party", "type", "amount", "note"]
        widgets = {
            "party": forms.Select(),
            "type": forms.Select(),
            "amount": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "note": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


# from django.forms import ModelForm
# from django import forms
# from .models import *

# from django.contrib.auth.forms import UserCreationForm
# from .models import QRCode
# from .models import Farmer

# from django.forms import inlineformset_factory
# from .models import Purchase, PurchaseItem

# from django.forms import modelformset_factory, inlineformset_factory
# from .models import SalesOrder, SalesOrderItem

# class MyUserForm(UserCreationForm):
#     class Meta:
#         model = MyUser
#         fields = ['email', 'username']

# class StaffForm(ModelForm):
#     class Meta:
#         model = Staff
#         fields = ['first_name', 'middle_name', 'last_name', 'gender', 'village', 'ward', 'district', 'region', 'designation', 'mobile_number', 'nin_number', 'postal_code', 'email', 'username', 'profile_picture']

# class FarmerForm(forms.ModelForm):
#     class Meta:
#         model = Farmer
#         fields = ['first_name', 'middle_name', 'last_name', 'gender', 'village', 'ward', 'district', 'region', 'mobile_number', 'nin_number', 'postal_code', 'total_beehives', 'ttb_beehives', 'tch_beehives', 'ktbh_beehives', 'local_beehives', 'colonized_beehives', 'uncolonized_beehives', 'mwanzo', 'malengo', 'muhamasishaji', 'kiasi_mwisho', 'kufanikisha_nin', 'kusaidia_mazingira', 'familia_mtazamo']

# class AssetForm(forms.ModelForm):
#     class Meta:
#         model = Asset
#         fields = [
#             'asset_name',
#             'category',
#             'assigned_to',
#             'location',
#             'purchase_date',
#             'purchase_cost',
#             'current_value',
#             'depreciation_rate',
#             'expected_life_years',
#             'status',
#             'condition',
#             'warranty_expiry',
#             'last_service_date',
#             'next_service_due',
#             'assigned_to',
#         ]

#         widgets = {
#             'purchase_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
#             'warranty_expiry': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
#             'last_service_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
#             'next_service_due': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
#             'asset_name': forms.TextInput(attrs={'class': 'form-control'}),
#             'location': forms.TextInput(attrs={'class': 'form-control'}),
#             'purchase_cost': forms.NumberInput(attrs={'class': 'form-control'}),
#             'current_value': forms.NumberInput(attrs={'class': 'form-control'}),
#             'depreciation_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
#             'expected_life_years': forms.NumberInput(attrs={'class': 'form-control'}),
#             'status': forms.Select(attrs={'class': 'form-control'}),
#             'condition': forms.Select(attrs={'class': 'form-control'}),
#             'category': forms.Select(attrs={'class': 'form-control'}),
#             # 'assigned_to': forms.Select(attrs={'class': 'form-control'}),
#             'assigned_to': forms.TextInput(attrs={'class': 'form-control'}),
#         }

#     def clean_purchase_cost(self):
#         cost = self.cleaned_data.get('purchase_cost')
#         if cost is not None and cost < 0:
#             raise forms.ValidationError("Purchase cost cannot be negative.")
#         return cost

#     def clean_current_value(self):
#         value = self.cleaned_data.get('current_value')
#         if value is not None and value < 0:
#             raise forms.ValidationError("Current value cannot be negative.")
#         return value
        
# class AllAssetForm(forms.ModelForm):
#     class Meta:
#         model = AllAsset
#         fields = '__all__'

# class FarmerSearchForm(forms.Form):
#     query = forms.CharField(label="Tafuta Farmer", max_length=100)
    

# # PurchaseItemFormSet = inlineformset_factory(
# #     parent_model=Purchase,
# #     model=PurchaseItem,
# #     fields=("barcode_data", "product_name", "quantity", "unit_price"),
# #     extra=0,
# #     can_delete=True,
# #     # fk_name="purchase",  # UNAHITAJI HII tu kama FK si 'purchase'
# # )

# class PurchaseItemForm(forms.ModelForm):
#     class Meta:
#         model = PurchaseItem
#         fields = ("barcode_data", "product_name", "quantity", "unit_price")
#         widgets = {
#             "barcode_data": forms.TextInput(attrs={
#                 "class": "form-control",
#                 "placeholder": "Enter barcode (optional)",
#                 "autocomplete": "off",
#             }),
#             "product_name": forms.TextInput(attrs={
#                 "class": "form-control",
#                 "placeholder": "Product name",
#                 "autocomplete": "off",
#             }),
#             "quantity": forms.NumberInput(attrs={
#                 "class": "form-control",
#                 "step": "1",
#                 "min": "0",
#                 "placeholder": "Qty",
#             }),
#             "unit_price": forms.NumberInput(attrs={
#                 "class": "form-control",
#                 "step": "0.01",
#                 "min": "0",
#                 "placeholder": "Price",
#             }),
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         # 🔒 Force kuwa TextInput (ikizidi kubadilishwa mahali pengine)
#         self.fields["barcode_data"].required = False
#         self.fields["barcode_data"].widget = forms.TextInput(attrs={
#             "class": "form-control",
#             "placeholder": "Enter barcode (optional)",
#             "autocomplete": "off",
#         })


# PurchaseItemFormSet = inlineformset_factory(
#     parent_model=Purchase,
#     model=PurchaseItem,
#     form=PurchaseItemForm,
#     fields=("barcode_data", "product_name", "quantity", "unit_price"),
#     extra=0,          # rows mpya utaongeza kwa JS
#     can_delete=True,
#     # fk_name="purchase",
# )

# class CustomerForm(forms.ModelForm):
#     class Meta:
#         model = Customer
#         exclude = ("code", "created_at", "updated_at")
#         widgets = {
#             "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Jina la mteja/ kampuni"}),
#             "company_name": forms.TextInput(attrs={"class": "form-control"}),
#             "contact_person": forms.TextInput(attrs={"class": "form-control"}),
#             "phone": forms.TextInput(attrs={"class": "form-control"}),
#             "alt_phone": forms.TextInput(attrs={"class": "form-control"}),
#             "email": forms.EmailInput(attrs={"class": "form-control"}),
#             "alt_email": forms.EmailInput(attrs={"class": "form-control"}),
#             "address_line1": forms.TextInput(attrs={"class": "form-control"}),
#             "address_line2": forms.TextInput(attrs={"class": "form-control"}),
#             "city": forms.TextInput(attrs={"class": "form-control"}),
#             "region": forms.TextInput(attrs={"class": "form-control"}),
#             "country": forms.TextInput(attrs={"class": "form-control"}),
#             "postal_code": forms.TextInput(attrs={"class": "form-control"}),
#             "tin": forms.TextInput(attrs={"class": "form-control"}),
#             "vat_number": forms.TextInput(attrs={"class": "form-control"}),
#             "payment_terms": forms.Select(attrs={"class": "form-select"}),
#             "credit_limit": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0"}),
#             "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
#             "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Maelezo ya ziada"}),
#         }
        
# class ProductForm(forms.ModelForm):
#     class Meta:
#         model = Product
#         fields = ["name", "description", "unit", "stock", "unit_price", "is_active"]
#         widgets = {
#             "name": forms.Select(attrs={"class": "form-select"}),  # Chaguo la bidhaa ulizotaja
#             "description": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
#             "unit": forms.Select(attrs={"class": "form-select"}),
#             "stock": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
#             "unit_price": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": 0}),
#             "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
#         }


# class ProductAdditionForm(forms.ModelForm):
#     class Meta:
#         model = ProductAdditionHistory
#         fields = ["product", "quantity", "note"]
#         widgets = {
#             "product": forms.Select(attrs={"class": "form-select"}),
#             "quantity": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
#             "note": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
#         }
        

# class SalesOrderForm(forms.ModelForm):
#     class Meta:
#         model = SalesOrder
#         fields = ("customer", "notes")
#         widgets = {
#             "customer": forms.Select(attrs={"class": "form-select"}),
#             "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Notes (optional)"}),
#         }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         # mara nyingi kwenye "create-for-customer" tunam-fix customer
#         if "customer" in self.fields:
#             self.fields["customer"].widget.attrs["readonly"] = True
#             self.fields["customer"].disabled = True  # huzuia kubadilishwa client-side


# class SalesOrderItemForm(forms.ModelForm):
#     class Meta:
#         model = SalesOrderItem
#         fields = ("product", "quantity", "unit_price")
#         widgets = {
#             "product": forms.Select(attrs={"class": "form-select"}),
#             "quantity": forms.NumberInput(attrs={"class": "form-control", "min": "1", "step": "1", "placeholder": "Qty"}),
#             "unit_price": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "0.01", "placeholder": "Price"}),
#         }

# # CREATE PAGE: tumia ModelFormSet (bila instance) — order bado haija-save
# SalesOrderItemCreateFormSet = modelformset_factory(
#     SalesOrderItem,
#     form=SalesOrderItemForm,
#     fields=("product", "quantity", "unit_price"),
#     extra=1,
#     can_delete=True,   # kufuta rows kabla ya submit (JS pia inashughulikia)
# )

# # EDIT PAGE: tumia InlineFormSet (na instance=order) — kufuta/update/add kwenye DB
# SalesOrderItemInlineFormSet = inlineformset_factory(
#     SalesOrder,
#     SalesOrderItem,
#     form=SalesOrderItemForm,
#     fields=("product", "quantity", "unit_price"),
#     extra=0,
#     can_delete=True,
#     fk_name="order",
# )

      
# class ProductSellForm(forms.ModelForm):
#     class Meta:
#         model = ProductSell
#         fields = ['seller_name', 'product_name', 'barcode', 'amount', 'weight']
        
# class CommentProductSellForm(forms.ModelForm):
#     content = forms.CharField(
#         label=False,
#         widget=forms.Textarea(attrs={

#             'rows': '4',
#             'id': 'content',
#             'placeholder' : 'Write Your Comment Here',
#         }))
#     class Meta:
#         model = CommentProductSell
#         fields = ('content',)
        
# class MasterAmountForm(forms.ModelForm):
#     class Meta:
#         model = MasterAmount
#         fields = ['amount']
        
# class VendorAmountForm(forms.ModelForm):
#     class Meta:
#         model = VendorAmount
#         fields = ['amount']
        
# class MoneyRequestForm(forms.ModelForm):
#     class Meta:
#         model = MoneyRequest
#         fields = ['amount', 'purpose']
        
# class CommentMoneyRequestForm(forms.ModelForm):
#     content = forms.CharField(
#         label=False,
#         widget=forms.Textarea(attrs={

#             'rows': '4',
#             'id': 'content',
#             'placeholder' : 'Write Your Comment Here',
#         }))
#     class Meta:
#         model = CommentMoneyRequest
#         fields = ('content',)
        
# class MoneyinForm(forms.ModelForm):
#     class Meta:
#         model = Moneyin
#         fields = ['amount', 'money_source', 'money_processor']

# class MoneyoutForm(forms.ModelForm):
#     class Meta:
#         model = Moneyout
#         fields = ['amount', 'purpose', 'money_user']
              
# class SalaryForm(forms.ModelForm):
#     class Meta:
#         model = Salary
#         fields = ['amount', 'payed_Name', 'paymentperiod']
        
        
# class CommentProductForm(forms.ModelForm):
#     content = forms.CharField(
#         label=False,
#         widget=forms.Textarea(attrs={

#             'rows': '4',
#             'id': 'content',
#             'placeholder' : 'Write Your Comment Here',
#         }))
#     class Meta:
#         model = CommentProduct
#         fields = ('content',)
        
# class CommentMaterialForm(forms.ModelForm):
#     content = forms.CharField(
#         label=False,
#         widget=forms.Textarea(attrs={

#             'rows': '4',
#             'id': 'content',
#             'placeholder' : 'Write Your Comment Here',
#         }))
#     class Meta:
#         model = CommentMaterial
#         fields = ('content',)


# class ProductinForm(forms.ModelForm):
#     class Meta:
#         model = Productin
#         fields = ['honey', 'wax']
        
# class ProductoutForm(forms.ModelForm):
#     class Meta:
#         model = Productout
#         fields = ['wax', 'honey']
        
              
# class ContactForm(ModelForm):
#     class Meta:
#         model = Contact
#         fields = '__all__'

# class QRCodeForm(forms.ModelForm):
#     class Meta:
#         model = QRCode
#         fields = ['qr_code_name', 'image']



# ################## for materials ##################
# class MaterialForm(forms.ModelForm):
#     class Meta:
#         model = Material
#         fields = ["name", "unit", "stock", "is_active"]
#         widgets = {
#             "name": forms.TextInput(attrs={"class":"form-control", "placeholder":"Material name"}),
#             "unit": forms.Select(attrs={"class":"form-select"}),
#             "stock": forms.NumberInput(attrs={"class":"form-control", "min":0}),
#             "is_active": forms.CheckboxInput(attrs={"class":"form-check-input"}),
#         }

# class MaterialReceiptForm(forms.ModelForm):
#     class Meta:
#         model = MaterialReceipt
#         fields = ["material", "quantity", "status", "note"]
#         widgets = {
#             "material": forms.Select(attrs={"class":"form-select"}),
#             "quantity": forms.NumberInput(attrs={"class":"form-control", "min":1}),
#             "status": forms.Select(attrs={"class":"form-select"}),
#             "note": forms.Textarea(attrs={"class":"form-control", "rows":3, "placeholder":"Optional note"}),
#         }

# class MaterialRequisitionForm(forms.ModelForm):
#     class Meta:
#         model = MaterialRequisition
#         fields = ["material", "quantity", "status", "note"]
#         widgets = {
#             "material": forms.Select(attrs={"class":"form-select"}),
#             "quantity": forms.NumberInput(attrs={"class":"form-control", "min":1}),
#             "status": forms.Select(attrs={"class":"form-select"}),
#             "note": forms.Textarea(attrs={"class":"form-control", "rows":3, "placeholder":"Reason / usage"}),
#         }
        
        
        
        
        
        
        
        
# class PartyForm(forms.ModelForm):
#     class Meta:
#         model = Party
#         fields = ["name", "email", "phone", "is_active"]
#         widgets = {
#             "name": forms.TextInput(attrs={"class":"form-control", "placeholder":"Party name"}),
#             "email": forms.EmailInput(attrs={"class":"form-control"}),
#             "phone": forms.TextInput(attrs={"class":"form-control"}),
#             "is_active": forms.CheckboxInput(attrs={"class":"form-check-input"}),
#         }

# class LoanForm(forms.ModelForm):
#     class Meta:
#         model = Loan
#         fields = ["party", "type", "amount", "note"]
#         widgets = {
#             "party": forms.Select(attrs={"class":"form-select"}),
#             "type": forms.Select(attrs={"class":"form-select"}),
#             "amount": forms.NumberInput(attrs={"class":"form-control", "min":"0", "step":"0.01"}),
#             "note": forms.Textarea(attrs={"class":"form-control", "rows":3}),
#         }

# class RepaymentForm(forms.ModelForm):
#     class Meta:
#         model = Repayment
#         fields = ["party", "type", "amount", "note"]
#         widgets = {
#             "party": forms.Select(attrs={"class":"form-select"}),
#             "type": forms.Select(attrs={"class":"form-select"}),
#             "amount": forms.NumberInput(attrs={"class":"form-control", "min":"0", "step":"0.01"}),
#             "note": forms.Textarea(attrs={"class":"form-control", "rows":3}),
#         }