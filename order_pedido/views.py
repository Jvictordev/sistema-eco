from rest_framework import viewsets
from .models import FormaPagamento, Pedido, ItemPedido, Mesa, Produto, Operador, SangriaDeCaixa, AberturaFechamentoCaixa, RegistroFormaPagamento, PagamentoPedido, RegistroFecharCaixaFormaPagamento, RelacaoFormaPagamento, RelatorioCaixa, Garcon, Proprietario
from estoque.models import EstoqueItens
from .serializers import FormaPagamentoSerializer, PedidoSerializer, ItemPedidoSerializer,  OperadorSerializer, SangriaDeCaixaSerializer, InformacoesOperadorSerializer, PagamentoPedidoSerializer, RelacaoFormaPagamentoSerializer, AberturaFechamentoCaixaSerializer, RegistroFecharCaixaFormaPagamentoSerializer, RelatorioCaixaSerializer, GarconSerializer, ProprietarioSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from decimal import Decimal
from rest_framework.decorators import action
from django.db.models import Sum, Count, Avg, F, ExpressionWrapper, fields, Max, Q
from django.db import transaction
from django.utils import timezone
from rest_framework.views import APIView
from django.db.models.functions import TruncHour
from datetime import datetime, timedelta
from django.http import Http404
from django.core.exceptions import MultipleObjectsReturned
from loja.models import Apartamento
from django.db.models.functions import TruncDate, TruncHour
from django.db.models.functions import Cast
import re

# improte para suporte de impressao 
from escpos.printer import Usb
# from django.core.exceptions import ValidationError

import usb.core




# VIEW PARA IMPRIMIR PEDIDO(VENDA)
# PEGAR O ID DA VENDA 
# PEGAR A LISTA DE PRODUTOS DO PEDIDO 
# PEGAR OS VALORES E TAXAS 
# E QUANDO HOUVER UMA SOLICITACAO DE PEDIDO COM O ID DO PEDIDO IMPRIMIR INFORMACOES DESSE PEDIDO 


# def imprimir_cupom(pedido):
#     # Informações básicas
#     print("======= CATAMARA SNACK BAR ========")
#     print("Data e Hora:", datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
#     print(f"Cliente: {pedido.cliente.nome if pedido.cliente else 'Cliente Regular'}\n")
#     print(f"Caixa: {pedido.caixa.id} Operador: {pedido.operador.nome}")

#     # Lista de produtos
#     print("Produtos")
#     for item_pedido in pedido.item_pedido.all():
#         print("{} x {} - R${:.2f} - R${:.2f}".format(item_pedido.quantidade, item_pedido.produto.nome, item_pedido.produto.preco_de_venda, item_pedido.produto.preco_de_venda * item_pedido.quantidade))



#     print()

#     # Cálculos
#     subtotal = sum(item_pedido.total() for item_pedido in pedido.item_pedido.all())
#     taxa = pedido.taxa
#     desconto = pedido.valor_do_pedido  
#     total = pedido.valor_total_a_pagar

#     print("Subtotal: R${:.2f}".format(subtotal))
#     print("Taxa: R${:.2f}".format(taxa))
#     print("Desconto: R${:.2f}".format(desconto))
#     print("Total: R${:.2f}\n".format(total))

#     # Mensagem de agradecimento
#     print("Obrigado pela preferência!")

def verificar_impressora_conectada(vid, pid):
    try:
        # Procura a impressora pelo VID e PID
        device = usb.core.find(idVendor=vid, idProduct=pid)

        # Verifica se a impressora foi encontrada
        if device is not None:
            print("Impressora conectada")
            return True
        else:
            print("Impressora não encontrada")
            return False
    except Exception as e:
        print(f"Erro ao verificar a impressora: {str(e)}")
        return False

def imprimir_cupom(pedido): 
    vid = 0x1FC9  # Substitua pelo VID real da sua impressora
    pid = 0x2016  # Substitua pelo PID real da sua impressora
    in_ep = 0x82   # Ponto de extremidade de entrada
    out_ep = 0x01  # Ponto de extremidade de saída


    # mesa_numero = pedido.pedidomesa_set.first().mesa.numero if pedido.pedidomesa_set.exists() else None
    mesa_numero = pedido.mesa.numero if pedido.mesa else ""


    # apartamento_numero = pedido.pedidoapartamento_set.first().apartamento.numero if pedido.pedidoapartamento_set.exists() else ""
    apartamento_numero = pedido.apartamento.numero if pedido.apartamento else ""

    # Verifique se o cliente e o garçom estão definidos antes de acessar seus atributos
    cliente_nome = pedido.cliente.nome if pedido.cliente else (pedido.proprietario.nome if pedido.proprietario else "")
    garcon_nome = pedido.garcon.nome if pedido.garcon else ""


    # print("SALDO CLIENTE",pedido.cliente.saldo)
    # print("SALDO PROPRIETARIO",pedido.proprietario.saldo)

    # saldo = None

    # if pedido.cliente is not None:
    #     saldo = pedido.cliente.saldo

    # if pedido.proprietario is not None:
    #     saldo = pedido.proprietario.saldo



    # texto_saldo = "SALDO.:"
    # # Valor do pedido formatado com duas casas decimais
    # saldo_formatado = f"{saldo:.2f}"

    # # Calcule a quantidade de espaços para garantir a formatação correta
    # espacos_entre_texto_saldo = largura_total - len(texto_saldo) - len(saldo_formatado)

    


    # Dfinir largura da linha 
    largura_total = 32
    # Total
    texto_total = "TOTAL.:"
    # Valor do pedido formatado com duas casas decimais
    valor_pedido_formatado = f"{pedido.valor_total_a_pagar:.2f}"

    # Calcule a quantidade de espaços para garantir a formatação correta
    espacos_entre_total_e_valor = largura_total - len(texto_total) - len(valor_pedido_formatado)
    
    # Taxa
    texto_taxa = "TAXA DE SERVIÇO.:"

    valor_taxa_formatado = f"{pedido.taxa:.2f}"

    espacos_entre_taxa_e_valor_taxa = largura_total - len(texto_taxa) - len(valor_taxa_formatado)

    #subtotal
    texto_subtotal = "SUBTOTAL.:"

    valor_subtotal_formatado = f"{pedido.valor_do_pedido:.2f}"

    espacos_entre_subtotal_e_subtotal_formatado = largura_total - len(texto_subtotal) - len(valor_subtotal_formatado)


    #subtotal
    texto_troco = "TROCO.:"

    troco_formatado = f"{pedido.troco:.2f}"

    espacos_entre_texto_troco_e_troco_formatado = largura_total - len(texto_troco) - len(troco_formatado)

    # MESA - DATA ATUAL
    tetxo_mesa = f"MESA.: {mesa_numero}"

    # numero_caixa = mesa_numero
    
    data_atual = datetime.now().strftime('%d/%m/%Y %H:%M')

    espacos_texto_mesa_e_numero_mesa = largura_total - len(tetxo_mesa) - len(data_atual)

    # APTO - ABAERTURA: DATA DO PEDIDO
    texto_apto = f"APTO.: {apartamento_numero}"

    texto_abertura = f"ABERTURA.: {pedido.date_created}"

    # print(len(texto_abertura))

    espacos_texto_apto_e_texto_abertura = largura_total - len(texto_apto) - len(texto_abertura)

    #CAIXA E OPERADOR

    texto_caixa = f"CAIXA:{pedido.caixa.id}"

    texto_operador = f"OPERADOR:{pedido.operador.nome.upper()}"

    espacos_texto_caixa_e_texto_operador = largura_total - len(texto_caixa) - len(texto_operador)



    # Criar o objeto da impressora
    p = Usb(vid, pid, in_ep=in_ep, out_ep=out_ep)

    

    # Definir estilo para o cabeçalho
    p.set(align='center', font='a', double_width="normal", double_height="5h")
    p.text(f"{pedido.loja.nome} \n")
    p.text("\n")

    p.set(align='center', font='b', double_width="0x")
    p.text(f"TELEFONE: {pedido.loja.numero_telefone} \n") # textln imprimi e quebra a linha

    # p.text(f"Data/hora: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n") 
    # MESA: 803              22/04/2024 08:30
    p.set(align='left', font='b', double_width="normal")
    p.text(f"{tetxo_mesa}{espacos_texto_mesa_e_numero_mesa * ' '}{data_atual}\n")


    # APTO: 803    ABERTURA: 22/04/2024 08:30
    p.text(f"{texto_apto}{espacos_texto_apto_e_texto_abertura * ' '}{texto_abertura}\n")


    # GARCON: EDCHARLES     
    p.text(f"CLIENTE:{cliente_nome.upper()}\n")
    # CLIENTE: JOAO VITOR 
    p.text(f"GARÇON:{garcon_nome.upper()}\n")

    p.text("--------------------------------\n")

    # ---------------------------------------------------------------#
    p.text(f"ITEM  PRODUTO    QTD VL UN TOTAL")
    # Lista de produtos
    # print("Produtos")
    numero_item = 1
    for item_pedido in pedido.item_pedido.all():
        
        produto_quantidade = item_pedido.produto.preco_de_venda * item_pedido.quantidade

        numero_item_formatado = f"{numero_item:04}"

        p.set(align='left', font='b', double_width="normal")
        # p.text(f"{produto_nome}{espacos_entre_preco_de_venda_x_qtd_e_produto_nome * ' '}{preco_de_venda_x_qtd}\n")
        p.text(f"{numero_item_formatado}  {item_pedido.produto.nome}\n")
        
        p.set(align='right', font='b', double_width="normal")
        p.text(f"{item_pedido.quantidade:.0f}UN x {item_pedido.produto.preco_de_venda} {produto_quantidade:.2f}\n")

    # Calcular e imprimir o total
    # total = sum(item_pedido.produto.preco_de_venda * item_pedido.quantidade for item_pedido in pedido.item_pedido.all())

    
    # Definir estilo para o total
    p.text("--------------------------------\n")

    #subtotal
    p.text(f"{texto_subtotal}{espacos_entre_subtotal_e_subtotal_formatado * ' '}{valor_subtotal_formatado}\n")

    #taxa
    p.text(f"{texto_taxa}{espacos_entre_taxa_e_valor_taxa * ' '}{valor_taxa_formatado}\n")

    # total
    p.text(f"{texto_total}{espacos_entre_total_e_valor * ' '}{valor_pedido_formatado}\n")

    #Troco
    p.text(f"{texto_troco}{espacos_entre_texto_troco_e_troco_formatado * ' '}{troco_formatado}\n")

    #saldo
    # if saldo:
    #     p.text(f"{texto_saldo}{espacos_entre_texto_saldo * ' '}{saldo_formatado}\n")

    


    #formas de pagamento
    p.text("--------------------------------\n")
    p.set(align='center', font='b', double_width="normal")
    p.text(f"FINALIZADORAS \n")

    # Formas de pagamento
    # for item_pedido in pedido.pagamentos.all():
    #     for forma_pagamento in item_pedido.forma_pagamento.all():  # Iterar sobre as formas de pagamento relacionadas

    #         #Finalizadoras
    #         nome_finalizadora = f"{forma_pagamento.descricao}"

    #         valor_finalizadora = f"{item_pedido.valor_pago:.2f}"

    #         espacos_entre_nome_finalizadora_e_valor_finalizadora = largura_total - len(nome_finalizadora) - len(valor_finalizadora)

    #         p.text(f"{nome_finalizadora}{espacos_entre_nome_finalizadora_e_valor_finalizadora * ' '}{valor_finalizadora}\n")
    for item_pedido in pedido.pagamentos.all():
        for forma_pagamento_relacionada in item_pedido.relacaoformapagamento_set.all():  # Iterar sobre as relações de forma de pagamento
            forma_pagamento = forma_pagamento_relacionada.forma_pagamento
            valor_pago_para_forma = forma_pagamento_relacionada.valor  # Obtenha o valor pago para esta forma de pagamento

            # Se você quiser exibir apenas as formas de pagamento com valor pago
            if valor_pago_para_forma > 0:
                nome_finalizadora = f"{forma_pagamento.descricao}"
                valor_finalizadora = f"{valor_pago_para_forma:.2f}"
                espacos_entre_nome_finalizadora_e_valor_finalizadora = largura_total - len(nome_finalizadora) - len(valor_finalizadora)
                p.text(f"{nome_finalizadora}{espacos_entre_nome_finalizadora_e_valor_finalizadora * ' '}{valor_finalizadora}\n")

    # Rodapé
    p.text("--------------------------------\n")
    # p.text(f"Operador: {pedido.operador.nome:<15} \n")

    p.set(align='left', font='b', double_width="normal")
    p.text(f"{texto_caixa}{espacos_texto_caixa_e_texto_operador * ' '}{texto_operador}\n")

    p.set(align='center', font='b', double_width="normal")
    p.ln()
    p.text("Obrigado e volte sempre!\n")

    # Corte do papel
    p.cut()

# atualiza o status da mesa para ocupado
def ataulizar_mesa_livre(mesa_id):
    mesa = get_object_or_404(Mesa, id=mesa_id)

    # print(f"status antes: {mesa.status}")
    
    # Verifique se a mesa tem pedidos pendentes
    pedidos_pendentes = Pedido.objects.filter(mesa=mesa, status='PE')

    if not pedidos_pendentes.exists():
        # Se não houver mais pedidos pendentes, atualize o status da mesa para 'L'
        mesa.status = "L"
        mesa.save()
        # print(f"status da mesa atualizado para {mesa.status}")

def atualizar_mesa_ocupada(mesa_id):
    mesa = get_object_or_404(Mesa, id=mesa_id)

    # print(f"antes: {mesa.status}")

    mesa.status = "O"
    mesa.save()
    # print(f"depois: {mesa.status}")



# atualiza o status do apartamento para ocupado
def atualizar_apartamento_livre(apartamento_id):
    apartamento = get_object_or_404(Apartamento, id=apartamento_id)
    
    # Verifique se o apartamento tem pedidos pendentes
    pedidos_pendentes = Pedido.objects.filter(apartamento=apartamento, status='PE')
    
    if not pedidos_pendentes.exists():
        # Se não houver mais pedidos pendentes, atualize o status do apartamento para 'D'
        apartamento.status = "D"
        apartamento.save()
    
def atualizar_apartamento_ocupado(apartamento_id):
    print(" erro3")
    apartamento = get_object_or_404(Apartamento, id=apartamento_id)

    # print(f"antes: {apartamento.status}")

    apartamento.status = "O"
    apartamento.save()
    # print(f"depois: {apartamento.status}")




