from django.shortcuts import render
from django.utils import timezone
from .models import Funcionario, RegistroPonto

def index(request):
    funcionarios = Funcionario.objects.all()
    return render(request, 'ponto/index.html', {'funcionarios': funcionarios})


def registrar_ponto(request):
    funcionario = Funcionario.objects.first()  # Exemplo: pega o primeiro funcionário
    registro = RegistroPonto.objects.create(
        funcionario=funcionario,
        data=timezone.now().date(),
        hora_entrada=timezone.now().time()
    )
    return render(request, 'ponto/registrado.html', {'registro': registro})