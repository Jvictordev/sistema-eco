from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from rest_framework_simplejwt import views as jwt_views
from cliente.views import ClienteViewSet, ClientesListViewSet, ClienteAPView

from estoque.views import CategoriaVieSet, ProdutoViewSet, EstoqueItensVieSet, EstoqueCreateView, ProdutosLojaAPIView, EstoqueListView, CategoriasLojaAPIView

from order_pedido.views import FormaPagamentoViewSet, FormaPagamentoLojaAPIView, PedidoListView, ItemPedidoCreateView, ItemPedidoUpdateView, OperadorViewSet,InformacoesOperadorViewSet, PagamentoCreateView, abrir_caixa, fechar_caixa, CaixaAbertoViewSet, SangriaDeCaixaViewSet, criar_sangria, RelatorioCaixaAPIView, AnalizeViewSet, UltimoPedidoViewSet, RelatorioViewSet, PagamentoPedidoListView, PagamentoRelacaoView, ProprietarioViewSet, ProprietarioLojaAPIView, GarconViewSet, GarconLojaAPIView, PagamentoMultiPedidoView, adicionar_item_pedido, PedidoMesaViewSet, PedidoApartamentoViewSet, cancelar_pedido, imprimir_cupom_de_comferencia, imprimir_comanda_cozinha, imprimir_comprovante_sangria

from loja.views import LojaViewSet, MesaViewSet, MesaLojaAPIView, CustomTokenObtainPairView, ApartamentoViewSet, ApartamentoLojaAPIView
""" URLs Lojas """
router = routers.DefaultRouter()

# --------------------------- URLs CLIENTES ---------------
router.register('clientes', ClienteViewSet)

# --------------------------- URLs ESTOQUE ----------------
router.register('categorias', CategoriaVieSet)
router.register('produtos', ProdutoViewSet)
router.register('estoque-itens', EstoqueItensVieSet)

router.register('mesas', MesaViewSet)
router.register('lojas', LojaViewSet)
router.register('apartamentos', ApartamentoViewSet)
router.register('proprietarios', ProprietarioViewSet)

# ------------------------ ORDER PEDIDO ----------------------
router.register('forma-pagamento', FormaPagamentoViewSet)
router.register('operadores', OperadorViewSet)

# ------------------------- SANGRIAS -----------------------

# router.register(r'sangrias', SangriaDeCaixaViewSet)


