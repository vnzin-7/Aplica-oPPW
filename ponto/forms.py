# ponto/forms.py

from django import forms
# Supondo que você tem o campo 'cargo' no seu models.py:
from .models import Funcionario 

# --- Formulário de Cadastro de Funcionário ---
class FuncionarioForm(forms.ModelForm):
    # Sobrescreve o campo CPF para garantir que só aceite dígitos (opcional, mas bom)
    cpf = forms.CharField(max_length=11, min_length=11, 
                          widget=forms.TextInput(attrs={'placeholder': 'Apenas números'}))

    class Meta:
        model = Funcionario
        # INCLUINDO O CAMPO 'CARGO' AQUI:
        fields = ['nome', 'cpf', 'cargo'] 
        
        labels = {
            'nome': 'Nome Completo',
            'cpf': 'CPF (apenas números)',
            'cargo': 'Cargo / Função', # <--- NOVO LABEL PARA O CAMPO
        }
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'cpf': forms.TextInput(attrs={'class': 'form-control', 'type': 'text'}),
            'cargo': forms.TextInput(attrs={'class': 'form-control'}), # <--- NOVO WIDGET
        }

# --- Formulário de Identificação (Bater Ponto) ---
class IdentificacaoForm(forms.Form):
    cpf = forms.CharField(
        label='CPF para Bater Ponto',
        max_length=11,
        min_length=11,
        widget=forms.TextInput(attrs={'placeholder': 'Digite seu CPF (apenas números)', 'autofocus': True}),
        error_messages={'required': 'O campo CPF é obrigatório.'}
    )