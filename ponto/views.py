# ponto/views.py

from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.db import IntegrityError
from django.utils import timezone
from django.db.models import Count
from django.db.models.functions import TruncDate # Mantemos a importação, mas não a usamos na query principal
# Importações NECESSÁRIAS para hash de senha
from django.contrib.auth.hashers import make_password, check_password 

from .models import Funcionario, RegistroPonto
from .forms import FuncionarioForm, IdentificacaoForm 
from datetime import date 


# --- View 1: TELA INICIAL: IDENTIFICAÇÃO (Mapeada para /) ---
def identificar_funcionario(request):
    """Carrega o formulário de CPF e SENHA para identificação."""
    form = IdentificacaoForm()
    return render(request, 'ponto/form_identificar.html', {'form': form}) 


# --- View 2: TELA DE LISTAGEM (Mapeada para /lista/) ---
def listar_funcionarios(request):
    """
    Carrega a lista de todos os funcionários (painel do admin)
    e prepara os dados para o gráfico de barras.
    
    CORREÇÃO APLICADA: Agrupamento por 'data' simples para evitar o erro do SQLite.
    """
    funcionarios = Funcionario.objects.all().order_by('nome')

    # Lógica para o gráfico: Contagem de registros de ponto por dia
    # Usamos .values('data') para agrupar pelo campo de data pura (DateField)
    registros_por_dia = RegistroPonto.objects.values('data').annotate(
        contagem=Count('id')
    ).order_by('data')

    # Prepara os dados no formato que o Chart.js espera
    chart_labels = []  # Datas
    chart_data = []    # Contagens

    for registro in registros_por_dia:
        # data é um objeto date puro
        data_formatada = registro['data'].strftime('%d/%m') 
        chart_labels.append(data_formatada)
        chart_data.append(registro['contagem'])
    
    context = {
        'funcionarios': funcionarios,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
    }

    return render(request, 'ponto/index.html', context)


# --- View 3: ROTEDOR PRINCIPAL: PROCESSA PONTO (AGORA COM SENHA) OU REDIRECIONA PARA CADASTRO ---
@require_http_methods(["POST"])
def processar_ponto_ou_cadastro(request):
    form = IdentificacaoForm(request.POST) # Usa o formulário para validar
    
    if form.is_valid():
        cpf = form.cleaned_data['cpf']
        senha_digitada = form.cleaned_data['senha'] # Pega a senha digitada
    else:
        # Se o formulário não for válido, exibe erro (campos em branco, etc.)
        mensagem = 'Por favor, preencha o CPF e a Senha.'
        return render(request, 'ponto/erro.html', {'mensagem': mensagem, 'form': form})


    try:
        # 1. Tenta encontrar o funcionário
        funcionario = Funcionario.objects.get(cpf=cpf)
        
        # 2. NOVO PASSO: VERIFICAÇÃO DA SENHA
        if not check_password(senha_digitada, funcionario.senha):
            mensagem = 'A senha informada está incorreta.'
            return render(request, 'ponto/erro.html', {'mensagem': mensagem})
        
        # --- FUNCIONÁRIO AUTENTICADO: PROCESSA O PONTO ---
        hoje = timezone.localdate()
        hora_agora = timezone.localtime().time()
        
        # Lógica de registro de ponto (Entrada ou Saída)
        registro_aberto = RegistroPonto.objects.filter(
            funcionario=funcionario, 
            data=hoje, 
            hora_saida__isnull=True
        ).first()

        if registro_aberto:
            # REGISTRA SAÍDA
            registro_aberto.hora_saida = hora_agora
            registro_aberto.save()
            mensagem = f"Saída de {funcionario.nome} registrada com sucesso!"
            registro = registro_aberto
        else:
            # REGISTRA ENTRADA
            try:
                registro = RegistroPonto.objects.create(
                    funcionario=funcionario,
                    data=hoje,
                    hora_entrada=hora_agora
                )
                mensagem = f"Entrada de {funcionario.nome} registrada com sucesso!"
            
            except IntegrityError: 
                mensagem = 'Você já registrou a entrada hoje e ainda não marcou a saída.'
                return render(request, 'ponto/erro.html', {'mensagem': mensagem})

        return render(request, 'ponto/registrado.html', {'registro': registro, 'mensagem': mensagem})

    except Funcionario.DoesNotExist:
        # --- FUNCIONÁRIO NÃO ENCONTRADO: REDIRECIONA PARA CADASTRO ---
        # Mantemos o CPF para pré-preencher o formulário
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
                # PASSO CRUCIAL: PEGA O OBJETO DO FUNCIONÁRIO
                funcionario = form.save(commit=False)
                
                # NOVO PASSO: CRIPTOGRAFAR A SENHA ANTES DE SALVAR
                senha_plana = form.cleaned_data.get('senha')
                funcionario.senha = make_password(senha_plana)
                
                # SALVA O FUNCIONÁRIO COM A SENHA CRIPTOGRAFADA
                funcionario.save()
                
                mensagem = f'Funcionário {funcionario.nome} cadastrado com sucesso! Agora, registre seu ponto.'
                # Redireciona para a tela inicial de identificação (onde ele fará o login com a nova senha)
                return redirect('ponto:identificar_funcionario') 
            
            except IntegrityError:
                mensagem = 'Erro: Este CPF já está cadastrado no sistema.'
                return render(request, 'ponto/erro.html', {'mensagem': mensagem})
        else:
            # Erros de validação (senhas diferentes, campos vazios, etc.)
            mensagem = 'Erro no cadastro. Verifique os campos preenchidos.'
            return render(request, 'ponto/erro.html', {'mensagem': mensagem, 'form': form})
    
    else: # GET request
        cpf_inicial = request.GET.get('cpf', '') 
        form = FuncionarioForm(initial={'cpf': cpf_inicial})
        return render(request, 'ponto/cadastro_funcionario.html', {
            'form': form,
            'titulo': 'Cadastro de Funcionário'
        })


# --- View 5: LOGIN DE ADMINISTRADOR (Inalterada) ---
def admin_login(request):
    """Lida com a autenticação simples do administrador."""
    ADMIN_PASSWORD = 'admin123' # !!! MUDE ESTA SENHA EM PRODUÇÃO !!!

    if request.method == 'POST':
        password = request.POST.get('password')
        
        if password == ADMIN_PASSWORD:
            # Login bem-sucedido. Redireciona para a lista (agora com o gráfico)
            return redirect('ponto:listar_funcionarios')
        else:
            # Senha incorreta.
            error_message = "Senha incorreta. Tente novamente."
            return render(request, 'ponto/admin_login.html', {'error_message': error_message})
            
    # GET request (exibir o formulário de login)
    return render(request, 'ponto/admin_login.html')