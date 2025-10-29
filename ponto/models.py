# ponto/models.py
from django.db import models
from django.utils import timezone
from django.contrib.auth.hashers import make_password # Importação NECESSÁRIA

class Funcionario(models.Model):
    # O CPF é o identificador único
    nome = models.CharField(max_length=100)
    cpf = models.CharField(max_length=11, unique=True)
    cargo = models.CharField(max_length=50)
    # NOVO CAMPO: Senha criptografada
    senha = models.CharField(max_length=128, default='!sem_senha') # 128 é o padrão para senhas criptografadas no Django

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = "Funcionário"
        verbose_name_plural = "Funcionários"

# ... (Restante da classe RegistroPonto permanece o mesmo)
class RegistroPonto(models.Model):
    funcionario = models.ForeignKey(Funcionario, on_delete=models.CASCADE)
    data = models.DateField(default=timezone.now)
    hora_entrada = models.TimeField(null=False, blank=False) 
    hora_saida = models.TimeField(null=True, blank=True)

    def __str__(self):
        return f'{self.funcionario.nome} - {self.data}'

    class Meta:
        verbose_name = "Registro de Ponto"
        verbose_name_plural = "Registros de Ponto"
        unique_together = ('funcionario', 'data') 
        ordering = ['-data']