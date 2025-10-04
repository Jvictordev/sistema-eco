from rest_framework import viewsets
from .models import Categoria, Produto, Estoque, EstoqueItens
from .serializers import CategoriaSerializer, ProdutoSerializer, EstoqueSerializer, EstoqueItensSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from rest_framework import generics

# LISTA E FILTRA CATEGORIA
class CategoriaVieSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer

    @action(detail=False, methods=['POST'])
    def search_categoria(self, request):
        nome = request.data.get('nome', '')
        restaurante_id = request.data.get('restaurante', '')

        if not nome:
            return Response({"error": True, "message": "O campo 'nome' é obrigatório."}, status=400)

        try:
            categorias = self.queryset.filter(nome__icontains=nome, restaurante_id=restaurante_id)
            serializer = self.serializer_class(categorias, many=True)
            return Response({"error": False, "categorias": serializer.data})
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)

# FILTRA CATEGORIAS POR RESTAURANTES 
class CategoriasLojaAPIView(APIView):
    serializer_class = CategoriaSerializer

    def get_queryset(self):
        loja_id = self.kwargs['loja_id']
        return Categoria.objects.filter(loja_id=loja_id)

    def get(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.serializer_class(queryset, many=True)
        return Response({"error": False, "categorias": serializer.data})
    
# PRODUTO 
class ProdutoViewSet(viewsets.ModelViewSet):
    queryset = Produto.objects.all()
    serializer_class = ProdutoSerializer

    # FILTRA PRODUTO
    @action(detail=False, methods=['POST'])
    def search_produto(self, request):
        nome = request.data.get('nome', '')
        loja_id = request.data.get('loja', '')

        if not nome:
            return Response({"error": True, "message": "O campo 'nome' é obrigatório."},status=status.HTTP_400_BAD_REQUEST)
        

        try:
            produtos = self.queryset.filter(nome__icontains=nome, loja_id=loja_id)
            serializer = self.serializer_class(produtos, many=True)
            return Response({"error": False, "produtos": serializer.data})
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=500)
        
    # CRIA UM PRODUTO
    def create(self, request, *args, **kwargs):
        produto_data = request.data.get('produto', {})
        produto_serializer = ProdutoSerializer(data=produto_data)

        if not produto_serializer.is_valid():
            return Response({"error": True, "message": produto_serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Salvar o produto no banco de dados
            produto_serializer.save()

            # Retorna uma resposta com o produto criado e um código 201 CREATED
            return Response({"error": False, "message": "Produto criado com sucesso!", "produto": produto_serializer.data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    # EXCLUIR PRODUTO
    @action(detail=True, methods=['POST'])
    def excluir_produto(self, request, pk=None):
        try:
            produto = self.get_object()
            produto.status = 'E'  # Atualizar o status para 'E' (Excluído)
            produto.save()
            serializer = self.serializer_class(produto)
            return Response({"error": False, "message": "Produto excluído com sucesso!", "produto": serializer.data})
        except Produto.DoesNotExist:
            return Response({"error": True, "message": "Produto não encontrado."}, status=404)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=500)

class ProdutosLojaAPIView(APIView):
    serializer_class = ProdutoSerializer

    def get_queryset(self):
        loja_id = self.kwargs['loja_id']
        return Produto.objects.filter(loja_id=loja_id)

    def get(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.serializer_class(queryset, many=True)
        return Response({ "error": False, "produtos": serializer.data})
    

class EstoqueVieSet(viewsets.ModelViewSet):
    queryset = Estoque.objects.all()
    serializer_class = EstoqueSerializer
    

class EstoqueListView(generics.ListAPIView):
    serializer_class = EstoqueSerializer

    def get_queryset(self):
        loja_id = self.kwargs['loja_id']
        return Estoque.objects.filter(loja_id=loja_id).prefetch_related('estoqueitens_set')

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({"movimentos": serializer.data})

class EstoqueItensVieSet(viewsets.ModelViewSet):
    queryset = EstoqueItens.objects.all()
    serializer_class = EstoqueItensSerializer


# POST ESTOQUE ITENS 
class EstoqueCreateView(APIView):
    def entrada_saida_estoque_produto(self, itens_estoque_data, estoque_data):
        # Percorre cada item do estoque
        for produto_data in itens_estoque_data:
            produto_id = produto_data["produto"]
            quantidade = produto_data["quantidade"]

            try:
                # Obtém o objeto Produto com base no ID fornecido
                produto = Produto.objects.get(pk=produto_id)

                movimento = estoque_data["movimento"]

                # Entrada
                if movimento == "E":
                    produto.estoque += int(quantidade)
                # Saída
                elif movimento == "S":
                    # Verifica se a quantidade solicitada está disponível no estoque
                    if produto.estoque < int(quantidade):
                        return False, f"Produto {produto.nome} possui apenas {produto.estoque} unidades em estoque."
                    produto.estoque -= int(quantidade)
                else:
                    return False, "Movimento de estoque inválido. Use 'E' para entrada e 'S' para saída."

                produto.save()

            except Produto.DoesNotExist:
                return False, f"Produto com ID {produto_id} não encontrado no estoque."

        return True, None
    
    # POST
    def post(self, request, format=None):
        estoque_data = request.data
        
        # Obtenha a lista de itens
        movimento_data = estoque_data.get('movimentoEstoque')

        # Realize a Entrada ou Saida de cada produto do estoque 
        estoque_baixa_ok, estoque_baixa_msg = self.entrada_saida_estoque_produto(movimento_data['estoque_itens'], movimento_data)
        if not estoque_baixa_ok:
            return Response({"message": estoque_baixa_msg}, status=400)

        estoque_serializer = EstoqueSerializer(data={
            "funcionario": movimento_data["funcionario"],
            "nf": movimento_data["nf"],
            "movimento": movimento_data["movimento"],
            "motivo": movimento_data["motivo"],
            "loja": movimento_data["loja"],
        })

        # print(movimento_data)

        if estoque_serializer.is_valid():
            estoque = estoque_serializer.save()

            estoque_itens_data = movimento_data.get("estoque_itens")  # Obtém a lista de itens do estoque

            if estoque_itens_data:
                for item_data in estoque_itens_data:
                    estoque_itens_serializer = EstoqueItensSerializer(data={
                        "estoque": estoque.id,
                        "produto": item_data["produto"],
                        "quantidade": item_data["quantidade"],
                        # "saldo": item_data["saldo"]
                    })

                    if estoque_itens_serializer.is_valid():
                        estoque_itens_serializer.save()
                    else:
                        estoque.delete()  # Remove o pedido criado anteriormente em caso de erro nos itens
                        return Response(estoque_itens_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

                return Response(
                    {
                        "movimentos": {
                            "Estoque": estoque_serializer.data,
                            "Estoque Itens": estoque_itens_serializer.data
                        },
                        "message": "Estoque e Estoque Itens criados com sucesso!"
                    },
                    status=status.HTTP_201_CREATED
                )
            else:
                return Response({"error":"Os campos Produto, Quantidade não podem ser em branco."}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response(estoque_serializer.errors, status=status.HTTP_400_BAD_REQUEST)