# ponto/models.py
from django.db import models
from django.utils import timezone

class Funcionario(models.Model):
    # O CPF é o identificador único
    nome = models.CharField(max_length=100)
    cpf = models.CharField(max_length=11, unique=True)
    cargo = models.CharField(max_length=50)

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = "Funcionário"
        verbose_name_plural = "Funcionários"


class RegistroPonto(models.Model):
    funcionario = models.ForeignKey(Funcionario, on_delete=models.CASCADE)
    data = models.DateField(default=timezone.now)
    # hora_entrada não pode ser nulo (garante que é uma entrada)
    hora_entrada = models.TimeField(null=False, blank=False) 
    hora_saida = models.TimeField(null=True, blank=True)

    def __str__(self):
        return f'{self.funcionario.nome} - {self.data}'

    class Meta:
        verbose_name = "Registro de Ponto"
        verbose_name_plural = "Registros de Ponto"
        # Garante que só pode haver uma entrada por funcionário por dia
        unique_together = ('funcionario', 'data') 
        ordering = ['-data']