def comprovante_sangria(sangria): 

    vid = 0x1FC9  # Substitua pelo VID real da sua impressora
    pid = 0x2016  # Substitua pelo PID real da sua impressora
    in_ep = 0x82   # Ponto de extremidade de entrada
    out_ep = 0x01  # Ponto de extremidade de saída

    if not isinstance(sangria, SangriaDeCaixa):
        return None

    # verificar_impressora_conectada(vid, pid)

    # Criar o objeto da impressora
    p = Usb(vid, pid, in_ep=in_ep, out_ep=out_ep)

        
    # print(sangria.valor)
    
    largura_total = 32

    caixa = sangria.caixa.id

    operador = sangria.operador.nome if sangria.operador else ""


    loja_nome = sangria.loja.nome if sangria.loja else "CATAMARA SNACK BAR LTDA"

    # numero_caixa = mesa_numero
    
    data_atual = datetime.now().strftime('%d/%m/%Y %H:%M')


    valor = sangria.valor


    descricao = sangria.descricao

    texto_descricao = "DESC.:"

    texto_descricao_formatado = f"{descricao}"
    
    espacos_entre_descricao = largura_total - len(texto_descricao) - len(texto_descricao_formatado)

    # motivo -----------------------------------

    motivo = sangria.motivo

    if motivo == "R":
        motivo_nome = "Retirada"
    else:
        motivo_nome = "Despesa"
        

    texto_motivo = "MOTIVO.:"

    texto_motivo_formatado = f"{motivo_nome}"
    
    espacos_entre_motivo = largura_total - len(texto_motivo) - len(texto_motivo_formatado)


    # Valor ------------------------------------
    texto_total = "VALOR.:"

    # Valor do sangria formatado com duas casas decimais
    valor_pedido_formatado = f"{valor:.2f}"

    # Calcule a quantidade de espaços para garantir a formatação correta
    espacos_entre_total_e_valor = largura_total - len(texto_total) - len(valor_pedido_formatado)
    
    

    #CAIXA E OPERADOR
    texto_caixa = f"CAIXA:{caixa}"

    texto_operador = f"OPERADOR:{operador.upper()}"

    espacos_texto_caixa_e_texto_operador = largura_total - len(texto_caixa) - len(texto_operador)


    #loja 
    #comprovante de sangria
    #

    ######################## CUPOM DE CONFERENCIA ######################################
    
    # Definir estilo para o cabeçalho
    p.set(align='center', font='a', double_width="normal", double_height="5h")
    p.text(f"{loja_nome} \n")
    p.text("\n")

    p.set(align='center', font='b', double_width="normal")
    p.text("--------------------------------\n")
    p.text("COMPROVANTE SANGRIA \n")
    p.text(f"{data_atual} \n")
    p.text("--------------------------------\n")

    # Motivo
    p.set(align='left', font='b', double_width="normal")
    p.text(f"{texto_motivo}{espacos_entre_motivo * ' '}{texto_motivo_formatado}\n")


    # Descricao
    p.text(f"{texto_descricao}{espacos_entre_descricao * ' '}{texto_descricao_formatado}\n")

    p.text("--------------------------------\n")

    # valor
    p.text(f"{texto_total}{espacos_entre_total_e_valor * ' '}{valor_pedido_formatado}\n")

    # Rodapé
    p.text("--------------------------------\n")
    
    p.set(align='left', font='b', double_width="normal")
    p.text(f"{texto_caixa}{espacos_texto_caixa_e_texto_operador * ' '}{texto_operador}\n")

    p.text('ASSINATURA.: \n')


    p.text("--------------------------------\n")
    p.set(align='center', font='b', double_width="normal")
    p.text('AVISO: Esse comprovante será lançado como dinheiro no fechamento de caixa!')
    
    p.cut()  
        
       
