# ponto/forms.py

from django import forms
from .models import Funcionario 

# --- Formulário de Cadastro de Funcionário ---
class FuncionarioForm(forms.ModelForm):
    # Campo de confirmação de senha
    confirmacao_senha = forms.CharField(
        label='Confirme a Senha', 
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        help_text='Digite a senha novamente para confirmação.'
    )

    class Meta:
        model = Funcionario
        # Incluindo o campo 'senha'
        fields = ['nome', 'cpf', 'cargo', 'senha'] 
        
        labels = {
            'nome': 'Nome Completo',
            'cpf': 'CPF (apenas números)',
            'cargo': 'Cargo / Função',
            'senha': 'Senha (para registrar ponto)',
        }
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Maria da Silva'}),
            'cpf': forms.TextInput(attrs={'class': 'form-control', 'type': 'text', 'placeholder': 'Apenas números'}),
            'cargo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Desenvolvedor'}),
            'senha': forms.PasswordInput(attrs={'class': 'form-control'}),
        }
    
    # Validação para garantir que a senha e a confirmação são iguais
    def clean(self):
        cleaned_data = super().clean()
        senha = cleaned_data.get("senha")
        confirmacao_senha = cleaned_data.get("confirmacao_senha")

        if senha and confirmacao_senha and senha != confirmacao_senha:
            raise forms.ValidationError(
                "As senhas não coincidem."
            )
        return cleaned_data

# --- Formulário de Identificação (Bater Ponto) ---
class IdentificacaoForm(forms.Form):
    cpf = forms.CharField(
        label='CPF',
        max_length=11,
        min_length=11,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Digite seu CPF (apenas números)', 'autofocus': True}),
        error_messages={'required': 'O campo CPF é obrigatório.'}
    )
    senha = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Digite sua senha'}),
        error_messages={'required': 'O campo Senha é obrigatório.'}
    )