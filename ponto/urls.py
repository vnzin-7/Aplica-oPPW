# ponto/urls.py

from django.urls import path
from . import views

app_name = 'ponto'

urlpatterns = [
    # 1. TELA INICIAL: Identificação (CPF/Senha)
    path('', views.identificar_funcionario, name='identificar_funcionario'), 
    
    # 2. ROTA PROTEGIDA: Login do Administrador
    path('admin_login/', views.admin_login, name='admin_login'), 
    
    # 3. TELA DE LISTAGEM: (Agora com Gráfico)
    path('lista/', views.listar_funcionarios, name='listar_funcionarios'), 
    
    # 4. Processamento do Ponto
    path('processar_ponto/', views.processar_ponto_ou_cadastro, name='processar_ponto'),
    
    # 5. Cadastro
    path('cadastro/', views.cadastro_funcionario, name='cadastro_funcionario'),
]