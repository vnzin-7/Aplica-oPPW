# ponto/forms.py
from django import forms
from .models import Funcionario 

# --- Formulário de Cadastro de Funcionário ---
class FuncionarioForm(forms.ModelForm):
    # Campo de Senha para Cadastro (será usado para salvar)
    senha = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Defina sua Senha'}),
        min_length=6 # Exemplo de validação mínima
    )
    # Campo de Confirmação de Senha (apenas para validação no formulário)
    confirmacao_senha = forms.CharField(
        label='Confirmar Senha',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirme sua Senha'})
    )
    
    # Sobrescreve o campo CPF
    cpf = forms.CharField(max_length=11, min_length=11, 
                          widget=forms.TextInput(attrs={'placeholder': 'Apenas números'}))

    # Método de validação customizada para garantir que as senhas sejam iguais
    def clean(self):
        cleaned_data = super().clean()
        senha = cleaned_data.get("senha")
        confirmacao_senha = cleaned_data.get("confirmacao_senha")

        if senha and confirmacao_senha and senha != confirmacao_senha:
            raise forms.ValidationError(
                "As senhas não coincidem. Por favor, digite novamente."
            )
        return cleaned_data

    class Meta:
        model = Funcionario
        # Incluímos 'senha' aqui, mas excluímos 'confirmacao_senha' (é um campo temporário)
        fields = ['nome', 'cpf', 'cargo', 'senha'] 
        
        labels = {
            'nome': 'Nome Completo',
            'cpf': 'CPF (apenas números)',
            'cargo': 'Cargo / Função',
        }
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'cpf': forms.TextInput(attrs={'class': 'form-control', 'type': 'text'}),
            'cargo': forms.TextInput(attrs={'class': 'form-control'}),
            # Note que a senha e a confirmação já estão definidas acima
        }

# --- Formulário de Identificação (Bater Ponto / Login) ---
class IdentificacaoForm(forms.Form):
    cpf = forms.CharField(
        label='CPF (Apenas números):',
        max_length=11,
        min_length=11,
        widget=forms.TextInput(attrs={'placeholder': 'Digite seu CPF (apenas números)', 'autofocus': True}),
        error_messages={'required': 'O campo CPF é obrigatório.'}
    )
    # NOVO CAMPO: Senha para Login
    senha = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={'placeholder': 'Digite sua Senha'}),
        error_messages={'required': 'O campo Senha é obrigatório.'}
    )