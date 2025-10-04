
from rest_framework import viewsets
from .models import Cliente
from .serializers import ClienteSerializer
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.views import APIView
from django.http import Http404


class ClienteViewSet(viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer

    @action(detail=False, methods=['POST'])
    def search_cliente(self, request):
        email = request.data.get('email', '')
        loja_id = request.data.get('lojas', '')

        if not email:
            return Response({"error": True, "message": "O campo 'Email' é obrigatório."}, status=400)

        try:

            clientes = self.queryset.filter(email__icontains=email, lojas=loja_id)
            serializer = self.serializer_class(clientes, many=True)
            return Response({"error": False, "clientes": serializer.data})
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=500)
        
    def create(self, request, *args, **kwargs):
        cliente_data = request.data.get('cliente', {})
        cliente_serializer = ClienteSerializer(data=cliente_data)

        if not cliente_serializer.is_valid():
            return Response({"error": True, "message": cliente_serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Salvar o cliente no banco de dados
            cliente_serializer.save()

            # Retorna uma resposta com o cliente criado e um código 201 CREATED
            return Response({"error": False, "message": "Cliente criado com sucesso!", "cliente": cliente_serializer.data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ClientesListViewSet(generics.ListAPIView):
    serializer_class = ClienteSerializer

    def list(self, request, *args, **kwargs):
        queryset = Cliente.objects.all()
        serializer = self.get_serializer(queryset, many=True)
        clientes_data = serializer.data

        # Adicionar o nome dos restaurantes para cada cliente no resultado
        for cliente_data in clientes_data:
            cliente = Cliente.objects.get(pk=cliente_data['id'])
            cliente_data['nome_lojas'] = [loja.nome for loja in cliente.lojas.all()]

        return Response({"clientes": clientes_data})
    
class ClienteAPView(APIView):

    def get_object(self, pk):
        
        try:
            return Cliente.objects.get(pk=pk)
        except Cliente.DoesNotExist:
            raise Http404

    def put(self, request, pk, format=None):  # Alterei 'pk' para 'cliente_id'
        cliente = self.get_object(pk)

        cliente_serializer = ClienteSerializer(cliente, data=request.data['cliente'])

        if cliente_serializer.is_valid():
            cliente_serializer.save()
            print(cliente)
            return Response(cliente_serializer.data)

        return Response(cliente_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
