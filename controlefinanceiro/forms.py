from django import forms
from .models import Movimentacao, Categoria, Orcamento, Recorrentes
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from decimal import Decimal



Usuario = get_user_model()


class CadastroUsuarioForm(UserCreationForm):

    class Meta:
        model = Usuario
        fields = ['username', 'password1', 'password2']


class LoginForm(forms.Form):

    username = forms.CharField(
        label='Usuário',
        widget=forms.TextInput(attrs={
            'placeholder': 'Digite seu usuário'
        })
    )

    password = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Digite sua senha'
        })
    )

class ReceitaForm(forms.ModelForm):

    class Meta:
        model = Movimentacao

        fields = [
            'descricao',
            'categoria',
            'valor',
            'data',
            'forma_pagamento',
            'observacao',
        ]

        widgets = {
            'descricao': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex.: Salário de novembro / Serviço X de freelancer'
            }),

            'categoria': forms.Select(attrs={
                'class': 'form-control'
            }),

            'valor': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0,00',
                'step': '0.01'
            }),

            'data': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'forma_pagamento': forms.Select(attrs={
                'class': 'form-control'
            }),

            'observacao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Observações...'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        usuario = kwargs.pop('usuario')

        super().__init__(*args, **kwargs)

        self.fields['categoria'].queryset = Categoria.objects.filter(
            usuario=usuario,
            tipo='R'
        )

class DespesaForm(forms.ModelForm):

    class Meta:
        model = Movimentacao

        fields = [
            'descricao',
            'categoria',
            'valor',
            'data',
            'forma_pagamento',
            'observacao',
        ]

        widgets = {
            'descricao': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex.: Aluguel'
            }),

            'categoria': forms.Select(attrs={
                'class': 'form-control'
            }),

            'valor': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0,00',
                'step': '0.01'
            }),

            'data': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'forma_pagamento': forms.Select(attrs={
                'class': 'form-control'
            }),

            'observacao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Observações...'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        usuario = kwargs.pop('usuario')

        super().__init__(*args, **kwargs)

        self.fields['categoria'].queryset = Categoria.objects.filter(
            usuario=usuario,
            tipo='D'
        )


class CategoriaForm(forms.ModelForm):

    class Meta:
        model = Categoria

        fields = ['nome', 'tipo']

        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Salário / Água / Lazer / Luz'
            }),

            'tipo': forms.Select(attrs={
                'class': 'form-control'
            }),
        }


from decimal import Decimal, InvalidOperation

from django import forms
from .models import Orcamento, Categoria


class OrcamentoForm(forms.ModelForm):

    limite = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '0,00',
            'inputmode': 'decimal'
        })
    )

    class Meta:
        model = Orcamento

        fields = ['categoria', 'mes', 'ano', 'limite']

        widgets = {

            'categoria': forms.Select(attrs={
                'class': 'form-select'
            }),

            'mes': forms.Select(
                choices=[
                    (1, 'Janeiro'),
                    (2, 'Fevereiro'),
                    (3, 'Março'),
                    (4, 'Abril'),
                    (5, 'Maio'),
                    (6, 'Junho'),
                    (7, 'Julho'),
                    (8, 'Agosto'),
                    (9, 'Setembro'),
                    (10, 'Outubro'),
                    (11, 'Novembro'),
                    (12, 'Dezembro'),
                ],
                attrs={'class': 'form-select'}
            ),

            'ano': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex.: 2026'
            }),

        }

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.usuario = usuario

        self.fields['categoria'].queryset = Categoria.objects.filter(
            usuario=usuario,
            tipo='D'
        )

    def clean_limite(self):
        valor = self.cleaned_data['limite'].strip()

        # Aceita vírgula ou ponto como separador decimal
        valor = valor.replace(',', '.')

        try:
            valor = Decimal(valor)
        except (InvalidOperation, ValueError):
            raise forms.ValidationError(
                'Informe um valor válido. Exemplo: 40,50.'
            )

        if valor <= 0:
            raise forms.ValidationError(
                'O limite deve ser maior que zero.'
            )

        return valor

    def clean(self):
        cleaned_data = super().clean()

        categoria = cleaned_data.get('categoria')
        mes = cleaned_data.get('mes')
        ano = cleaned_data.get('ano')

        if categoria and self.usuario:

            if categoria.usuario_id != self.usuario.id:
                raise forms.ValidationError('Categoria inválida.')

        if categoria and mes and ano and self.usuario:

            existe = Orcamento.objects.filter(
                usuario=self.usuario,
                categoria=categoria,
                mes=mes,
                ano=ano
            ).exclude(
                pk=self.instance.pk
            ).exists()

            if existe:
                raise forms.ValidationError(
                    'Já existe um orçamento para esta categoria neste mês e ano.'
                )

        return cleaned_data



class RecorrentesForm(forms.ModelForm):

    class Meta:
        model = Recorrentes

        fields = [
            'categoria',
            'descricao',
            'tipo',
            'valor',
            'frequencia',
            'data_inicio',
            'proxima_data',
            'data_fim',
            'ativa',
        ]

        widgets = {
            'categoria': forms.Select(attrs={
                'class': 'form-select'
            }),

            'descricao': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex.: Conta de internet'
            }),

            'tipo': forms.Select(attrs={
                'class': 'form-select'
            }),

            'valor': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0,00',
                'step': '0.01'
            }),

            'frequencia': forms.Select(attrs={
                'class': 'form-select'
            }),

            'data_inicio': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'proxima_data': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'data_fim': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'ativa': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.usuario = usuario

        self.fields['categoria'].queryset = Categoria.objects.filter(
            usuario=usuario
        )

    def clean(self):
        cleaned_data = super().clean()

        categoria = cleaned_data.get('categoria')
        tipo = cleaned_data.get('tipo')

        if categoria and tipo:
            if categoria.tipo != tipo:
                self.add_error(
                    'categoria',
                    'A categoria não corresponde ao tipo selecionado.'
                )

        return cleaned_data