class PagamentoPedidoListView(APIView):
    def get(self, request, *args, **kwargs):
        loja_id = self.kwargs.get('loja_id')

        try:
            pagamentos = PagamentoPedido.objects.filter(loja_id=loja_id)
            # pagamentos_serializer = PagamentoPedidoSerializer(pagamentos, many=True)

            # Crie uma lista para armazenar as relações de pagamento para cada pagamento
            relacoes_pagamento_por_pagamento = []

            for pagamento in pagamentos:
                # Filtra as relacoes por cada pagamento individual
                relacoes_pagamento = RelacaoFormaPagamento.objects.filter(pagamentos=pagamento)
                relacoes_pagamento_serializer = RelacaoFormaPagamentoSerializer(relacoes_pagamento, many=True)

                # Adiciona as relacoes ao resultado
                relacoes_pagamento_por_pagamento.append({
                    'pagamentos': PagamentoPedidoSerializer(pagamento).data,
                    'relacao_pagamento': relacoes_pagamento_serializer.data,
                })

            return Response({'pagamento_pedidos': relacoes_pagamento_por_pagamento}, status=status.HTTP_200_OK)
        except PagamentoPedido.DoesNotExist:
            return Response(
                {'detail': 'PagamentosPedidos not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
class PagamentoRelacaoView(APIView):
    def get(self, request, *args, **kwargs):
        pagamento_id = self.kwargs.get('pagamento_id')

        pagamento = get_object_or_404(PagamentoPedido, pk=pagamento_id)
        relacao_pagamento = RelacaoFormaPagamento.objects.filter(pagamentos=pagamento)

        pagamento_serializer = PagamentoPedidoSerializer(pagamento)
        relacao_pagamento_serializer = RelacaoFormaPagamentoSerializer(relacao_pagamento, many=True)

        response_data = {
            'pagamentos': pagamento_serializer.data,
            'relacao_pagamento': relacao_pagamento_serializer.data,
        }

        return Response(response_data, status=status.HTTP_200_OK)
    
    def put(self, request, *args, **kwargs):
        pagamento_id = self.kwargs.get('pagamento_id')
        pagamento = get_object_or_404(PagamentoPedido, pk=pagamento_id)

        # Atualizar PagamentoPedido
        pagamento_serializer = PagamentoPedidoSerializer(pagamento, data=request.data['pagamentos'], partial=True)
        if not pagamento_serializer.is_valid():
            return Response(pagamento_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        pagamento_serializer.save()

        # Atualizar RelacaoFormaPagamento
        relacao_pagamento_data = request.data.get('relacao_pagamento', [])
        for relacao_data in relacao_pagamento_data:
            relacao_id = relacao_data.get('id')
            relacao = get_object_or_404(RelacaoFormaPagamento, id=relacao_id, pagamentos=pagamento)
            relacao_serializer = RelacaoFormaPagamentoSerializer(relacao, data=relacao_data, partial=True)
            if not relacao_serializer.is_valid():
                return Response(relacao_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            relacao_serializer.save()

        return Response({'detail': 'Atualizacao realizada com sucesso!'}, status=status.HTTP_200_OK)
        

# FORMAS DE PAGAMENTOS
class FormaPagamentoViewSet(viewsets.ModelViewSet):
    queryset = FormaPagamento.objects.all()
    serializer_class = FormaPagamentoSerializer

    # FILTRA FORMA DE PAGAMENTO PELA DESCRICAO
    @action(detail=False, methods=['POST'])
    def search_formaPagamentos(self, request):
        descricao = request.data.get('descricao', '')
        loja_id = request.data.get('loja', '')

        if not descricao:
            return Response({"error": True, "message": "O campo 'Descrição' é obrigatório."}, status=400)

        try:
            formaPagamentos = self.queryset.filter(descricao__icontains=descricao, loja_id=loja_id)
            serializer = self.serializer_class(formaPagamentos, many=True)
            return Response({"error": False, "formaPagamentos": serializer.data})
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    # CRIA UM OBJETO FORMA DE PAGAMENTO
    def create(self, request, *args, **kwargs):
        forma_pagamento_data = request.data.get('formaPagamento', {})
        forma_pagamento_serializer = FormaPagamentoSerializer(data=forma_pagamento_data)

        if not forma_pagamento_serializer.is_valid():
            return Response({"error": True, "message": forma_pagamento_serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Salvar o produto no banco de dados
            forma_pagamento_serializer.save()

            # Retorna uma resposta com uma forma de pagamento criada e um código 201 CREATED
            return Response({"error": False, "message": "Forma de Pagamento criada com sucesso!", "formaPagamento": forma_pagamento_serializer.data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
     # ATUALIZA UMA FORMA DE PAGAMENTO
    @action(detail=True, methods=['PUT'])
    def update_forma_pagamento(self, request, pk=None):
        try:
            forma_pagamento = self.get_object()
            serializer = self.serializer_class(forma_pagamento, data=request.data['formaPagamento'], partial=True)

            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except FormaPagamento.DoesNotExist:
            return Response({"error": True, "message": "Forma de Pagamento não encontrada."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    # Seta o status de uma forma de pagamento para Inativa
    @action(detail=True, methods=['POST'])
    def excluir_forma_pagamento(self, request, pk=None):
        try:
            forma_pagamento = self.get_object()
            forma_pagamento.status = 'I'  # Atualizar o status para 'I' (Inativa)
            forma_pagamento.save()
            serializer = self.serializer_class(forma_pagamento)
            return Response({"error": False, "message": "Forma de Pagamento excluída com sucesso!", "formaPagamento": serializer.data})
        except FormaPagamento.DoesNotExist:
            return Response({"error": True, "message": "Forma de Pagamento não encontrado."}, status=404)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=500)
        
class FormaPagamentoLojaAPIView(APIView):
    serializer_class = FormaPagamentoSerializer

    def get_queryset(self):
        loja_id = self.kwargs['loja_id']
        return FormaPagamento.objects.filter(loja_id=loja_id)

    def get(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.serializer_class(queryset, many=True)
        return Response({ "error": False, "formaPagamentos": serializer.data})
    
class PedidoListView(APIView):
    def get(self, request, *args, **kwargs):
        loja_id = self.kwargs.get('loja_id')
        
        pedidos = Pedido.objects.filter(loja_id=loja_id)
        serializer = PedidoSerializer(pedidos, many=True)
        
        response_data = {
            'pedidos': serializer.data
        }
        
        return Response(response_data)

    
class ItemPedidoViewSet(viewsets.ModelViewSet):
    queryset = ItemPedido.objects.all()
    serializer_class = ItemPedidoSerializer


class ItemPedidoCreateView(APIView):
    # def realizar_baixa_estoque(self, pedido_data):
    #     # Percorre cada item do pedido
    #     for produto_data in pedido_data["produtos"]:
    #         produto_id = produto_data["produto"]
    #         quantidade = produto_data["quantidade"]

    #         try:
    #             # Obtém o objeto Produto com base no ID fornecido
    #             produto = Produto.objects.get(pk=produto_id)


    #             # Verifica se a quantidade solicitada está disponível no estoque
    #             if produto.estoque < quantidade:
    #                 return False, f"Produto {produto.nome} possui apenas {produto.estoque} unidades em estoque."

    #             # Realiza a baixa no estoque subtraindo a quantidade solicitada
    #             # estoque_item.saldo -= quantidade
    #             elif produto.tipo_produto != 'AG':
    #                 produto.estoque -= quantidade
    #                 produto.save()

    #         except (Produto.DoesNotExist, EstoqueItens.DoesNotExist) as e:
    #             return False, f"Produto com ID {produto_id} não encontrado no estoque."

    #     return True, None

    def realizar_baixa_estoque(self, pedido_data):
    # Dicionário para armazenar a quantidade total de cada produto no pedido
        quantidade_total_por_produto = {}

        # Percorre cada item do pedido para calcular a quantidade total de cada produto
        for produto_data in pedido_data["produtos"]:
            produto_id = produto_data["produto"]
            quantidade = produto_data["quantidade"]

            if produto_id in quantidade_total_por_produto:
                quantidade_total_por_produto[produto_id] += quantidade
            else:
                quantidade_total_por_produto[produto_id] = quantidade

        # Percorre cada produto e verifica se a quantidade total do pedido é maior que o estoque disponível
        for produto_id, quantidade_total in quantidade_total_por_produto.items():
            try:
                # Obtém o objeto Produto com base no ID fornecido
                produto = Produto.objects.get(pk=produto_id)

                # Verifica se o tipo de produto é diferente de 'AG'
                if produto.tipo_produto != 'AG':
                    # Verifica se a quantidade total solicitada está disponível no estoque
                    if produto.estoque < quantidade_total:
                        return False, f"Produto {produto.nome} possui apenas {produto.estoque} unidades em estoque."

                    # Realiza a baixa no estoque apenas se a quantidade total do pedido for menor ou igual ao estoque disponível
                    produto.estoque -= quantidade_total
                    produto.save()

            except Produto.DoesNotExist:
                return False, f"Produto com ID {produto_id} não encontrado no estoque."

        return True, None

    def post(self, request, format=None):
        # Deserializa o pedido e os itens do pedido do formato JSON
        # pedido_data = request.data

        pedido_data = request.data.get('pedido', {})  # Alteração aqui

        # Realiza a baixa no estoque para cada item do pedido
        estoque_baixa_ok, estoque_baixa_msg = self.realizar_baixa_estoque(pedido_data)
        if not estoque_baixa_ok:
            return Response({"message": estoque_baixa_msg}, status=status.HTTP_400_BAD_REQUEST)
        
        # Aplica a taxa (se for pedido de garçom)
        # taxa = Decimal(1.1)  # Taxa de 10%
        # if "garcon" in pedido_data:
        #     valor_pedido = round(valor_total_pedido * taxa, 2)  # Aplica a taxa e arredonda
        # else:
        #     valor_pedido = round(valor_total_pedido, 2)  # Sem taxa, apenas arredonda

        # print(valor_total_pedido, '------------------------------------')

        # Calcula o valor total do pedido
        # valor_total_pedido = sum(Produto.objects.get(pk=produto_data["produto"]).preco_de_venda * produto_data["quantidade"] for produto_data in pedido_data["produtos"])
        valor_total_pedido = sum(
        Decimal(Produto.objects.get(pk=produto_data["produto"]).preco_de_venda) * Decimal(produto_data["quantidade"])
        for produto_data in pedido_data["produtos"]
        
        )

        desconto = Decimal(pedido_data.get("desconto", 0))  # Valor do desconto em porcentagem
        if desconto > 0:
            valor_total_pedido = valor_total_pedido * (1 - desconto / 100)
      

        # print(valor_total_pedido, '------------------------------------')

        if "garcon" in pedido_data: 
            taxa = Decimal(1.1)
            valor_total_pedido_com_taxa = valor_total_pedido * taxa
            valor_total_pedido = round(valor_total_pedido_com_taxa, 2)
        # else:
        #     valor_total_pedido

        # Aplica a taxa (se for pedido de garçom)
    
        # print(valor_total_pedido, '------------------------------------')
       
        pedido_serializer = PedidoSerializer(data={
            "user_admin": pedido_data["user_admin"],
            "loja": pedido_data["loja"],
            "cliente": pedido_data["cliente"],
            "desconto": pedido_data["desconto"],
            "garcon": pedido_data["garcon"],
            "mesa": pedido_data["mesa"],
            "apartamento": pedido_data["apartamento"],
            "proprietario": pedido_data["proprietario"],
            "operador": pedido_data["operador"],
            "valor_do_pedido": valor_total_pedido,
            "caixa": pedido_data["caixa"],
            "delivery": pedido_data["delivery"]
        })

        if pedido_serializer.is_valid():
            pedido = pedido_serializer.save()

             # Obtém o ID do último pedido criado
            # ultimo_pedido_id = Pedido.objects.all().aggregate(Max('id'))['id__max']

            # teste
            ultimo_pedido = Pedido.objects.order_by('-id').first()

            # Obtém as informações do último pedido criado
            # ultimo_pedido = Pedido.objects.get(pk=ultimo_pedido_id)

            #teste
            ultimo_pedido_data = PedidoSerializer(ultimo_pedido).data

            print(ultimo_pedido_data, "ultimo pedido")


            # Certifique-se de obter o objeto AberturaFechamentoCaixa com base no ID
            caixa_id = pedido_data["caixa"]
            caixa = AberturaFechamentoCaixa.objects.get(pk=caixa_id)

            # Atualiza o valor_final do caixa associado ao pedido
            caixa.calcular_valor_final()
        else:
            return Response(pedido_serializer.errors, status=status.HTTP_404_NOT_FOUND)

        # Cria o item de pedido associado ao pedido
        for produto_data in pedido_data["produtos"]:
            produto_id = produto_data["produto"]
            quantidade = produto_data["quantidade"]
            
            # Obtém o objeto Produto com base no ID fornecido
            try:
                produto = Produto.objects.get(pk=produto_id)
            except Produto.DoesNotExist:
                pedido.delete()
                return Response({"message": f"Produto com ID {produto} não encontrado."}, status=status.HTTP_404_NOT_FOUND)

            item_pedido_serializer = ItemPedidoSerializer(data={
                "pedido": pedido.id,
                "produto": produto_id,
                "quantidade": quantidade,
                "user_admin": pedido_data["user_admin"],
                "loja": pedido_data["loja"],
                "cliente": pedido_data["cliente"],
            })

            if item_pedido_serializer.is_valid():
                item_pedido_serializer.save()

            else:
                pedido.delete()
                return Response(item_pedido_serializer.errors, status=status.HTTP_404_NOT_FOUND)
            
        # verifica se tem mesa
        if pedido.mesa:
            atualizar_mesa_ocupada(pedido.mesa.id)
            # return Response(f"Status da mesa {pedido.mesa} foi atualizado!")

        # verifica se tem apartamento
        if pedido.apartamento:
            atualizar_apartamento_ocupado(pedido.apartamento.id)
            # return Response(f"Status do apartamento {pedido.apartamento} foi atualizado!")


        # CAHAM FUNACO IMPRIMIR COMANDA COZINHA
        # CHAMA FUNCAO IMPIRMIR PEDIDO
        # print("imprimir cupom...")

        print(ultimo_pedido_data)

        # return Response( pedido_serializer.data, status=status.HTTP_201_CREATED)
        return Response({"pedido": ultimo_pedido_data}, status=status.HTTP_201_CREATED)
    

class ItemPedidoUpdateView(APIView):
    def put(self, request, pk, format=None):
        try:
            item_pedido = ItemPedido.objects.get(pk=pk)
        except ItemPedido.DoesNotExist:
            return Response({"message": f"Item de pedido com ID {pk} não encontrado."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ItemPedidoSerializer(item_pedido, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OperadorViewSet(viewsets.ModelViewSet):
    queryset = Operador.objects.all()
    serializer_class = OperadorSerializer



class InformacoesOperadorViewSet(viewsets.ViewSet):
    serializer_class = InformacoesOperadorSerializer

    def list(self, request):
        operadores = Operador.objects.all()
        formas_de_pagamento = FormaPagamento.objects.all()
        informacoes_operadores = []

        for operador in operadores:
            informacoes_operador = {
                'operador_id': operador.id,
                'nome': operador.nome,
                'informacoes_formas_pagamento': []
            }

            for forma_pagamento in formas_de_pagamento:
                vendas = Pedido.objects.filter(
                    operador=operador,
                    status='PG',
                    produto__forma_pagamento=forma_pagamento  # Relacionamento entre Pedido e FormaPagamento
                ).aggregate(total=Sum('valor_do_pedido'))['total'] or 0.00

                informacoes_forma_pagamento = {
                    'forma_pagamento_id': forma_pagamento.id,
                    'descricao': forma_pagamento.descricao,
                    'vendas': vendas,
                }

                informacoes_operador['informacoes_formas_pagamento'].append(informacoes_forma_pagamento)

            sangria_total = SangriaDeCaixa.objects.filter(operador=operador).aggregate(total=Sum('valor'))['total'] or 0.00
            vendas_total = sum(info['vendas'] for info in informacoes_operador['informacoes_formas_pagamento'])
            saldo_total = vendas_total - sangria_total

            informacoes_operador['sangria_total'] = sangria_total
            informacoes_operador['vendas_total'] = vendas_total
            informacoes_operador['saldo_total'] = saldo_total

            informacoes_operadores.append(informacoes_operador)

        serializer = InformacoesOperadorSerializer(informacoes_operadores, many=True)
        return Response(serializer.data)
    
    

# retorna os pedidos por mesa ID
class PedidoMesaViewSet(viewsets.ModelViewSet):
    serializer_class = PedidoSerializer

    def list(self, request, *args, **kwargs):
        mesa_id = self.kwargs['mesa_id']
        loja_id = self.kwargs['loja_id']

        # Obtém o caixa aberto
        caixa_aberto = AberturaFechamentoCaixa.objects.filter(status='A').first()

        # Verifica se há um caixa aberto
        if not caixa_aberto:
            raise Http404("Não há caixa aberto no momento.")
        
        # Filtra os pedidos apenas para o caixa aberto e associados à mesa
        pedidos = Pedido.objects.filter(
            mesa_id=mesa_id,
            loja_id=loja_id,
            caixa=caixa_aberto
        )

        # Agora, você pode criar a estrutura de dados desejada diretamente do pedido
        pedidos_mesas = []
        # numero_item = 1
        for pedido in pedidos:
            cliente = pedido.cliente
            proprietario = pedido.proprietario

            garcon= pedido.garcon.nome if pedido.garcon else ""


            cliente_id = cliente.nome if cliente else ""
            proprietario_id = proprietario.nome if proprietario else ""

            # cliente_ou_proprietario = cliente_id or proprietario_id 

            cliente_saldo = str(cliente.saldo) if cliente else "0.00"
            proprietario_saldo = str(proprietario.saldo) if proprietario else "0.00"

            pedido_data = {
                "id": pedido.id,
                "item_pedido": [
                    {
                        "id": item.id,
                        # "numero_item": str(numero_item).zfill(4),
                        "quantidade": item.quantidade,
                        "created": item.created,
                        "updated": item.updated,
                        "pedido": item.pedido.id,
                        "produto": item.produto.id,
                        "user_admin": item.user_admin.id,
                        "loja": item.loja.id
                    } for item in pedido.item_pedido.all()
                ],
                "mesa": pedido.mesa.numero,
                "garcon": garcon,
                "valor_do_pedido": str(pedido.valor_do_pedido),
                "taxa": str(pedido.taxa),
                "valor_total_a_pagar": str(pedido.valor_total_a_pagar),
                "caixa": pedido.caixa.id,
                "status": pedido.status,
                "created": pedido.created,
                "updated": pedido.updated,
                "cliente": cliente_id,
                "saldo_cliente": str(cliente_saldo),
                "proprietario": proprietario_id,
                "saldo_proprietario": str(proprietario_saldo),
                "user_admin": pedido.user_admin.id,
                "loja": pedido.loja.id,
                "operador": pedido.operador.nome,
                "produto": [produto.id for produto in pedido.produto.all()]
            }
            pedidos_mesas.append(pedido_data)

        response_data = {
            "pedidos_mesas": pedidos_mesas
        }

        return Response(response_data)
    
# # retorna os pedidos por apartamento ID
class PedidoApartamentoViewSet(viewsets.ModelViewSet):
    serializer_class = PedidoSerializer

    def list(self, request, *args, **kwargs):
        apartamento_id = self.kwargs['apartamento_id']
        loja_id = self.kwargs['loja_id']

        # Obtém o caixa aberto
        caixa_aberto = AberturaFechamentoCaixa.objects.filter(status='A').first()

        # Verifica se há um caixa aberto
        if not caixa_aberto:
            raise Http404("Não há caixa aberto no momento.")
        
        # Filtra os pedidos apenas para o caixa aberto e associados ao apartamento
        pedidos = Pedido.objects.filter(
            apartamento_id=apartamento_id,
            loja_id=loja_id,
            caixa=caixa_aberto
        )

        # Agora, você pode criar a estrutura de dados desejada diretamente do pedido
        pedidos_apartamentos = []
        for pedido in pedidos:
            cliente = pedido.cliente
            proprietario = pedido.proprietario

            garcon= pedido.garcon.nome if pedido.garcon else ""

            cliente_id = cliente.nome if cliente else ""
            proprietario_id = proprietario.nome if proprietario else ""

            cliente_saldo = str(cliente.saldo) if cliente else ""
            proprietario_saldo = str(proprietario.saldo) if proprietario else ""
            pedido_data = {
                "id": pedido.id,
                "item_pedido": [
                    {
                        "id": item.id,
                        "quantidade": item.quantidade,
                        "created": item.created,
                        "updated": item.updated,
                        "pedido": item.pedido.id,
                        "produto": item.produto.id,
                        "user_admin": item.user_admin.id,
                        "loja": item.loja.id
                    } for item in pedido.item_pedido.all()
                ],
                "apartamento": pedido.apartamento.numero,
                "garcon": garcon,
                "valor_do_pedido": str(pedido.valor_do_pedido),
                "taxa": str(pedido.taxa),
                "valor_total_a_pagar": str(pedido.valor_total_a_pagar),
                "caixa": pedido.caixa.id,
                "status": pedido.status,
                "created": pedido.created,
                "updated": pedido.updated,
                "cliente": cliente_id,
                "saldo_cliente": str(cliente_saldo),
                "proprietario": proprietario_id,
                "saldo_proprietario": str(proprietario_saldo),
                "user_admin": pedido.user_admin.id,
                "loja": pedido.loja.id,
                "operador": pedido.operador.nome,
                "produto": [produto.id for produto in pedido.produto.all()]
            }
            pedidos_apartamentos.append(pedido_data)

        response_data = {
            "pedidos_apartamentos": pedidos_apartamentos
        }

        return Response(response_data)

import smtplib
from email.mime.text import MIMEText
from django.core.mail import send_mail
from django.conf import settings

class PagamentoCreateView(APIView):

    def enviar_email_proprietario(self, proprietario, valor_voucher, pedido):
        subject = 'Compra Realizada com Sucesso'
        message = f'Em {pedido.created},\n\n'
        message = f'Olá {proprietario.nome},\n\n'
        message += f'Seu pedido foi realizado com sucesso!\n\n'
        message += f'Saldo Anterior: R$ {proprietario.saldo + valor_voucher}\n'
        
        

        # Ajuste para acessar os produtos através da relação item_pedido
        items = pedido.item_pedido.all()

        
        for item in items:
            quantidade = item.quantidade
            produto_nome = item.produto.nome
            valor_unitario = item.produto.preco_de_venda
            subtotal_item = quantidade * valor_unitario

            message += f'Produto: {produto_nome}, Quantidade: {int(quantidade)}, Valor Unitário: R$ {valor_unitario:.2f}, Subtotal: R$ {subtotal_item:.2f}\n'



        # Adicione as informações de taxa, subtotal e total
         # Adicione as informações de taxa, subtotal e total
        message += f'\nTaxa: R$ {pedido.taxa:.2f}\n'
        message += f'Subtotal: R$ {pedido.valor_do_pedido:.2f}\n'
        message += f'Total: R$ {pedido.valor_total_a_pagar:.2f}\n'
        message += f'Saldo Atual: R$ {proprietario.saldo}\n\n'
        message += 'Obrigado por utilizar nosso sistema.'
        send_mail(subject, message, settings.EMAIL_HOST_USER, [proprietario.email])
        
    def enviar_email_proprietario_saldo_recusado(self, proprietario, valor_voucher, pedido):
        subject = 'Compra Recusado seu saldo está abaixo do valor da compar!'
        message = f'Em {pedido.created},\n\n'
        message = f'Olá {proprietario.nome},\n\n'
        message += f'Seu pedido foi recusado!\n\n'
        message += f'Saldo Disponivel: R$ {proprietario.saldo}\n'
        
        message += 'Obrigado por utilizar nosso sistema.'
        send_mail(subject, message, settings.EMAIL_HOST_USER, [proprietario.email])

    # Eviar email para o cliente 
    def enviar_email_cliente(self, cliente, valor_voucher, pedido):
        subject = 'Compra Realizada com Sucesso'
        message = f'Em {pedido.created},\n\n'
        message = f'Olá {cliente.nome},\n\n'
        message += f'Seu pedido foi realizado com sucesso!\n\n'
        message += f'Saldo Anterior: R$ {cliente.saldo + valor_voucher}\n'
        
        

        # Ajuste para acessar os produtos através da relação item_pedido
        items = pedido.item_pedido.all()

        
        for item in items:
            quantidade = item.quantidade
            produto_nome = item.produto.nome
            valor_unitario = item.produto.preco_de_venda
            subtotal_item = quantidade * valor_unitario

            message += f'Produto: {produto_nome}, Quantidade: {int(quantidade)}, Valor Unitário: R$ {valor_unitario:.2f}, Subtotal: R$ {subtotal_item:.2f}\n'



        # Adicione as informações de taxa, subtotal e total
         # Adicione as informações de taxa, subtotal e total
        message += f'\nTaxa: R$ {pedido.taxa:.2f}\n'
        message += f'Subtotal: R$ {pedido.valor_do_pedido:.2f}\n'
        message += f'Total: R$ {pedido.valor_total_a_pagar:.2f}\n'
        message += f'Saldo Atual: R$ {cliente.saldo}\n\n'
        message += 'Obrigado por utilizar nosso sistema.'
        send_mail(subject, message, settings.EMAIL_HOST_USER, [cliente.email])

    def enviar_email_cliente_saldo_recusado(self, cliente, pedido):
        subject = 'Compra Recusado seu saldo está abaixo do valor da compar!'
        message = f'Em {pedido.created},\n\n'
        message = f'Olá {cliente.nome},\n\n'
        message += f'Seu pedido foi recusado!\n\n'
        message += f'Saldo Disponivel: R$ {cliente.saldo}\n'
        
        message += 'Obrigado por utilizar nosso sistema.'
        send_mail(subject, message, settings.EMAIL_HOST_USER, [cliente.email])


    def post(self, request, format=None):
        pagamento_data = request.data

        print(pagamento_data)

        pagamento_pedido_data = pagamento_data.get('pagamento_pedido')

        pedido_id = pagamento_pedido_data.get("pedido")
        try:
            pedido = Pedido.objects.get(pk=pedido_id)
        except Pedido.DoesNotExist:
            raise Http404("Pedido não encontrado.")
        # Verifique o valor do pedido
        valor_do_pedido = pedido.valor_do_pedido


        pagamento_pedido_serializer = PagamentoPedidoSerializer(data=pagamento_pedido_data)
        if pagamento_pedido_serializer.is_valid():
            pagamento_pedido = pagamento_pedido_serializer.save()

            formas_de_pagamentos_data = pagamento_data.get("formas_de_pagamentos")


            if formas_de_pagamentos_data:
                for item_data in formas_de_pagamentos_data:
                    item_data['pagamentos'] = pagamento_pedido.id

                relacao_forma_pagamento_serializer = RelacaoFormaPagamentoSerializer(data=formas_de_pagamentos_data, many=True)

                if relacao_forma_pagamento_serializer.is_valid():
                    relacao_forma_pagamento_serializer.save()

                    # Adicione a verificação da forma de pagamento "vouche"
                    # Obtém o ID da forma de pagamento
                    forma_pagamento_id = item_data.get("forma_pagamento")

                    # Obtém a descrição da forma de pagamento
                    forma_pagamento_descricao = FormaPagamento.objects.get(pk=forma_pagamento_id).descricao

                    # Enviar e-mail para o proprietário  
                    if forma_pagamento_descricao == "Voucher":
                        # Verifique se o proprietário existe no pedido
                        if pedido.proprietario:
                            # Obtém o saldo atual do proprietário
                            saldo_proprietario = pedido.proprietario.saldo
                            # Obtém o valor do voucher
                            valor_voucher = Decimal(item_data.get("valor"))

                            if saldo_proprietario >= valor_voucher:
                                # Diminui o valor do voucher do saldo do proprietário
                                pedido.proprietario.saldo = saldo_proprietario - valor_voucher
                                pedido.proprietario.save()
                                # Enviar e-mail para o proprietário
                                self.enviar_email_proprietario(pedido.proprietario, valor_voucher, pedido)
                            else: 
                                self.enviar_email_proprietario_saldo_recusado(pedido.proprietario, valor_voucher, pedido)
                                message = f"Saldo do proprietário não é suficiente: {pedido.proprietario.saldo}"
                                return Response({"message": message}, status=status.HTTP_400_BAD_REQUEST)
                            


                        # Verifique se o cliente existe no pedido   
                        if pedido.cliente:
                            #Saldo do cliente
                            saldo_cliente = pedido.cliente.saldo
                            #valor do Vouche
                            valor_voucher = Decimal(item_data.get("valor"))
                            if saldo_cliente >= valor_voucher:
                                # Diminui o valor do voucher do saldo do cliente
                                pedido.cliente.saldo = saldo_cliente - valor_voucher
                                pedido.cliente.save()

                                self.enviar_email_cliente(pedido.cliente, valor_voucher, pedido)
                            else: 
                                self.enviar_email_cliente_saldo_recusado(pedido.cliente, pedido)
                                message = f"Saldo do cliente não é suficiente: {pedido.cliente.saldo}"
                                return Response({"message": message}, status=status.HTTP_400_BAD_REQUEST)


                    # Verifique o valor pago e atualize o status do pedido se necessário
                    valor_pago = sum(float(item["valor"])for item in formas_de_pagamentos_data)

                    print(valor_pago, ' valor pago atual')

                    valor_pago_formatado = "{:.2f}".format(valor_pago)

                    valor_total_com_taxa = Decimal(valor_do_pedido) + pedido.taxa


                    if Decimal(valor_pago_formatado) < Decimal(valor_total_com_taxa):
                        print('simm')
                        print(valor_do_pedido)
                        pagamento_pedido.delete()

                        return Response({"error": "O valor informado é menor que o valor da venda!"}, status=status.HTTP_400_BAD_REQUEST)
                    elif Decimal(valor_pago_formatado) >= Decimal(valor_total_com_taxa):
                        pedido.status = 'PG'
                        pedido.save()

                    # apos o pagamento imprimir o cupom nao fiscal
                        # print(f"Impimindo o cupom do pedido {pedido}")
                        if verificar_impressora_conectada(0x1FC9, 0x2016):
                            imprimir_cupom(pedido)
                            print("Cupom impresso com sucesso")
                        else:
                            print("Impressora não está conectada!")
                            

                    #atualiza o status de mesa para ocupada 
                    if pedido.mesa:
                        ataulizar_mesa_livre(pedido.mesa.id)
                        # return Response("Mesa atualizado")

                    # atualiza o status de apartamento para ocupado
                    if pedido.apartamento:
                        atualizar_apartamento_livre(pedido.apartamento.id)
                        # return Response("Apartamento atualizado")



                
                    return Response(
                        {
                            "pagamento_pedido": pagamento_pedido_serializer.data,
                            "formas_de_pagamento": relacao_forma_pagamento_serializer.data,
                            "message" : "Venda finalizada!"
                        },
                        status=status.HTTP_201_CREATED
                    )
                else:
                    pagamento_pedido.delete()
                    return Response(relacao_forma_pagamento_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({"error": "A lista de formas de pagamento não pode ser vazia."}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response(pagamento_pedido_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    def get(self, request):
        # Verificar se há um caixa aberto para o operador
        caixa_aberto = AberturaFechamentoCaixa.objects.filter(status='A').first()

        # Se não houver caixa aberto, lançar uma exceção 404
        if not caixa_aberto:
            raise Http404("Não há caixa aberto no momento.")

        soma_por_forma_pagamento = {}
        
        for forma_pagamento in FormaPagamento.objects.all():
            # Calcular a soma dos valores para cada forma de pagamento
            soma_valores = RelacaoFormaPagamento.objects.filter(
                pagamentos__caixa=caixa_aberto,
                forma_pagamento=forma_pagamento
            ).aggregate(Sum('valor'))['valor__sum']

            # Formatando o valor para duas casas decimais
            soma_valores_formatado = round(soma_valores or 0, 2)

            # Adicionar a soma ao dicionário, usando o nome da forma de pagamento como chave
            soma_por_forma_pagamento[forma_pagamento.descricao] = soma_valores_formatado or 0

        return Response({'espelho_caixa': soma_por_forma_pagamento})


from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
@api_view(['POST'])
def abrir_caixa(request):
    # Obter dados da solicitação
    caixa_data = request.data.get('caixa', {})

    # Extraia os dados do caixa
    codigo_operador = caixa_data.get('codigo_operador')
    valor_inicial = caixa_data.get('valor_inicial')

    # Validar código do operador
    operador = get_object_or_404(Operador, codigo=codigo_operador)


    if not operador.caixa_aberto:
        # Criar instância do modelo se o operador for encontrado
        if operador:

            # Acessar o ID do operador
            operador_id = operador.id
            caixa_data['operador'] = operador.id
            caixa_data['codigo_operador'] = operador.codigo
            caixa_data['valor_inicial'] = valor_inicial
            caixa_data['loja'] = operador.loja.id

            caixa_serializer = AberturaFechamentoCaixaSerializer(data=caixa_data)

            if caixa_serializer.is_valid():
                caixa_serializer.save()
                # Atualize o campo caixa_aberto no operador
                operador.caixa_aberto = True
                operador.save()
                return Response({'mensagem': 'Caixa aberto com sucesso!', 'caixa_aberto': True, "operador_id": operador_id})
            else:
                return Response({'erro': caixa_serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
            
        else:
            return Response({'erro': 'Código de operador inválido'}, status=status.HTTP_400_BAD_REQUEST)
    else: 
        return Response({'erro': 'Existe um caixa aberto para esse Operador'}, status=status.HTTP_400_BAD_REQUEST)
    



from django.db import transaction

@api_view(['POST'])
def fechar_caixa(request):
    # Obter dados da solicitação
    caixa_data = request.data.get('fechar_caixa', {})

    # Extraia os dados do caixa
    codigo_operador = caixa_data.get('codigo_operador')
    # finalizadoras = caixa_data.get('finalizadoras', [])

    if not codigo_operador:
        return Response({'erro': 'O campo Código do operador não pode ser vazio'}, status=status.HTTP_400_BAD_REQUEST)

    # Validar código do operador
    operador = get_object_or_404(Operador, codigo=codigo_operador)

    # Verificar se há um caixa aberto para o operador
    caixa_aberto = AberturaFechamentoCaixa.objects.filter(operador=operador, status='A').first()

    if caixa_aberto:

         # Verificar se há pedidos pendentes com status 'PE'
        pedidos_pendentes = Pedido.objects.filter(Q(status='PE'))

        if pedidos_pendentes.exists():
            return Response({'message': 'Existem pedidos pendentes. Não é possível fechar o caixa.'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            for forma_pagamento in FormaPagamento.objects.all():
                
                # Calcule a soma dos valores para a forma de pagamento usando RelacaoFormaPagamento
                soma_valores = RelacaoFormaPagamento.objects.filter(
                    pagamentos__caixa=caixa_aberto,
                    forma_pagamento=forma_pagamento
                ).aggregate(Sum('valor'))['valor__sum']

                # Registre a soma no modelo RegistroFormaPagamento
                RegistroFormaPagamento.objects.create(
                    caixa=caixa_aberto,
                    forma_pagamento=forma_pagamento,
                    valor_total=soma_valores or 0  # Garanta que seja zero se não houver valor
                )
            for finalizadora in caixa_data["finalizadoras"]:
                forma_pagamento_id = finalizadora['forma_pagamento']
                valor = finalizadora['valor']

                # Verifique se a forma de pagamento existe
                forma_pagamento = get_object_or_404(FormaPagamento, pk=forma_pagamento_id)

                # Registre a soma no modelo RegistroFormaPagamento
                registro_finalizadoras_serializer = RegistroFecharCaixaFormaPagamentoSerializer(
                    data={
                        "caixa": caixa_aberto.id,
                        "forma_pagamento": forma_pagamento.id,
                        "valor": valor
                    }
                )

                if registro_finalizadoras_serializer.is_valid():
                    registro_finalizadoras_serializer.save()

                else:
                    return Response(registro_finalizadoras_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            # Atualizar dados do caixa e fechar
            caixa_aberto.status = 'F'
            caixa_aberto.data_hora_fechamento = timezone.now() 
            caixa_aberto.save()

            # Atualize o campo caixa_aberto no operador
            operador.caixa_aberto = False
            operador.save()

            # Obtendo informações dos modelos
            registros_forma_pagamento = RegistroFormaPagamento.objects.filter(caixa=caixa_aberto)
            registros_finalizadoras = RegistroFecharCaixaFormaPagamento.objects.filter(caixa=caixa_aberto)
            sangrias_caixa = SangriaDeCaixa.objects.filter(caixa=caixa_aberto)



            # Antes do loop
            print("Início do loop de cálculo de diferença")

            # Crie um dicionário para armazenar as diferenças
            diferencas = []

            # Itera sobre as formas de pagamento e calcula a diferença
            for registro_forma_pagamento in registros_forma_pagamento:
                forma_pagamento_id = registro_forma_pagamento.forma_pagamento_id 
                # Obtém a forma de pagamento associada ao registro
                forma_pagamento = FormaPagamento.objects.get(pk=forma_pagamento_id)
                
                # Agora, você pode acessar a descrição
                descricao_forma_pagamento = forma_pagamento.descricao
                valor_faturado = registro_forma_pagamento.valor_total

                # Obtém o valor lançado manualmente para a forma de pagamento
                valor_lancado_manualmente = registros_finalizadoras.filter(
                    forma_pagamento=registro_forma_pagamento.forma_pagamento
                ).aggregate(Sum("valor"))["valor__sum"]
                
                # Calcula a diferença entre o total faturado e o total lançado manualmente
                diferenca = (valor_lancado_manualmente or 0) - valor_faturado

                # Adiciona a diferença à lista
                diferenca_value = {
                    "id": forma_pagamento_id,
                    "descricao": descricao_forma_pagamento,
                    "valor_faturado": float(valor_faturado),
                    "valor_lancado_manualmente": float(valor_lancado_manualmente or 0),
                    "diferenca": float(diferenca)
                }
                diferencas.append(diferenca_value)

                # Agora você pode usar a variável 'diferencas' conforme necessário
                print(
                    f"Faturado para forma de pagamento {forma_pagamento_id} ({descricao_forma_pagamento}): {valor_faturado}, "
                    f"Lançado manualmente: {valor_lancado_manualmente or 0}, Diferença: {diferenca}"
                )

            # Após o loop
            print("Fim do loop de cálculo de diferença")


            # Atribua o dicionário ao campo JSONField no modelo
            RelatorioCaixa.objects.create(
                caixa_aberto=caixa_aberto,
                registros_forma_pagamento=list(registros_forma_pagamento.values()),
                registros_finalizadoras=list(registros_finalizadoras.values()),
                sangrias_caixa=list(sangrias_caixa.values()),
                diferenca_forma_pagamento=diferencas,
            )


        return Response({'message': 'Caixa fechado com sucesso!'})
    else:
        return Response({'erro': 'Não há caixa aberto para o operador'}, status=status.HTTP_400_BAD_REQUEST)




class CaixaAbertoViewSet(viewsets.ModelViewSet):
    queryset = AberturaFechamentoCaixa.objects.all()
    serializer_class = AberturaFechamentoCaixaSerializer

    @action(detail=False, methods=['GET'])
    def caixa_aberto_por_operador(self, request, *args, **kwargs):
        operador_id = request.query_params.get('operador_id')
        loja_id = request.query_params.get('loja_id')

        if not operador_id:
            return Response({'error': 'O parâmetro operador_id é obrigatório'}, status=400)

        try:
            caixa_aberto = AberturaFechamentoCaixa.objects.filter(
                operador__id=operador_id,
                loja__id=loja_id,
                status='A'  # 'A' para Aberto
            ).latest('data_hora_abertura')

            serializer = self.get_serializer(caixa_aberto)
            return Response({"caixa_aberto": serializer.data})

        except AberturaFechamentoCaixa.DoesNotExist:
            return Response({'message': 'Nenhum caixa aberto encontrado para o operador informado'}, status=404)
        

class SangriaDeCaixaViewSet(viewsets.ModelViewSet):
    serializer_class = SangriaDeCaixaSerializer

    @action(detail=False, methods=['get'])
    def sangrias_por_loja(self, request, *args, **kwargs):
        # Obtenha o ID da loja a partir dos parâmetros da solicitação ou qualquer outra fonte
        loja_id = self.request.query_params.get('loja_id')

        # Filtrar sangrias com base na loja
        queryset = SangriaDeCaixa.objects.filter(loja__id=loja_id)

        serializer = SangriaDeCaixaSerializer(queryset, many=True)

        return Response({"sangrias": serializer.data})
    
#Post em sangria     
@api_view(['POST'])
def criar_sangria(request):
    sangria_data = request.data.get('sangria', {})


    # Extraia os dados da sangria
    operador_id = sangria_data.get('operador')
    loja_id = sangria_data.get('loja')



    # Verifique se o caixa está aberto
    try:
        caixa_aberto = AberturaFechamentoCaixa.objects.get(
            operador__id=operador_id,
            loja__id=loja_id,
            status='A'  
        )


        # Calcule a soma para dinheiro
        soma_dinheiro = 0
        for forma_pagamento in FormaPagamento.objects.all():
            if forma_pagamento.descricao == 'Dinheiro':  # Adapte para a descrição real da forma de pagamento em dinheiro
                soma_dinheiro += RelacaoFormaPagamento.objects.filter(
                    pagamentos__caixa=caixa_aberto,
                    forma_pagamento=forma_pagamento
                ).aggregate(Sum('valor'))['valor__sum'] or 0

        # Calcule a soma total das sangrias já realizadas
        total_sangrias = SangriaDeCaixa.objects.filter(caixa=caixa_aberto).aggregate(Sum('valor'))['valor__sum'] or 0

        # Verifique se o valor da sangria é maior que o saldo disponível em dinheiro
        valor_sangria = int(sangria_data.get('valor', 0))
        saldo_disponivel_dinheiro = max(Decimal('0'), int(soma_dinheiro) - int(total_sangrias))
        if valor_sangria > saldo_disponivel_dinheiro:
            return Response({'error': f'Valor de sangria em dinheiro excede o saldo disponível em caixa que é R${saldo_disponivel_dinheiro},00 '}, status=status.HTTP_400_BAD_REQUEST)

    except AberturaFechamentoCaixa.DoesNotExist:
        return Response({'error': 'O caixa não está aberto para o operador e loja informados'}, status=status.HTTP_400_BAD_REQUEST)
    except MultipleObjectsReturned:
        return Response({'error': 'Mais de um caixa aberto para o operador e loja informados'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # Adicione os campos necessários antes de serializar
    sangria_data['caixa'] = caixa_aberto.id

    # Verifique se o motivo é 'R' e, se não for, exija a descrição
    if sangria_data.get('motivo') != 'R' and not sangria_data.get('descricao'):
        return Response({'error': 'Descricao é obrigatório para Despesas'}, status=status.HTTP_400_BAD_REQUEST)
    
   
    # Serialize os dados
    serializer = SangriaDeCaixaSerializer(data=sangria_data)

    # Valide os dados
    if serializer.is_valid():
        # Salve a instância
        sangria = serializer.save()

        # imprimir comprovante sangria
        if verificar_impressora_conectada(0x1FC9, 0x2016):
            comprovante_sangria(sangria)
            print("Cupom impresso com sucesso")
        else:
            print("Impressora não está conectada!")
        
        # Retorne uma resposta de sucesso
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    

    # Se os dados não forem válidos, retorne uma resposta de erro
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class RelatorioCaixaAPIView(APIView):
     def get(self, request, format=None):
        # Obtém o último objeto RelatorioCaixa
        ultimo_relatorio_caixa = RelatorioCaixa.objects.last()
        
        # Verifica se há um objeto antes de tentar serializar
        if ultimo_relatorio_caixa is not None:
            # Serializa o último objeto
            serializer = RelatorioCaixaSerializer(ultimo_relatorio_caixa)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({'mensagem': 'Nenhum relatório encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        


class AnalizeViewSet(viewsets.ModelViewSet):
    queryset = Pedido.objects.all()
    # serializer_class = PedidoSerializer  # Substitua pelo serializer correto

    @action(detail=False, methods=['GET'])
    def pedidos_por_loja_na_data_de_hoje(self, request):
        # Obtenha a data de hoje
        today = timezone.now()

       
        # print(pedidos_por_loja)
        # somaaa = [25, 25, 10, 143, 143]

        # print(Sum(somaaa), 'valor somado')


        # faturamento_por_loja = Pedido.objects.filter(date_created=today.date()).values('loja__nome').annotate(
        #     faturamento=Sum('valor_do_pedido')
        # )

        # # Exibe o resultado
        # for dados_loja in faturamento_por_loja:
        #     print(f"Loja: {dados_loja['loja__nome']}")
        #     print(f"Faturamento: R${dados_loja['faturamento']:.2f}")
        #     print("-----")

        # Consulta inicial para obter a lista de lojas
        lojas = Pedido.objects.filter(date_created=today.date()).values('loja__nome').distinct()

        # Inicializar pedidos_por_loja como uma lista vazia
        pedidos_por_loja = []

        # Iterar sobre as lojas e adicionar os resultados ao pedidos_por_loja
        for loja in lojas:
            pedidos_por_loja.append(
                {
                    'loja__nome': loja['loja__nome'],
                    'quantidade_pedidos': Pedido.objects.filter(date_created=today.date(), loja__nome=loja['loja__nome']).aggregate(quantidade_pedidos=Count('id', distinct=True))['quantidade_pedidos'],
                    'faturamento': Pedido.objects.filter(date_created=today.date(), loja__nome=loja['loja__nome']).aggregate(faturamento=Sum('valor_do_pedido'))['faturamento'],
                    'ticket_medio': Pedido.objects.filter(date_created=today.date(), loja__nome=loja['loja__nome']).aggregate(ticket_medio=Avg('valor_do_pedido'))['ticket_medio'],
                     'margem_lucro': Pedido.objects.filter(date_created=today.date(), loja__nome=loja['loja__nome']).aggregate(
                margem_lucro=ExpressionWrapper(
                    (Sum(F('item_pedido__quantidade') * (F('item_pedido__produto__preco_de_venda') - F('item_pedido__produto__preco_de_compra'))) /
                    Sum(F('item_pedido__quantidade') * F('item_pedido__produto__preco_de_venda'))) * 100,
                    output_field=fields.FloatField()
                    )
                )['margem_lucro'],
                }
            )


        print(pedidos_por_loja)

        # Identifique os 5 melhores clientes que compram mais
        melhores_clientes = Pedido.objects.filter(date_created=today.date()).values('cliente__nome').annotate(
            total_compras=Count('id'),
            total_gasto=Sum('valor_do_pedido')
        ).order_by('-total_gasto')[:5]

        # Agrupe os pedidos por hora
        pedidos_por_hora = Pedido.objects.filter(date_created=today.date()).annotate(
            hora=TruncHour('created'),
        ).values('hora').annotate(
            total_vendas=Count('id')
        )

        # vendas_por_hora = [{'hora': pedido['created'].strftime('%H:%M'), 'total_vendas': pedido['total_vendas']} for pedido in pedidos_por_hora]

        # Adicione o valor total por forma de pagamento
        total_por_forma_pagamento = RelacaoFormaPagamento.objects.filter(pagamentos__pedido__date_created=today.date()).values('forma_pagamento__descricao').annotate(
            valor_total=Sum('valor')
        )


        # Calcular os top 5 produtos mais vendidos por quantidade
        # Calcular os top 5 produtos mais vendidos por quantidade
        produtos_mais_vendidos = ItemPedido.objects.filter(pedido__date_created=today.date()).values('produto__nome', 'produto__tipo_produto').annotate(
            quantidade_vendida=Sum('quantidade'),
            # quantidade_peso=Case(
            #     When(produto__tipo_produto='AG', then=ExpressionWrapper(Sum('quantidade'), output_field=fields.DecimalField()) / 1000),  # Exemplo: converter gramas para quilogramas
            #     default=Value(None),
            #     output_field=fields.DecimalField()
            # )
        ).order_by('-quantidade_vendida')[:5]


        # Calcular o valor médio de lucro para cada produto
        valor_medio_lucro = Produto.objects.annotate(
            valor_medio_lucro=Avg(ExpressionWrapper((F('preco_de_venda') - F('preco_de_compra')) / F('preco_de_compra') * 100, output_field=fields.FloatField()))
        ).values('nome', 'valor_medio_lucro')

        # Filtre os pedidos por cliente, sexo e data de hoje
        pedidos_por_cliente_e_sexo = Pedido.objects.filter(
            date_created=today
        ).values('cliente__sexo').annotate(
            quantidade_pedidos=Count('id'),
            faturamento=Sum('valor_do_pedido')
        )


        # Mapeie o valor do campo 'sexo' para 'Feminino' ou 'Masculino'
        for pedido in pedidos_por_cliente_e_sexo:
            pedido['cliente__sexo'] = 'Feminino' if pedido['cliente__sexo'] == 'F' else 'Masculino'
        # Adicione a soma total ao resultado final
        resultado_final = {
            'analizes': pedidos_por_loja,
            'vendas_por_hora': pedidos_por_hora,
            'total_forma_pagamento' : total_por_forma_pagamento,
            'melhores_clientes': melhores_clientes,
            'produtos_mais_vendidos': produtos_mais_vendidos,
            'valor_medio_lucro': valor_medio_lucro,
            'clientes_por_sexo': pedidos_por_cliente_e_sexo  ,
        }

        


        return Response(resultado_final, status=status.HTTP_200_OK)
    

# ANALIZE DA SEMANA ATUAL COMECANDO NO DOMINGO E FINALIZA NA SEGUNDA 

    @action(detail=False, methods=['GET'])
    def pedidos_por_loja_na_semana_atual(self, request):
        # Obtenha a data do domingo da semana atual
        today = datetime.now()
        sunday_of_current_week = today - timedelta(days=(today.weekday() + 1) % 7)

        # Defina a data final como segunda-feira às 23:59
        end_of_week = sunday_of_current_week + timedelta(days=8, hours=23, minutes=59)

        # Filtre os pedidos por loja e semana atual
        pedidos_por_loja = Pedido.objects.filter(
            date_created__range=(sunday_of_current_week, end_of_week)
        ).values('loja__nome').annotate(
            quantidade_pedidos=Count('id'),
            faturamento=Sum('valor_do_pedido'),
            ticket_medio=Avg('valor_do_pedido'),
            margem_lucro=ExpressionWrapper(
                (Sum(F('item_pedido__quantidade') * (F('item_pedido__produto__preco_de_venda') - F('item_pedido__produto__preco_de_compra'))) /
                 Sum(F('item_pedido__quantidade') * F('item_pedido__produto__preco_de_venda'))) * 100,
                output_field=fields.FloatField()
            )
        )

        # Identifique os 5 melhores clientes que compram mais
        melhores_clientes = Pedido.objects.filter(
            date_created__range=(sunday_of_current_week, end_of_week)
        ).values('cliente__nome').annotate(
            total_compras=Count('id'),
            total_gasto=Sum('valor_do_pedido')
        ).order_by('-total_gasto')[:5]

        # Agrupe os pedidos por hora
        pedidos_por_hora = Pedido.objects.filter(
            date_created__range=(sunday_of_current_week, end_of_week)
        ).annotate(
            hora=TruncHour('created'),
        ).values('hora').annotate(
            total_vendas=Count('id')
        )

        # Adicione o valor total por forma de pagamento
        total_por_forma_pagamento = RelacaoFormaPagamento.objects.filter(
            pagamentos__pedido__date_created__range=(sunday_of_current_week, end_of_week)
        ).values('forma_pagamento__descricao').annotate(
            valor_total=Sum('valor')
        )

        # Calcular os top 5 produtos mais vendidos por quantidade
        produtos_mais_vendidos = ItemPedido.objects.filter(
            pedido__date_created__range=(sunday_of_current_week, end_of_week)
        ).values('produto__nome', 'produto__tipo_produto').annotate(
            quantidade_vendida=Sum('quantidade')
        ).order_by('-quantidade_vendida')[:5]

        # Calcular o valor médio de lucro para cada produto
        valor_medio_lucro = Produto.objects.annotate(
            valor_medio_lucro=Avg(ExpressionWrapper((F('preco_de_venda') - F('preco_de_compra')) / F('preco_de_compra') * 100, output_field=fields.FloatField()))
        ).values('nome', 'valor_medio_lucro')

        # Filtre os pedidos por cliente, sexo e semana atual
        pedidos_por_cliente_e_sexo = Pedido.objects.filter(
            date_created__range=(sunday_of_current_week, end_of_week)
        ).values('cliente__sexo').annotate(
            quantidade_pedidos=Count('id'),
            faturamento=Sum('valor_do_pedido')
        )

        # Mapeie o valor do campo 'sexo' para 'Feminino' ou 'Masculino'
        for pedido in pedidos_por_cliente_e_sexo:
            pedido['cliente__sexo'] = 'Feminino' if pedido['cliente__sexo'] == 'F' else 'Masculino'

        # Adicione a soma total ao resultado final
        resultado_final = {
            'analizes': pedidos_por_loja,
            'vendas_por_hora': pedidos_por_hora,
            'total_forma_pagamento' : total_por_forma_pagamento,
            'melhores_clientes': melhores_clientes,
            'produtos_mais_vendidos': produtos_mais_vendidos,
            'valor_medio_lucro': valor_medio_lucro,
            'clientes_por_sexo': pedidos_por_cliente_e_sexo,
        }

        return Response(resultado_final, status=status.HTTP_200_OK)
    


# ANALIZE DO MES ATUAL 

    @action(detail=False, methods=['GET'])
    def pedidos_por_loja_no_mes_atual(self, request):
        # Obtenha a data de hoje
        today = datetime.now()

        # Defina o primeiro dia do mês
        first_day_of_month = today.replace(day=1)

        # Defina o último dia do mês às 23:59
        last_day_of_month = (first_day_of_month + timedelta(days=32)).replace(day=1) - timedelta(seconds=1)

        # Filtre os pedidos por loja e mês atual
        pedidos_por_loja = Pedido.objects.filter(
            date_created__range=(first_day_of_month, last_day_of_month)
        ).values('loja__nome').annotate(
            quantidade_pedidos=Count('id'),
            faturamento=Sum('valor_do_pedido'),
            ticket_medio=Avg('valor_do_pedido'),
            margem_lucro=ExpressionWrapper(
                (Sum(F('item_pedido__quantidade') * (F('item_pedido__produto__preco_de_venda') - F('item_pedido__produto__preco_de_compra'))) /
                 Sum(F('item_pedido__quantidade') * F('item_pedido__produto__preco_de_venda'))) * 100,
                output_field=fields.FloatField()
            )
        )

        # Identifique os 5 melhores clientes que compram mais
        melhores_clientes = Pedido.objects.filter(
            date_created__range=(first_day_of_month, last_day_of_month)
        ).values('cliente__nome').annotate(
            total_compras=Count('id'),
            total_gasto=Sum('valor_do_pedido')
        ).order_by('-total_gasto')[:5]

        # Agrupe os pedidos por hora
        pedidos_por_hora = Pedido.objects.filter(
            date_created__range=(first_day_of_month, last_day_of_month)
        ).annotate(
            hora=TruncHour('created'),
        ).values('hora').annotate(
            total_vendas=Count('id')
        )

        # Adicione o valor total por forma de pagamento
        total_por_forma_pagamento = RelacaoFormaPagamento.objects.filter(
            pagamentos__pedido__date_created__range=(first_day_of_month, last_day_of_month)
        ).values('forma_pagamento__descricao').annotate(
            valor_total=Sum('valor')
        )

        # Calcular os top 5 produtos mais vendidos por quantidade
        produtos_mais_vendidos = ItemPedido.objects.filter(
            pedido__date_created__range=(first_day_of_month, last_day_of_month)
        ).values('produto__nome', 'produto__tipo_produto').annotate(
            quantidade_vendida=Sum('quantidade')
        ).order_by('-quantidade_vendida')[:5]

        # Calcular o valor médio de lucro para cada produto
        valor_medio_lucro = Produto.objects.annotate(
            valor_medio_lucro=Avg(ExpressionWrapper((F('preco_de_venda') - F('preco_de_compra')) / F('preco_de_compra') * 100, output_field=fields.FloatField()))
        ).values('nome', 'valor_medio_lucro')

        # Filtre os pedidos por cliente, sexo e mês atual
        pedidos_por_cliente_e_sexo = Pedido.objects.filter(
            date_created__range=(first_day_of_month, last_day_of_month)
        ).values('cliente__sexo').annotate(
            quantidade_pedidos=Count('id'),
            faturamento=Sum('valor_do_pedido')
        )

        # Mapeie o valor do campo 'sexo' para 'Feminino' ou 'Masculino'
        for pedido in pedidos_por_cliente_e_sexo:
            pedido['cliente__sexo'] = 'Feminino' if pedido['cliente__sexo'] == 'F' else 'Masculino'

        # Adicione a soma total ao resultado final
        resultado_final = {
            'analizes': pedidos_por_loja,
            'vendas_por_hora': pedidos_por_hora,
            'total_forma_pagamento' : total_por_forma_pagamento,
            'melhores_clientes': melhores_clientes,
            'produtos_mais_vendidos': produtos_mais_vendidos,
            'valor_medio_lucro': valor_medio_lucro,
            'clientes_por_sexo': pedidos_por_cliente_e_sexo,
        }

        return Response(resultado_final, status=status.HTTP_200_OK)
    
class UltimoPedidoViewSet(viewsets.ModelViewSet):
    model = Pedido.objects.all()
    serializer_class = PedidoSerializer

    @action(detail=False, methods=['GET'])
    def ultimo_pedido(self, request):
        # Obtém o último pedido ordenado pela data de criação
        ultimo_pedido = Pedido.objects.latest('created')
        serializer = self.get_serializer(ultimo_pedido)
        return Response({'pedido': serializer.data})
    


####################### RELATORIOS #############################

# relatorio atualizado 
# class RelatorioViewSet(APIView):
#     @api_view(['GET'])
#     def pedidos_por_loja_na_data(request):
#         # Obtenha as datas de início e fim do intervalo a partir dos parâmetros da solicitação
#         start_date = request.query_params.get('start_date', None)
#         end_date = request.query_params.get('end_date', None)


#         # Verifica se start_date e end_date são strings válidas
#         if start_date is None or end_date is None:
#             return Response({'error': 'start_date and end_date are required'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             start_date = timezone.datetime.strptime(start_date, "%Y-%m-%d")
#             end_date = timezone.datetime.strptime(end_date, "%Y-%m-%d")
#         except ValueError as e:
#             return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

#         # Consulta inicial para obter a lista de lojas
#         lojas = Pedido.objects.filter(
#             date_created__range=(start_date, end_date),
#             status__in=['PG', 'PE']  # Filtrar apenas pedidos pagos ou pendentes
#         ).values('loja__nome').distinct()

#         # Inicializar pedidos_por_loja como uma lista vazia
#         pedidos_por_loja = []

#         for loja in lojas:
#             # Filtrar pedidos por loja e intervalo de datas e calcular o total em taxa
#             total_taxa = Pedido.objects.filter(
#                 date_created__range=(start_date, end_date),
#                 loja__nome=loja['loja__nome'],
#                 status__in=['PG',]
#             ).aggregate(total_taxa=Sum('taxa'))

#             if total_taxa['total_taxa'] is None:
#                 total_taxa['total_taxa'] = 0.0

#             pedidos_por_loja.append(
#                 {
#                     'loja__nome': loja['loja__nome'],
#                     'quantidade_pedidos': Pedido.objects.filter(
#                         date_created__range=(start_date, end_date),
#                         loja__nome=loja['loja__nome'],
#                         status__in=['PG', 'PE']
#                     ).aggregate(quantidade_pedidos=Count('id', distinct=True))['quantidade_pedidos'],
#                     # 'faturamento': Pedido.objects.filter(
#                     #     date_created__range=(start_date, end_date),
#                     #     loja__nome=loja['loja__nome'],
#                     #     status__in=['PG',]
#                     # ).aggregate(faturamento=Sum('valor_do_pedido'))['faturamento'],
#                     # atualizado para pegar de relacao forma de pagamento
#                     'faturamento': RelacaoFormaPagamento.objects.filter(
#                         pagamentos__pedido__date_created__range=(start_date, end_date),
#                         # pagamentos__pedido__loja__nome=loja['loja__nome'],
#                         pagamentos__pedido__status__in=['PG',]
#                     ).aggregate(faturamento=Sum('valor'))['faturamento'],

#                     'ticket_medio': Pedido.objects.filter(
#                         date_created__range=(start_date, end_date),
#                         loja__nome=loja['loja__nome'],
#                         status__in=['PG', 'PE']
#                     ).aggregate(ticket_medio=Avg('valor_do_pedido'))['ticket_medio'],
#                     'margem_lucro': Pedido.objects.filter(
#                         date_created__range=(start_date, end_date),
#                         loja__nome=loja['loja__nome'],
#                         status__in=['PG', 'PE']
#                     ).aggregate(
#                         margem_lucro=ExpressionWrapper(
#                             (Sum(F('item_pedido__quantidade') * (F('item_pedido__produto__preco_de_venda') - F('item_pedido__produto__preco_de_compra'))) /
#                             Sum(F('item_pedido__quantidade') * F('item_pedido__produto__preco_de_venda'))) * 100,
#                             output_field=fields.FloatField()
#                         )
#                     )['margem_lucro'],
#                     'total_taxa': total_taxa['total_taxa']
#                 }
#             )

#         pedidos_por_produto = ItemPedido.objects.filter(
#             pedido__date_created__range=(start_date, end_date),
#             pedido__status__in=['PG', 'PE']
#         ).values('produto__nome').annotate(
#             total_quantidade_vendida=Sum('quantidade'),
#             total_valor_venda=Sum(F('quantidade') * F('produto__preco_de_venda')),
#             total_custo=Sum(F('quantidade') * F('produto__preco_de_compra')),
#             total_lucro=ExpressionWrapper(
#                 Sum(F('quantidade') * (F('produto__preco_de_venda') - F('produto__preco_de_compra'))),
#                 output_field=fields.FloatField()
#             ),
#             margem_lucro=ExpressionWrapper(
#                 (Sum(F('quantidade') * (F('produto__preco_de_venda') - F('produto__preco_de_compra'))) /
#                 Sum(F('quantidade') * F('produto__preco_de_venda'))) * 100,
#                 output_field=fields.FloatField()
#             )
#         )

#         melhores_clientes = Pedido.objects.filter(
#             date_created__range=(start_date, end_date),
#             status__in=['PG', 'PE']
#         ).values('cliente__nome', 'proprietario__nome').annotate(
#             total_compras=Count('id'),
#             total_gasto=Sum('valor_do_pedido')
#         ).order_by('-total_gasto')[:5]

#         pedidos_por_hora = Pedido.objects.filter(
#             date_created__range=(start_date, end_date),
#             status__in=['PG', 'PE']
#         ).annotate(
#             hora=TruncHour('created'),
#         ).values('hora').annotate(
#             total_vendas=Count('id')
#         )

#         total_por_forma_pagamento = RelacaoFormaPagamento.objects.filter(
#             pagamentos__pedido__date_created__range=(start_date, end_date),
#             pagamentos__pedido__status__in=['PG',]
#         ).values('forma_pagamento__descricao').annotate(
#             valor_total=Sum('valor')
#         )

#         resultado_final = {
#             'analizes': pedidos_por_loja,
#             'vendas_por_hora': pedidos_por_hora,
#             'melhores_clientes': melhores_clientes,
#             'pedidos_por_produto': pedidos_por_produto,
#             'total_por_forma_pagamento': total_por_forma_pagamento
#         }

#         return Response(resultado_final, status=status.HTTP_200_OK)
class RelatorioViewSet(APIView):
    @api_view(['GET'])
    def pedidos_por_loja_na_data(request):
        # Obtenha as datas de início e fim do intervalo a partir dos parâmetros da solicitação
        start_date = request.query_params.get('start_date', None)
        end_date = request.query_params.get('end_date', None)

        # Verifica se start_date e end_date são strings válidas
        if start_date is None or end_date is None:
            return Response({'error': 'start_date and end_date are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            start_date = timezone.datetime.strptime(start_date, "%Y-%m-%d")
            end_date = timezone.datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        # Consulta única para obter os pedidos no intervalo de datas e com status 'PG' ou 'PE'
        pedidos_query = Pedido.objects.filter(
            date_created__range=(start_date, end_date),
            status__in=['PG']
        )

        # print(len(pedidos_query)) 281

        # pedidos_aggregates = pedidos_query.aggregate(
        #         quantidade_pedidos=Count('id', distinct=True),
        #         faturamento=Sum('valor_total_a_pagar'),
        #         ticket_medio=Avg('valor_total_a_pagar')
        # )
        
        # print(pedidos_aggregates)

        # Agrupamento de resultados
        pedidos_por_loja_resultado = []

        # Agrupamento de pedidos por loja
        for loja in pedidos_query.values('loja__nome').distinct():
            # Filtra os pedidos da loja atual
            pedidos_loja = pedidos_query.filter(loja__nome=loja['loja__nome'])

            # print(len(pedidos_loja.values())) 281

            # Agrega os valores de pedidos, faturamento e ticket médio
            pedidos_aggregates = pedidos_loja.aggregate(
                quantidade_pedidos=Count('id', distinct=True),
                faturamento=Sum('valor_total_a_pagar'),
                ticket_medio=Avg('valor_total_a_pagar')
            )

            # print(pedidos_aggregates) 281

            # Agrega o total de taxas
            total_taxa = pedidos_loja.aggregate(total_taxa=Sum('taxa'))['total_taxa'] or 0.0
            

            # print(total_taxa)
            # Adiciona os dados agregados ao resultado
            pedidos_por_loja_resultado.append({
                'loja__nome': loja['loja__nome'],
                'quantidade_pedidos': pedidos_query.filter(
                    loja__nome=loja['loja__nome']
                ).aggregate(quantidade_pedidos=Count('id', distinct=True))['quantidade_pedidos'],
                'faturamento': pedidos_aggregates['faturamento'],
                'ticket_medio': pedidos_aggregates['ticket_medio'],
                'margem_lucro': pedidos_loja.aggregate(
                    margem_lucro=ExpressionWrapper(
                        (Sum(F('item_pedido__quantidade') * (F('item_pedido__produto__preco_de_venda') - F('item_pedido__produto__preco_de_compra'))) / 
                        Sum(F('item_pedido__quantidade') * F('item_pedido__produto__preco_de_venda'))) * 100,
                        output_field=fields.FloatField()
                    )
                )['margem_lucro'],
                'total_taxa': total_taxa
            })

        # Resto do código para os dados agregados de produto, cliente e forma de pagamento permanece igual
        pedidos_por_produto = ItemPedido.objects.filter(
            pedido__in=pedidos_query
        ).values('produto__nome').annotate(
            total_quantidade_vendida=Sum('quantidade'),
            total_valor_venda=Sum(F('quantidade') * F('produto__preco_de_venda')),
            total_custo=Sum(F('quantidade') * F('produto__preco_de_compra')),
            total_lucro=ExpressionWrapper(
                Sum(F('quantidade') * (F('produto__preco_de_venda') - F('produto__preco_de_compra'))),
                output_field=fields.FloatField()
            ),
            margem_lucro=ExpressionWrapper(
                (Sum(F('quantidade') * (F('produto__preco_de_venda') - F('produto__preco_de_compra'))) / 
                Sum(F('quantidade') * F('produto__preco_de_venda'))) * 100,
                output_field=fields.FloatField()
            )
        ).order_by('produto__nome')

        melhores_clientes = pedidos_query.values('cliente__nome', 'proprietario__nome').annotate(
            total_compras=Count('id'),
            total_gasto=Sum('valor_do_pedido')
        ).order_by('-total_gasto')[:5]

        pedidos_por_hora = pedidos_query.annotate(
            hora=TruncDate('date_created'),  # Usando TruncDate para campos DateField
        ).values('hora').annotate(
            total_vendas=Count('id')
        )

        # total_por_forma_pagamento = RelacaoFormaPagamento.objects.filter(
        #     pagamentos__pedido__in=pedidos_query,
        #     pagamentos__pedido__status__in=['PG',]
        # ).values('forma_pagamento__descricao').annotate(
        #     valor_total=Sum('valor')
        # )
        # Regex para verificar se a descrição da forma de pagamento contém "dinheiro"
        DINHEIRO_REGEX = re.compile(r'\bdinheiro\b', re.IGNORECASE)

        # Consulta para obter o valor total por forma de pagamento
        total_por_forma_pagamento = RelacaoFormaPagamento.objects.filter(
            pagamentos__pedido__in=pedidos_query,
            pagamentos__pedido__status__in=['PG']
        ).values('forma_pagamento__descricao').annotate(
            valor_total=Sum('valor')
        )

        # Subtração do troco se a forma de pagamento for "dinheiro"
        for forma_pagamento in total_por_forma_pagamento:
            descricao = forma_pagamento['forma_pagamento__descricao']
            
            # Verifica se a forma de pagamento é "dinheiro"
            if DINHEIRO_REGEX.search(descricao):
                # Calculando o troco para pedidos com a forma de pagamento "dinheiro"
                troco = pedidos_query.filter(
                    pagamentos__forma_pagamento__descricao__icontains=descricao,  # Corrigido para verificar pagamentos em dinheiro
                    status='PG'  # Considerando apenas pedidos pagos
                ).aggregate(total_troco=Sum('troco'))['total_troco'] or Decimal('0.0')

                # Subtraímos o troco do valor total
                forma_pagamento['valor_total'] -= troco


        resultado_final = {
            'analizes': pedidos_por_loja_resultado,
            'vendas_por_hora': pedidos_por_hora,
            'melhores_clientes': melhores_clientes,
            'pedidos_por_produto': pedidos_por_produto,
            'total_por_forma_pagamento': total_por_forma_pagamento
        }

        return Response(resultado_final, status=status.HTTP_200_OK)





class GarconViewSet(viewsets.ModelViewSet):
    queryset = Garcon.objects.all()
    serializer_class = GarconSerializer

    @action(detail=False, methods=['POST'])
    def search_garcon(self, request):
        email = request.data.get('email', '')
        loja_id = request.data.get('loja', '')

        if not email:
            return Response({"error": True, "message": "O campo 'E-mail' é obrigatório."}, status=400)

        try:
            garcons = self.queryset.filter(email__icontains=email, loja_id=loja_id)
            serializer = self.serializer_class(garcons, many=True)
            return Response({"error": False, "garcons": serializer.data})
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['PUT'])
    def update_garcon(self, request, pk=None):
        try:
            garcon = self.get_object()
            serializer = self.serializer_class(garcon, data=request.data['garcon'], partial=True)

            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Garcon.DoesNotExist:
            return Response({"error": True, "message": "Garçom não encontrado."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def create(self, request, *args, **kwargs):
        garcon_data = request.data.get('garcon', {})
        garcon_serializer = GarconSerializer(data=garcon_data)

        if not garcon_serializer.is_valid():
            return Response({"error": True, "message": garcon_serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Salvar o garçom no banco de dados
            garcon_serializer.save()

            # Retorna uma resposta com o garçom criado e um código 201 CREATED
            return Response({"error": False, "message": "Garçom criado com sucesso!", "garcon": garcon_serializer.data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
# RETORNA OS GARCONS DE UM RESTAURANTE       
class GarconLojaAPIView(APIView):
    serializer_class = GarconSerializer

    def get_queryset(self):
        loja_id = self.kwargs['loja_id']
        return Garcon.objects.filter(loja_id=loja_id)

    def get(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.serializer_class(queryset, many=True)
        return Response({"error": False, "garcons": serializer.data})

class ProprietarioViewSet(viewsets.ModelViewSet):
    queryset =  Proprietario.objects.all()
    serializer_class = ProprietarioSerializer

    # FILTRA UM PROPRIETARIO PELO SEU EMAIL
    @action(detail=False, methods=['POST'])
    def search_proprietario(self, request):
        nome = request.data.get('nome', '')
        loja_id = request.data.get('loja', '')

        if not nome:
            return Response({"error": True, "message": "O campo 'Nome' é obrigatório."}, status=status.HTTP_404_NOT_FOUND)

        try:
            produtos = self.queryset.filter(nome__icontains=nome, loja_id=loja_id)
            serializer = self.serializer_class(produtos, many=True)
            return Response({"error": False, "proprietarios": serializer.data})
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    # ATUALIZA UM PROPRIETARIO
    @action(detail=True, methods=['PUT'])
    def update_proprietario(self, request, pk=None):
        try:
            proprietario = self.get_object()
            serializer = self.serializer_class(proprietario, data=request.data['proprietario'], partial=True)

            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Proprietario.DoesNotExist:
            return Response({"error": True, "message": "Proprietario não encontrado."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    # CRIA UM OBJETO PROPRIETARIO
    def create(self, request, *args, **kwargs):
        proprietario_data = request.data.get('proprietario', {})
        proprietario_serializer = ProprietarioSerializer(data=proprietario_data)

        if not proprietario_serializer.is_valid():
            return Response({"error": True, "message": proprietario_serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Salvar o produto no banco de dados
            proprietario_serializer.save()

            # Retorna uma resposta com o produto criado e um código 201 CREATED
            return Response({"error": False, "message": "Proprietário criado com sucesso!", "proprietario": proprietario_serializer.data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    # Seta o status do proprietario paar Inativo
    @action(detail=True, methods=['POST'])
    def excluir_proprietario(self, request, pk=None):
        try:
            proprietario = self.get_object()
            proprietario.status = 'I'  # Atualizar o status para 'E' (Excluído)
            proprietario.save()
            serializer = self.serializer_class(proprietario)
            return Response({"error": False, "message": "Proprietario excluído com sucesso!", "proprietario": serializer.data})
        except Proprietario.DoesNotExist:
            return Response({"error": True, "message": "Proprietario não encontrado."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
# RETORNA TODOS OS PROPRIETARIOS DE UM RESTAURANTE
class ProprietarioLojaAPIView(APIView):
    serializer_class = ProprietarioSerializer

    def get_queryset(self):
        loja_id = self.kwargs['loja_id']
        return Proprietario.objects.filter(loja_id=loja_id)

    def get(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.serializer_class(queryset, many=True)
        return Response({ "error": False, "proprietarios": serializer.data})
    

# VIEW DE PAGAMENTO DE VARIOS PEDIDOS

class PagamentoMultiPedidoView(APIView):
    def post(self, request, *args, **kwargs):
        # Lista de IDs de pedidos que serão pagos
        pedidos_ids = request.data.get('pedidos_ids', [])

        # Verifica se há pedidos para processar
        if not pedidos_ids:
            return Response({"error": "Nenhum pedido fornecido para pagamento"}, status=status.HTTP_400_BAD_REQUEST)

        # Recupera os pedidos a partir dos IDs fornecidos
        pedidos = Pedido.objects.filter(id__in=pedidos_ids)
        
        # Verificar se há um caixa aberto para o operador
        caixa_aberto = AberturaFechamentoCaixa.objects.filter(status='A').first()

        # Se não houver caixa aberto, lançar uma exceção 404
        if not caixa_aberto:
            raise Http404("Não há caixa aberto no momento.")
        

       # Cria um novo pagamento para os pedidos
        pagamento_pedido = PagamentoPedido.objects.create(
            operador_id=request.data.get('operador_id'),
            valor_total_do_pedidos=sum(pedido.valor_total_a_pagar for pedido in pedidos),
            caixa=caixa_aberto,
            loja_id=request.data.get('loja_id'),
        )


        # Adiciona relações de forma de pagamento para cada pedido
        # Adiciona relações de forma de pagamento para cada pedido
        # Adiciona relações de forma de pagamento para cada pedido
        for pedido in pedidos:
            forma_pagamento = FormaPagamento.objects.get(pk=request.data.get('forma_pagamento'))
            RelacaoFormaPagamento.objects.create(
                forma_pagamento=forma_pagamento,
                pagamentos=pagamento_pedido,
                valor=pedido.valor_total_a_pagar,
            )

            # Adiciona a relação entre RelacaoFormaPagamento e Pedido
            # relacao_forma_pagamento.pedido.add(pedido)

        # Retorna a resposta do pagamento criado
        serializer = PagamentoPedidoSerializer(pagamento_pedido)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
## adicionar mais itens no pedido 
@api_view(['POST'])
def adicionar_item_pedido(request, pedido_id):
    try:
        pedido = Pedido.objects.get(id=pedido_id)
    except Pedido.DoesNotExist:
        return Response({"message": f"Pedido com ID {pedido_id} não encontrado."}, status=status.HTTP_404_NOT_FOUND)
    
    pedido_data = request.data
    for produto_data in pedido_data:
        produto_id = produto_data["produto"]
        quantidade = produto_data["quantidade"]

        try:
            produto = Produto.objects.get(pk=produto_id)

            if int(produto.estoque) < Decimal(quantidade):
                return Response({"message": f"Produto {produto.nome} possui apenas {produto.estoque} unidades em estoque."}, status=status.HTTP_400_BAD_REQUEST)

            if produto.tipo_produto != 'AG':
                produto.estoque -= Decimal(quantidade)
                produto.save()

        except Produto.DoesNotExist:
            return Response({"message": f"Produto com ID {produto_id} não encontrado no estoque."}, status=status.HTTP_400_BAD_REQUEST)
    
    if request.method == 'POST':
        data = request.data
        many = isinstance(data, list)
    
        serializer = ItemPedidoSerializer(data=data, many=many)
        if serializer.is_valid():
            serializer.save(pedido=pedido)
            pedido.atualizar_valores_do_pedido()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Cancela pedido e atualiza o estoque
@api_view(['POST'])
def cancelar_pedido(request):
    if request.method == 'POST':
        try:
            data = request.data
            pedido_id = data.get('pedido_id')

            if not pedido_id:
                return Response({"error": "O campo pedido_id é obrigatório."}, status=status.HTTP_400_BAD_REQUEST)

            with transaction.atomic():
                # Pega todos os itens do pedido
                itens_do_pedido = ItemPedido.objects.filter(pedido=pedido_id)

                if not itens_do_pedido.exists():
                    return Response({"error": "Nenhum item encontrado para este pedido."}, status=status.HTTP_404_NOT_FOUND)

                for item in itens_do_pedido:
                    produto = item.produto
                    quantidade = item.quantidade

                    if produto.tipo_produto != 'AG':
                        produto.estoque += quantidade
                        produto.save()

                # Atualiza o status do pedido
                pedido = Pedido.objects.get(id=pedido_id)
                pedido.status = "CA"
                pedido.save()

            return Response({"message": "Pedido cancelado com sucesso"}, status=status.HTTP_200_OK)

        except Pedido.DoesNotExist:
            return Response({"error": "Pedido não encontrado"}, status=status.HTTP_404_NOT_FOUND)

        except Produto.DoesNotExist:
            return Response({"message": "Produto não encontrado no estoque."}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    else:
        return Response({"error": "Método não permitido"}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

@api_view(['POST'])
def imprimir_cupom_de_comferencia(request): 

    vid = 0x1FC9  # Substitua pelo VID real da sua impressora
    pid = 0x2016  # Substitua pelo PID real da sua impressora
    in_ep = 0x82   # Ponto de extremidade de entrada
    out_ep = 0x01  # Ponto de extremidade de saída

    verificar_impressora_conectada(vid, pid)

    # Criar o objeto da impressora
    p = Usb(vid, pid, in_ep=in_ep, out_ep=out_ep)

    try:
        pedido_id = request.data.get('pedido_id')

        # implementar a lógica para obter os dados do pedido com base no pedido_id
        pedido = Pedido.objects.get(id=pedido_id)
        
        largura_total = 32

        caixa = pedido.caixa.id

        operador = pedido.operador.nome if pedido.operador else ""

        garcon = pedido.garcon.nome if pedido.garcon else ""

        cliente_nome = pedido.cliente.nome if pedido.cliente else (pedido.proprietario.nome if pedido.proprietario else "")

        loja_nome = pedido.loja.nome if pedido.loja else "CATAMARA SNACK BAR LTDA"
        loja_contato = pedido.loja.numero_telefone if pedido.loja else "(85) 999949639"

        mesa_numero = pedido.mesa.numero if pedido.mesa else ""
        apto_numero = pedido.apartamento.numero if pedido.apartamento else ""

        
        # MESA - DATA ATUAL
        tetxo_mesa = f"MESA: {mesa_numero}"

        # numero_caixa = mesa_numero
        
        data_atual = datetime.now().strftime('%d/%m/%Y %H:%M')

        espacos_texto_mesa_e_numero_mesa = largura_total - len(tetxo_mesa) - len(data_atual)



        # APTO - ABAERTURA: DATA DO PEDIDO
        texto_apto = f"APTO: {apto_numero}"

        texto_abertura = f"ABERTURA: {pedido.date_created}"

        # print(len(texto_abertura))

        espacos_texto_apto_e_texto_abertura = largura_total - len(texto_apto) - len(texto_abertura)


        #subtotal
        texto_subtotal = "SUBTOTAL:"

        valor_subtotal_formatado = f"{pedido.valor_do_pedido:.2f}"

        espacos_entre_subtotal_e_subtotal_formatado = largura_total - len(texto_subtotal) - len(valor_subtotal_formatado)

        # Total
        texto_total = "TOTAL:"

        # Valor do pedido formatado com duas casas decimais
        valor_pedido_formatado = f"{pedido.valor_total_a_pagar:.2f}"

        # Calcule a quantidade de espaços para garantir a formatação correta
        espacos_entre_total_e_valor = largura_total - len(texto_total) - len(valor_pedido_formatado)
        
        # Taxa
        texto_taxa = "TAXA DE SERVIÇO:"

        valor_taxa_formatado = f"{pedido.taxa:.2f}"

        espacos_entre_taxa_e_valor_taxa = largura_total - len(texto_taxa) - len(valor_taxa_formatado)

        # Taxa
        texto_desconto = "DESCONTO:"

        valor_desconto_formatado = f"{pedido.taxa:.2f}"

        espacos_entre_desconto_e_valor_desconto = largura_total - len(texto_desconto) - len(valor_desconto_formatado)


        #CAIXA E OPERADOR
        texto_caixa = f"CAIXA:{caixa}"

        texto_operador = f"OPERADOR:{operador.upper()}"

        espacos_texto_caixa_e_texto_operador = largura_total - len(texto_caixa) - len(texto_operador)



        # PRINT DE TESTE DE IMPRESSAO
        # print(f"Impressão do cupom para o pedido {pedido_id} - Caixa: {caixa}, Operador: {operador}")

        # print(f"{loja_nome}")
        # print(f"TEL {loaj_contato}")
        # print("-------------------------")
        # print("CUPOM DE CONFERENCIA")
        # print("-------------------------")


        # print(f"MESA: {mesa_numero}                   {data_atual}")
       
        # print(f"APTO: {apto_numero}       {pedido.created.strftime('%d/%m/%Y %H:%M')}")
       

        # print(f"CLIENTE: {cliente_nome}")
        # if pedido.garcon:
        #     print(f"GARCON: {garcon}")

        # print("---------------------------------")

        # print("ITEM  PRODUTO    QTD VL UN TOTAL")

        # numero_item = 1
        # for item_pedido in pedido.item_pedido.all():
            
        #     produto_quantidade = item_pedido.produto.preco_de_venda * item_pedido.quantidade

        #     numero_item_formatado = f"{numero_item:04}"

         
        #     # p.text(f"{produto_nome}{espacos_entre_preco_de_venda_x_qtd_e_produto_nome * ' '}{preco_de_venda_x_qtd}\n")
        #     print(f"{numero_item_formatado}  {item_pedido.produto.nome}\n")
        
        #     print(f"{item_pedido.quantidade:.0f}UN x {item_pedido.produto.preco_de_venda} {produto_quantidade:.2f}\n")

        # print(f"SUBTOTAL: {pedido.valor_do_pedido}")
        # if pedido.taxa:
        #     print(f"TAXA DE SERVICO: {pedido.taxa}")
        # print(f"TOTAL: {pedido.valor_total_a_pagar}")
        

        ######################## CUPOM DE CONFERENCIA ######################################
        
        # Definir estilo para o cabeçalho
        p.set(align='center', font='a', double_width="normal", double_height="5h")
        p.text(f"{loja_nome} \n")
        p.text("\n")

        p.set(align='center', font='b', double_width="0x")
        p.text(f"TEL: {loja_contato} \n") # textln imprimi e quebra a linha
        p.text("--------------------------------\n")
        p.text("CUPOM DE CONFERENCIA \n")
        p.text("--------------------------------\n")


        # p.text(f"Data/hora: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n") 
        # MESA: 803              22/04/2024 08:30
        p.set(align='left', font='b', double_width="normal")
        p.text(f"{tetxo_mesa}{espacos_texto_mesa_e_numero_mesa * ' '}{data_atual}\n")


        # APTO: 803    ABERTURA: 22/04/2024 08:30
        p.text(f"{texto_apto}{espacos_texto_apto_e_texto_abertura * ' '}{texto_abertura}\n")


        # GARCON: EDCHARLES     
        p.text(f"CLIENTE:{cliente_nome.upper()}\n")
        # CLIENTE: JOAO VITOR 
        p.text(f"GARÇON:{garcon.upper()}\n")

        p.text("--------------------------------\n")

        # ---------------------------------------------------------------#
        p.text(f"ITEM  PRODUTO    QTD VL UN TOTAL")
        # Lista de produtos
        # print("Produtos")
        numero_item = 0
        for item_pedido in pedido.item_pedido.all():
            
            produto_quantidade = item_pedido.produto.preco_de_venda * item_pedido.quantidade

            numero_item = numero_item + 1

            numero_item_formatado = f"{numero_item:04}"

            p.set(align='left', font='b', double_width="normal")
            # p.text(f"{produto_nome}{espacos_entre_preco_de_venda_x_qtd_e_produto_nome * ' '}{preco_de_venda_x_qtd}\n")
            p.text(f"{numero_item_formatado}  {item_pedido.produto.nome}\n")
            
            p.set(align='right', font='b', double_width="normal")
            p.text(f"{item_pedido.quantidade:.0f}UN x {item_pedido.produto.preco_de_venda} {produto_quantidade:.2f}\n")

        # SUBTOTAL TAXA E TOTAL
        p.text("--------------------------------\n")

        #subtotal
        p.text(f"{texto_subtotal}{espacos_entre_subtotal_e_subtotal_formatado * ' '}{valor_subtotal_formatado}\n")

        # desconto
        if pedido.desconto:
            p.text(f"{texto_desconto}{espacos_entre_desconto_e_valor_desconto * ' '}{valor_desconto_formatado}%\n")
        #taxa
        if pedido.taxa:
            p.text(f"{texto_taxa}{espacos_entre_taxa_e_valor_taxa * ' '}{valor_taxa_formatado}\n")


        # total
        p.text(f"{texto_total}{espacos_entre_total_e_valor * ' '}{valor_pedido_formatado}\n")

        # Rodapé
        p.text("--------------------------------\n")
        # p.text(f"Operador: {pedido.operador.nome:<15} \n")

        p.set(align='left', font='b', double_width="normal")
        p.text(f"{texto_caixa}{espacos_texto_caixa_e_texto_operador * ' '}{texto_operador}\n")

        p.cut()
        
        
        # Retorne uma resposta adequada, por exemplo, um JSON indicando que a impressão foi realizada com sucesso
        return Response({"message": "Cupom de conferência impresso com sucesso"}, status.HTTP_200_OK)

    except Pedido.DoesNotExist:
        # Se o pedido não for encontrado, retorne uma resposta indicando o erro
        return Response({"error": "Pedido não encontrado"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        # Se ocorrer algum erro inesperado, retorne uma resposta com uma mensagem de erro genérica
        return Response({"error": f"Erro ao imprimir o cupom de conferência: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def imprimir_comanda_cozinha(request): 

    vid = 0x1FC9  # Substitua pelo VID real da sua impressora
    pid = 0x2016  # Substitua pelo PID real da sua impressora
    in_ep = 0x82   # Ponto de extremidade de entrada
    out_ep = 0x01  # Ponto de extremidade de saída

    # verificar_impressora_conectada(vid, pid)

    # Criar o objeto da impressora
    p = Usb(vid, pid, in_ep=in_ep, out_ep=out_ep)

    try:
        pedido_id = request.data.get('pedido_id')

        # implementar a lógica para obter os dados do pedido com base no pedido_id
        pedido = Pedido.objects.get(id=pedido_id)
        
        largura_total = 32

        caixa = pedido.caixa.id

        operador = pedido.operador.nome if pedido.operador else ""

        garcon = pedido.garcon.nome if pedido.garcon else ""

        cliente_nome = pedido.cliente.nome if pedido.cliente else (pedido.proprietario.nome if pedido.proprietario else "")

        loja_nome = pedido.loja.nome if pedido.loja else "CATAMARA SNACK BAR LTDA"
        loja_contato = pedido.loja.numero_telefone if pedido.loja else "(85) 999949639"

        mesa_numero = pedido.mesa.numero if pedido.mesa else ""
        apto_numero = pedido.apartamento.numero if pedido.apartamento else ""

        
        # MESA - DATA ATUAL
        tetxo_mesa = f"MESA: {mesa_numero}"

        # numero_caixa = mesa_numero
        
        data_atual = datetime.now().strftime('%d/%m/%Y %H:%M')

        espacos_texto_mesa_e_numero_mesa = largura_total - len(tetxo_mesa) - len(data_atual)



        # APTO - ABAERTURA: DATA DO PEDIDO
        texto_apto = f"APTO: {apto_numero}"

        texto_abertura = f"ABERTURA: {pedido.date_created}"

        # print(len(texto_abertura))

        espacos_texto_apto_e_texto_abertura = largura_total - len(texto_apto) - len(texto_abertura)


        #subtotal
        texto_subtotal = "SUBTOTAL:"

        valor_subtotal_formatado = f"{pedido.valor_do_pedido:.2f}"

        espacos_entre_subtotal_e_subtotal_formatado = largura_total - len(texto_subtotal) - len(valor_subtotal_formatado)

        # Total
        texto_total = "TOTAL:"

        # Valor do pedido formatado com duas casas decimais
        valor_pedido_formatado = f"{pedido.valor_total_a_pagar:.2f}"

        # Calcule a quantidade de espaços para garantir a formatação correta
        espacos_entre_total_e_valor = largura_total - len(texto_total) - len(valor_pedido_formatado)
        
        # Taxa
        texto_taxa = "TAXA DE SERVIÇO:"

        valor_taxa_formatado = f"{pedido.taxa:.2f}"

        espacos_entre_taxa_e_valor_taxa = largura_total - len(texto_taxa) - len(valor_taxa_formatado)


        #CAIXA E OPERADOR
        texto_caixa = f"CAIXA:{caixa}"

        texto_operador = f"OPERADOR:{operador.upper()}"

        espacos_texto_caixa_e_texto_operador = largura_total - len(texto_caixa) - len(texto_operador)



        # PRINT DE TESTE DE IMPRESSAO
        print(f"Impressão do cupom para o pedido {pedido_id} - Caixa: {caixa}, Operador: {operador}")

        print(f"{loja_nome}")
        print(f"TEL {loja_contato}")
        print("-------------------------")
        print("COMANDA COZINHA")
        print("-------------------------")


        print(f"MESA: {mesa_numero}                   {data_atual}")
       
        print(f"APTO: {apto_numero}       {pedido.created.strftime('%d/%m/%Y %H:%M')}")
       

        print(f"CLIENTE: {cliente_nome}")
        if pedido.garcon:
            print(f"GARCON: {garcon}")

        # print("---------------------------------")

        # print("ITEM  PRODUTO    QTD VL UN TOTAL")

        # numero_item = 1
        # for item_pedido in pedido.item_pedido.all():
            
        #     produto_quantidade = item_pedido.produto.preco_de_venda * item_pedido.quantidade

        #     numero_item_formatado = f"{numero_item:04}"

         
        #     # p.text(f"{produto_nome}{espacos_entre_preco_de_venda_x_qtd_e_produto_nome * ' '}{preco_de_venda_x_qtd}\n")
        #     print(f"{numero_item_formatado}  {item_pedido.produto.nome}\n")
        
        #     print(f"{item_pedido.quantidade:.0f}UN x {item_pedido.produto.preco_de_venda} {produto_quantidade:.2f}\n")

        # print(f"SUBTOTAL: {pedido.valor_do_pedido}")
        # if pedido.taxa:
        #     print(f"TAXA DE SERVICO: {pedido.taxa}")
        # print(f"TOTAL: {pedido.valor_total_a_pagar}")
        

        ######################## CUPOM DE CONFERENCIA ######################################
        
        # Definir estilo para o cabeçalho
        p.set(align='center', font='a', double_width="normal", double_height="5h")
        p.text(f"{loja_nome} \n")
        p.text("\n")

        p.set(align='center', font='b', double_width="0x")
        p.text(f"TEL: {loja_contato} \n") # textln imprimi e quebra a linha
        p.text("--------------------------------\n")
        p.text("COMANDA COZINHA \n")
        p.text("--------------------------------\n")


        # p.text(f"Data/hora: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n") 
        # MESA: 803              22/04/2024 08:30
        p.set(align='left', font='b', double_width="normal")
        p.text(f"{tetxo_mesa}{espacos_texto_mesa_e_numero_mesa * ' '}{data_atual}\n")


        # APTO: 803    ABERTURA: 22/04/2024 08:30
        p.text(f"{texto_apto}{espacos_texto_apto_e_texto_abertura * ' '}{texto_abertura}\n")


        # GARCON: EDCHARLES     
        p.text(f"CLIENTE:{cliente_nome.upper()}\n")
        # CLIENTE: JOAO VITOR 
        p.text(f"GARÇON:{garcon.upper()}\n")

        p.text("--------------------------------\n")

        # ---------------------------------------------------------------#
        p.text(f"ITEM  PRODUTO    QTD VL UN TOTAL")
        # Lista de produtos
        # print("Produtos")
        numero_item = 0
        for item_pedido in pedido.item_pedido.all():
            
            produto_quantidade = item_pedido.produto.preco_de_venda * item_pedido.quantidade

            numero_item = numero_item + 1

            numero_item_formatado = f"{numero_item:04}"

            p.set(align='left', font='b', double_width="normal")
            # p.text(f"{produto_nome}{espacos_entre_preco_de_venda_x_qtd_e_produto_nome * ' '}{preco_de_venda_x_qtd}\n")
            p.text(f"{numero_item_formatado}  {item_pedido.produto.nome}\n")
            
            p.set(align='right', font='b', double_width="normal")
            p.text(f"{item_pedido.quantidade:.0f}UN x {item_pedido.produto.preco_de_venda} {produto_quantidade:.2f}\n")

        # SUBTOTAL TAXA E TOTAL
        p.text("--------------------------------\n")

        #subtotal
        p.text(f"{texto_subtotal}{espacos_entre_subtotal_e_subtotal_formatado * ' '}{valor_subtotal_formatado}\n")

        #taxa
        if pedido.taxa:
            p.text(f"{texto_taxa}{espacos_entre_taxa_e_valor_taxa * ' '}{valor_taxa_formatado}\n")

        # total
        p.text(f"{texto_total}{espacos_entre_total_e_valor * ' '}{valor_pedido_formatado}\n")

        # Rodapé
        p.text("--------------------------------\n")
        # p.text(f"Operador: {pedido.operador.nome:<15} \n")

        p.set(align='left', font='b', double_width="normal")
        p.text(f"{texto_caixa}{espacos_texto_caixa_e_texto_operador * ' '}{texto_operador}\n")
        
        p.cut()  
        # Retorne uma resposta adequada, por exemplo, um JSON indicando que a impressão foi realizada com sucesso
        return Response({"message": "Comanda impressa com sucesso"}, status.HTTP_200_OK)

    except Pedido.DoesNotExist:
        # Se o pedido não for encontrado, retorne uma resposta indicando o erro
        return Response({"error": "Pedido não encontrado"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        # Se ocorrer algum erro inesperado, retorne uma resposta com uma mensagem de erro genérica
        return Response({"error": f"Erro ao imprimir comanda da cozinha: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




@api_view(['POST'])
def imprimir_comprovante_sangria(request): 

    vid = 0x1FC9  # Substitua pelo VID real da sua impressora
    pid = 0x2016  # Substitua pelo PID real da sua impressora
    in_ep = 0x82   # Ponto de extremidade de entrada
    out_ep = 0x01  # Ponto de extremidade de saída

    # verificar_impressora_conectada(vid, pid)

    # Criar o objeto da impressora
    p = Usb(vid, pid, in_ep=in_ep, out_ep=out_ep)

    try:
        sangria_id = request.data.get('sangria_id')

        # implementar a lógica para obter os dados do pedido com base no pedido_id
        sangria = SangriaDeCaixa.objects.get(id=sangria_id)

        # print(sangria.valor)
        
        largura_total = 32

        caixa = sangria.caixa.id

        operador = sangria.operador.nome if sangria.operador else ""


        loja_nome = sangria.loja.nome if sangria.loja else "CATAMARA SNACK BAR LTDA"

        # numero_caixa = mesa_numero
        
        data_atual = datetime.now().strftime('%d/%m/%Y %H:%M')


        valor = sangria.valor


        descricao = sangria.descricao

        texto_descricao = "DESC.:"

        texto_descricao_formatado = f"{descricao}"
        
        espacos_entre_descricao = largura_total - len(texto_descricao) - len(texto_descricao_formatado)

        # motivo -----------------------------------

        motivo = sangria.motivo

        if motivo == "R":
            motivo_nome = "Retirada"
        else:
            motivo_nome = "Despesa"
         

        texto_motivo = "MOTIVO.:"

        texto_motivo_formatado = f"{motivo_nome}"
        
        espacos_entre_motivo = largura_total - len(texto_motivo) - len(texto_motivo_formatado)


        # Valor ------------------------------------
        texto_total = "VALOR.:"

        # Valor do sangria formatado com duas casas decimais
        valor_pedido_formatado = f"{valor:.2f}"

        # Calcule a quantidade de espaços para garantir a formatação correta
        espacos_entre_total_e_valor = largura_total - len(texto_total) - len(valor_pedido_formatado)
        
        

        #CAIXA E OPERADOR
        texto_caixa = f"CAIXA:{caixa}"

        texto_operador = f"OPERADOR:{operador.upper()}"

        espacos_texto_caixa_e_texto_operador = largura_total - len(texto_caixa) - len(texto_operador)


        #loja 
        #comprovante de sangria
        #

        ######################## CUPOM DE CONFERENCIA ######################################
        
        # Definir estilo para o cabeçalho
        p.set(align='center', font='a', double_width="normal", double_height="5h")
        p.text(f"{loja_nome} \n")
        p.text("\n")

        p.set(align='center', font='b', double_width="normal")
        p.text("--------------------------------\n")
        p.text("COMPROVANTE SANGRIA \n")
        p.text(f"{data_atual} \n")
        p.text("--------------------------------\n")

        # Motivo
        p.set(align='left', font='b', double_width="normal")
        p.text(f"{texto_motivo}{espacos_entre_motivo * ' '}{texto_motivo_formatado}\n")


        # Descricao
        p.text(f"{texto_descricao}{espacos_entre_descricao * ' '}{texto_descricao_formatado}\n")

        p.text("--------------------------------\n")

        # valor
        p.text(f"{texto_total}{espacos_entre_total_e_valor * ' '}{valor_pedido_formatado}\n")

        # Rodapé
        p.text("--------------------------------\n")
        
        p.set(align='left', font='b', double_width="normal")
        p.text(f"{texto_caixa}{espacos_texto_caixa_e_texto_operador * ' '}{texto_operador}\n")

        p.text('ASSINATURA.: \n')


        p.text("--------------------------------\n")
        p.set(align='center', font='b', double_width="normal")
        p.text('AVISO: Esse comprovante será lançado como dinheiro no fechamento de caixa!')
        
        p.cut()  
        # Retorne uma resposta adequada, por exemplo, um JSON indicando que a impressão foi realizada com sucesso
        return Response({"message": "Comprovante sngria impresso com sucesso"}, status.HTTP_200_OK)

    except SangriaDeCaixa.DoesNotExist:
        # Se o sangria não for encontrado, retorne uma resposta indicando o erro
        return Response({"error": "Sangria não encontrado"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        # Se ocorrer algum erro inesperado, retorne uma resposta com uma mensagem de erro genérica
        return Response({"error": f"Erro ao comprovante sngria: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)