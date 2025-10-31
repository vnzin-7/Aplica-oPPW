# ponto/views.py

import json
from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.db import IntegrityError
from django.utils import timezone
from django.db.models import Count
from django.contrib.auth.hashers import make_password, check_password
from .models import Funcionario, RegistroPonto
from .forms import FuncionarioForm, IdentificacaoForm


def identificar_funcionario(request):
    form = IdentificacaoForm()
    return render(request, 'ponto/form_identificar.html', {'form': form})


def listar_funcionarios(request):
    funcionarios = Funcionario.objects.all().order_by('nome')

    # Agrupa os registros de ponto por dia
    registros_por_dia = (
        RegistroPonto.objects.values('data')
        .annotate(contagem=Count('id'))
        .order_by('data')
    )

    # Prepara os dados para o Chart.js
    chart_labels = [r['data'].strftime('%d/%m') for r in registros_por_dia]
    chart_data = [r['contagem'] for r in registros_por_dia]

    context = {
        'funcionarios': funcionarios,
        # Convertemos listas Python para JSON (string segura para JS)
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data),
    }

    return render(request, 'ponto/index.html', context)


@require_http_methods(["POST"])
def processar_ponto_ou_cadastro(request):
    form = IdentificacaoForm(request.POST)
    if not form.is_valid():
        return render(request, 'ponto/erro.html', {
            'mensagem': 'Por favor, preencha o CPF e a Senha.',
            'form': form
        })

    cpf = form.cleaned_data['cpf']
    senha_digitada = form.cleaned_data['senha']

    try:
        funcionario = Funcionario.objects.get(cpf=cpf)
        if not check_password(senha_digitada, funcionario.senha):
            return render(request, 'ponto/erro.html', {'mensagem': 'Senha incorreta.'})

        hoje = timezone.localdate()
        hora_agora = timezone.localtime().time()

        registro_aberto = RegistroPonto.objects.filter(
            funcionario=funcionario, data=hoje, hora_saida__isnull=True
        ).first()

        if registro_aberto:
            registro_aberto.hora_saida = hora_agora
            registro_aberto.save()
            mensagem = f"Saída de {funcionario.nome} registrada com sucesso!"
            registro = registro_aberto
        else:
            registro = RegistroPonto.objects.create(
                funcionario=funcionario,
                data=hoje,
                hora_entrada=hora_agora
            )
            mensagem = f"Entrada de {funcionario.nome} registrada com sucesso!"

        return render(request, 'ponto/registrado.html', {'registro': registro, 'mensagem': mensagem})

    except Funcionario.DoesNotExist:
        return redirect(reverse('ponto:cadastro_funcionario') + f'?cpf={cpf}')
    except Exception as e:
        return render(request, 'ponto/erro.html', {'mensagem': f'Erro inesperado: {e}'})


def cadastro_funcionario(request):
    if request.method == 'POST':
        form = FuncionarioForm(request.POST)
        if form.is_valid():
            try:
                funcionario = form.save(commit=False)
                senha_plana = form.cleaned_data.get('senha')
                funcionario.senha = make_password(senha_plana)
                funcionario.save()
                return redirect('ponto:identificar_funcionario')
            except IntegrityError:
                return render(request, 'ponto/erro.html', {'mensagem': 'CPF já cadastrado.'})
        else:
            return render(request, 'ponto/erro.html', {'mensagem': 'Erro no cadastro.', 'form': form})
    else:
        cpf_inicial = request.GET.get('cpf', '')
        form = FuncionarioForm(initial={'cpf': cpf_inicial})
        return render(request, 'ponto/cadastro_funcionario.html', {'form': form})


def admin_login(request):
    ADMIN_PASSWORD = 'admin123'
    if request.method == 'POST':
        password = request.POST.get('password')
        if password == ADMIN_PASSWORD:
            return redirect('ponto:listar_funcionarios')
        else:
            return render(request, 'ponto/admin_login.html', {'error_message': 'Senha incorreta.'})
    return render(request, 'ponto/admin_login.html')
