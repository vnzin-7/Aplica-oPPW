# ponto/urls.py

from django.urls import path
from . import views

app_name = 'ponto'

urlpatterns = [
    # ... (Seus paths existentes)
    path('', views.identificar_funcionario, name='identificar_funcionario'), 
    
    # 2. ROTA PROTEGIDA: Login do Administrador
    path('admin_login/', views.admin_login, name='admin_login'), 
    
    # 3. TELA DE LISTAGEM (AGORA PROTEGIDA): Mantenha o nome 'listar_funcionarios'
    path('lista/', views.listar_funcionarios, name='listar_funcionarios'), 
    
    # ... (Seus paths existentes)
    path('processar_ponto/', views.processar_ponto_ou_cadastro, name='processar_ponto'),
    path('cadastro/', views.cadastro_funcionario, name='cadastro_funcionario'),
]