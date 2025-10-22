# ponto/views.py

from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.db import IntegrityError
from django.utils import timezone
from .models import Funcionario, RegistroPonto
from .forms import FuncionarioForm, IdentificacaoForm 
from datetime import date 


# --- View 1: TELA INICIAL: IDENTIFICAÇÃO (Mapeada para /) ---
def identificar_funcionario(request):
    """Carrega o formulário de CPF para identificação."""
    form = IdentificacaoForm()
    return render(request, 'ponto/form_identificar.html', {'form': form})

# --- View 2: TELA DE LISTAGEM (Mapeada para /lista/) ---
# Em uma aplicação real, esta view seria protegida por um @login_required.
def listar_funcionarios(request):
    """Carrega a lista de todos os funcionários (o antigo index)."""
    funcionarios = Funcionario.objects.all().order_by('nome')
    return render(request, 'ponto/index.html', {'funcionarios': funcionarios})

# --- View 3: ROTEDOR PRINCIPAL: PROCESSA PONTO OU REDIRECIONA PARA CADASTRO ---
@require_http_methods(["POST"])
def processar_ponto_ou_cadastro(request):
    cpf = request.POST.get('cpf')
    
    # 1. Validação simples do CPF
    if not cpf or len(cpf) != 11 or not cpf.isdigit():
        mensagem = 'O CPF deve ter 11 dígitos e conter apenas números.'
        return render(request, 'ponto/erro.html', {'mensagem': mensagem})
    
    try:
        # 2. Tenta encontrar o funcionário
        funcionario = Funcionario.objects.get(cpf=cpf)
        
        # --- FUNCIONÁRIO ENCONTRADO: PROCESSA O PONTO ---
        hoje = timezone.localdate()
        hora_agora = timezone.localtime().time()
        
        registro_aberto = RegistroPonto.objects.filter(
            funcionario=funcionario, 
            data=hoje, 
            hora_saida__isnull=True
        ).first()

        if registro_aberto:
            # REGISTRA SAÍDA
            registro_aberto.hora_saida = hora_agora
            registro_aberto.save()
            mensagem = "Saída registrada com sucesso!"
            registro = registro_aberto
        else:
            # REGISTRA ENTRADA
            try:
                registro = RegistroPonto.objects.create(
                    funcionario=funcionario,
                    data=hoje,
                    hora_entrada=hora_agora
                )
                mensagem = "Entrada registrada com sucesso!"
            
            except IntegrityError: 
                mensagem = 'Você já registrou a entrada hoje e ainda não marcou a saída.'
                return render(request, 'ponto/erro.html', {'mensagem': mensagem})

        return render(request, 'ponto/registrado.html', {'registro': registro, 'mensagem': mensagem})

    except Funcionario.DoesNotExist:
        # --- FUNCIONÁRIO NÃO ENCONTRADO: REDIRECIONA PARA CADASTRO ---
        return redirect(reverse('ponto:cadastro_funcionario') + f'?cpf={cpf}')
    
    except Exception as e:
        mensagem = f'Ocorreu um erro inesperado. Detalhes: {e}'
        return render(request, 'ponto/erro.html', {'mensagem': mensagem})


# --- View 4: CADASTRO (GET e POST) ---
def cadastro_funcionario(request):
    """Exibe o formulário de cadastro (GET) ou salva os dados (POST)."""
    
    if request.method == 'POST':
        form = FuncionarioForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                mensagem = f'Funcionário {form.cleaned_data["nome"]} cadastrado com sucesso! Agora, registre seu ponto.'
                return render(request, 'ponto/registrado.html', {'mensagem': mensagem})
            except IntegrityError:
                mensagem = 'Erro: Este CPF já está cadastrado no sistema.'
                return render(request, 'ponto/erro.html', {'mensagem': mensagem})
        else:
            mensagem = 'Erro no cadastro. Verifique os campos preenchidos.'
            return render(request, 'ponto/erro.html', {'mensagem': mensagem, 'form': form})
    
    else: # GET request
        cpf_inicial = request.GET.get('cpf', '') 
        form = FuncionarioForm(initial={'cpf': cpf_inicial})
        return render(request, 'ponto/cadastro_funcionario.html', {
            'form': form,
            'titulo': 'Cadastro de Funcionário'
        })


# --- View 5: LOGIN DE ADMINISTRADOR (ROTA NOVA) ---
def admin_login(request):
    """Lida com a autenticação simples do administrador."""
    ADMIN_PASSWORD = 'admin123' # !!! MUDE ESTA SENHA EM PRODUÇÃO !!!

    if request.method == 'POST':
        password = request.POST.get('password')
        
        if password == ADMIN_PASSWORD:
            # Login bem-sucedido. Redireciona para a lista
            return redirect('ponto:listar_funcionarios')
        else:
            # Senha incorreta.
            error_message = "Senha incorreta. Tente novamente."
            return render(request, 'ponto/admin_login.html', {'error_message': error_message})
            
    # GET request (exibir o formulário de login)
    return render(request, 'ponto/admin_login.html')