##################### ANALIZES ############################
# router.register('analizes', AnalizeViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include(router.urls)),

    path('api/token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', jwt_views.TokenRefreshView.as_view(), name='token_refresh'),

    # --------------------------- CLIENTES ------------------------------------
    # LISTA DE CLIENTES -----------------------------------------------------
    path('clientes-list/', ClientesListViewSet.as_view()),
    # FILTRA CLIENTES
    path('filter-cliente/', ClienteViewSet.as_view({'post': 'search_cliente'})),

    # ATUALIZA UM Cliente
    # path('lojas/cliente/<int:pk>/update_cliente/', ClienteAPView.as_view()),
    path('lojas/cliente/<int:pk>/update_cliente/', ClienteAPView.as_view()),

    # --------------------------- ESTOQUE ------------------------------------
    # POST EM ESTOQUE PARA REGISTRAR OS MOVIMENTOS 
    path('estoque-itens2/', EstoqueCreateView.as_view()),
    
    path('filter-produtos/', ProdutoViewSet.as_view({'post': 'search_produto'})),
    # LISTA PRODUTOS POR LOJA ------------------------------------------------
    path('loja/<int:loja_id>/produtos/', ProdutosLojaAPIView.as_view()),

    # RETORNA AS MESAS DE UMA LOJA
    path('lojas/<int:loja_id>/mesas/', MesaLojaAPIView.as_view()),

    # FILTRA MESAS
    path('filter-mesas/', MesaViewSet.as_view({'post': 'search_mesa'})),

    # ATUALIZA UMA MESA
    path('lojas/mesas/<int:pk>/update_mesa/', MesaViewSet.as_view({'put': 'update_mesa'})),

    ## RETORNA OS ESTOQUES DE UMA LOJA ID 
    path('estoque/<int:loja_id>/', EstoqueListView.as_view()),

    ## LISTA CATEGORIAS 
    path('categorias-list/<int:loja_id>/categorias', CategoriasLojaAPIView.as_view()),

    # FILTRA CATEGORIAS 
    path('filter-categorias/', CategoriaVieSet.as_view({'post': 'search_categoria'})),


    # FORMAS DE PAGAMENTOS =====================================

    # LISTA AS FOMASPAGAMENTOS DE UM RESTAURANTE
    path('loja/<int:loja_id>/forma-pagamento/', FormaPagamentoLojaAPIView.as_view()),

    # FILTRA FORMAS DE PAGAMENTO DE UM RETAURANTE
    path('filter-formapagamentos/', FormaPagamentoViewSet.as_view({'post': 'search_formaPagamentos'})),

    # ATUALIZA UMA FORMA DE PAGAMENTO
    path('lojas/forma-pagamento/<int:pk>/update_forma_pagamento/', FormaPagamentoViewSet.as_view({'put': 'update_forma_pagamento'})),

    # DESATIVA UMA FORMA DE PAGEMENTO
    path('forma-pagamento/<int:pk>/excluir-forma-pagamento/', FormaPagamentoViewSet.as_view({'post': 'excluir_forma_pagamento'})),
    # ==========================================================

    ######################## PEDIDOS ################################

     ## retorna os pedidos 
    path('pedidos/loja/<int:loja_id>/', PedidoListView.as_view()),
     ## POST ITENS-PEDIDO DE ESTOQUE
    path('item-produto-post/', ItemPedidoCreateView.as_view()),

    ## PUT ITENS-PEDIDO
    path('item-pedido/<int:pk>/', ItemPedidoUpdateView.as_view()),

    #### PEDIDO POR MESA E PEDIDO POR APARTAMENTO #######################
    path('pedidos-mesa/<int:mesa_id>/<int:loja_id>/', PedidoMesaViewSet.as_view({'get': 'list'})),
    
    path('pedidos-apartamento/<int:apartamento_id>/<int:loja_id>/', PedidoApartamentoViewSet.as_view({'get': 'list'})),

    ## adicioan mais itens no pedido 
    path('pedido/<int:pedido_id>/adicionar-item/', adicionar_item_pedido, name='adicionar_item_pedido'),



    ######################## DADOS DE CAIXA OPERADOR #################
     path('informacoes_operador/', InformacoesOperadorViewSet.as_view({'get': 'list'})),


    ###################### PAGAEMENTOS ################################
    path('pagamento_create/', PagamentoCreateView.as_view()),

    ###################### ABERTURA DE CAIXA ##########################
    path('abrir-caixa/', abrir_caixa),
    path('fechar-caixa/', fechar_caixa),

    path('cancelar-pedido/', cancelar_pedido, name='cancelar_pedido'),
    
    path('caixa_aberto_por_operador/', CaixaAbertoViewSet.as_view({'get': 'caixa_aberto_por_operador'})),

    ################## SANGRIAS E DESPESAS ##############################
    path('post_sangria/', criar_sangria),
    path('sangrias/', SangriaDeCaixaViewSet.as_view({'get' : 'sangrias_por_loja'})),


    ## RELATORIO CAIXA 
    path('relatorios-caixa/', RelatorioCaixaAPIView.as_view()),


    ############### ANALIZES ###################################

    path('analizes/', AnalizeViewSet.as_view({'get' : 'pedidos_por_loja_na_data_de_hoje'})),

    path('analizes_semana/', AnalizeViewSet.as_view({'get' : 'pedidos_por_loja_na_semana_atual'})),

    path('analizes_mes/', AnalizeViewSet.as_view({'get' : 'pedidos_por_loja_no_mes_atual'})),

    ######## GET ULTIMO PEDIDO *********************
    path('ultimo_pedido/', UltimoPedidoViewSet.as_view({'get': 'ultimo_pedido'})),


    ################# APARTAMENTO ##############################
    # RETORNA OS APARTAMENTOS DE UM RESTAURANTE
    path('loja/<int:loja_id>/apartamentos/', ApartamentoLojaAPIView.as_view()),

    # FILTRA APARTAMENTOS
    path('filter-apartamentos/', ApartamentoViewSet.as_view({'post': 'search_apartamento'})),

    # ATUALIZA UM APARTAMENTO
    path('loja/apartamentos/<int:pk>/update_apartamento/', ApartamentoViewSet.as_view({'put': 'update_apartamento'})),

    ########################## GARCOS ####################################
    # LISTA OS GARCONS DE UM RESTAURANTE
    path('loja/<int:loja_id>/garcon/', GarconLojaAPIView.as_view()),

    # FILTRA OS GARCONS DE UM RETAURANTE
    path('filter-garcon/', GarconViewSet.as_view({'post': 'search_garcon'})),

    # ATUALIZA UM GARCON
    path('loja/garcon/<int:pk>/update_garcon/', GarconViewSet.as_view({'put': 'update_garcon'})),


    ##################### PROPRIETARIOS #################
    # LISTA OS PROPRIETARIOS DE UM RESTAURANTE
    path('loja/<int:loja_id>/proprietarios/', ProprietarioLojaAPIView.as_view()),

    # FILTRA OS PROPRIETARIOS DE UM RETAURANTE
    path('filter-proprietario/', ProprietarioViewSet.as_view({'post': 'search_proprietario'})),

    # ATUALIZA UM PROPRIETARIO
    path('loja/proprietarios/<int:pk>/update_proprietario/', ProprietarioViewSet.as_view({'put': 'update_proprietario'})),

    ################## NOTIFICACOES ################################

    # path('notificacoes/', enviar_notificacao_saldo),

    # path('notificacoes/', NotificacoesAPIView.as_view(), name='notificacoes-api'),

    ################## RELATORIOS #########################
    path('relatorios/', RelatorioViewSet.pedidos_por_loja_na_data),


    ############### PAGAMENTOS PEDIDOS ###########################
    path('pagamentos_pedidos/<int:loja_id>/', PagamentoPedidoListView.as_view()),

    path('pagamentos_relacionados/<int:pagamento_id>/', PagamentoRelacaoView.as_view(), name='pagamentos_relacionados'),
    path('pagamentos_relacionados/<int:pagamento_id>/editar/', PagamentoRelacaoView.as_view(), name='editar_pagamento_relacionado'),

    ############## PAGMENTO DE VARIOS PEDIDOS ######################
    path('pagamento-multi-pedido/', PagamentoMultiPedidoView.as_view(), name='pagamento_multi_pedido'),

    ######## IMPRESSOES ################
    path('imprimir-cuporm-conferencia/', imprimir_cupom_de_comferencia, name='imprimir_conferencia'),

    path('imprimir-comanda-cozinha/', imprimir_comanda_cozinha, name='imprimir_comanda'),
    path('imprimir-comprovante-sangria/', imprimir_comprovante_sangria, name='imprimir_comprovante_sangria'),

    
    
]
