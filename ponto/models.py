from django.db import models
from django.utils import timezone

class Funcionario(models.Model):
    nome = models.CharField(max_length=100)
    cpf = models.CharField(max_length=11, unique=True)
    cargo = models.CharField(max_length=50)

    def __str__(self):
        return self.nome


class RegistroPonto(models.Model):
    funcionario = models.ForeignKey(Funcionario, on_delete=models.CASCADE)
    data = models.DateField(default=timezone.now)
    hora_entrada = models.TimeField(null=True, blank=True)
    hora_saida = models.TimeField(null=True, blank=True)

    def __str__(self):
        return f'{self.funcionario.nome} - {self.data}'
