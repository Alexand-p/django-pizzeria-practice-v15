from django import forms
from django.contrib.auth.models import User

from .models import (
    Client,
    Courier,
    EmployeeProfile,
    Pizza,
    phone_validator,
    validate_age_18,
)


class EmployeeRegistrationForm(forms.Form):
    username = forms.CharField(
        label="Логин",
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Введите логин",
            }
        ),
    )

    first_name = forms.CharField(
        label="Имя",
        max_length=100,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Введите имя",
            }
        ),
    )

    last_name = forms.CharField(
        label="Фамилия",
        max_length=100,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Введите фамилию",
            }
        ),
    )

    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "example@mail.com",
            }
        ),
    )

    birth_date = forms.DateField(
        label="Дата рождения",
        widget=forms.DateInput(
            attrs={
                "type": "date",
            }
        ),
    )

    phone = forms.CharField(
        label="Телефон",
        validators=[phone_validator],
        widget=forms.TextInput(
            attrs={
                "placeholder": "+375 (29) 123-45-67",
                "pattern": r"\+375 \((25|29|33|44)\) [0-9]{3}-[0-9]{2}-[0-9]{2}",
            }
        ),
    )

    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Введите пароль",
            }
        ),
    )

    password_repeat = forms.CharField(
        label="Повторите пароль",
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Повторите пароль",
            }
        ),
    )

    def clean_username(self):
        username = self.cleaned_data["username"]

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Пользователь с таким логином уже существует.")

        return username

    def clean_birth_date(self):
        birth_date = self.cleaned_data["birth_date"]
        validate_age_18(birth_date)
        return birth_date

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        password_repeat = cleaned_data.get("password_repeat")

        if password and password_repeat and password != password_repeat:
            raise forms.ValidationError("Пароли не совпадают.")

        return cleaned_data

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data["username"],
            password=self.cleaned_data["password"],
            email=self.cleaned_data["email"],
            first_name=self.cleaned_data["first_name"],
            last_name=self.cleaned_data["last_name"],
        )

        EmployeeProfile.objects.create(
            user=user,
            birth_date=self.cleaned_data["birth_date"],
            phone=self.cleaned_data["phone"],
            position="Сотрудник",
        )

        return user


class PizzaForm(forms.ModelForm):
    class Meta:
        model = Pizza
        fields = [
            "name",
            "category",
            "size",
            "sauces",
            "description",
            "unit",
            "price",
            "is_active",
        ]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "placeholder": "Название пиццы",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Описание пиццы",
                }
            ),
            "unit": forms.TextInput(
                attrs={
                    "placeholder": "шт.",
                }
            ),
            "price": forms.NumberInput(
                attrs={
                    "min": "0.01",
                    "step": "0.01",
                }
            ),
            "sauces": forms.CheckboxSelectMultiple(),
        }


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = [
            "first_name",
            "last_name",
            "birth_date",
            "phone",
            "email",
            "address",
        ]

        widgets = {
            "first_name": forms.TextInput(
                attrs={
                    "placeholder": "Имя клиента",
                }
            ),
            "last_name": forms.TextInput(
                attrs={
                    "placeholder": "Фамилия клиента",
                }
            ),
            "birth_date": forms.DateInput(
                attrs={
                    "type": "date",
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "placeholder": "+375 (29) 123-45-67",
                    "pattern": r"\+375 \((25|29|33|44)\) [0-9]{3}-[0-9]{2}-[0-9]{2}",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "placeholder": "client@example.com",
                }
            ),
            "address": forms.TextInput(
                attrs={
                    "placeholder": "Адрес доставки",
                }
            ),
        }


class CourierForm(forms.ModelForm):
    class Meta:
        model = Courier
        fields = [
            "first_name",
            "last_name",
            "birth_date",
            "phone",
            "is_active",
        ]

        widgets = {
            "first_name": forms.TextInput(
                attrs={
                    "placeholder": "Имя курьера",
                }
            ),
            "last_name": forms.TextInput(
                attrs={
                    "placeholder": "Фамилия курьера",
                }
            ),
            "birth_date": forms.DateInput(
                attrs={
                    "type": "date",
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "placeholder": "+375 (29) 123-45-67",
                    "pattern": r"\+375 \((25|29|33|44)\) [0-9]{3}-[0-9]{2}-[0-9]{2}",
                }
            ),
        }
from .models import Review

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {'text': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Расскажите о заказе'})}


class CheckoutForm(forms.ModelForm):
    payment_method = forms.ChoiceField(
        label="Демонстрационный способ оплаты",
        choices=[("cash", "Наличными курьеру (демо)"), ("card_demo", "Банковская карта (только демонстрация)")],
        initial="cash",
    )

    class Meta:
        model = Client
        fields = ["first_name", "last_name", "birth_date", "phone", "email", "address"]
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date", "required": True}),
            "phone": forms.TextInput(attrs={"placeholder": "+375 (29) 123-45-67", "pattern": r"\+375 \((25|29|33|44)\) [0-9]{3}-[0-9]{2}-[0-9]{2}"}),
            "email": forms.EmailInput(attrs={"placeholder": "name@example.com"}),
            "address": forms.TextInput(attrs={"placeholder": "Город, улица, дом, квартира"}),
        }
