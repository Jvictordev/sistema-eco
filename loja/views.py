from rest_framework import viewsets
from .models import Loja, Mesa
from .serializers import LojaSerializer, MesaSerializer, Apartamento, ApartamentoSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer



class LojaViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    queryset = Loja.objects.all()
    serializer_class = LojaSerializer


class MesaViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    queryset = Mesa.objects.all()
    serializer_class = MesaSerializer

    # FILTER MESA
    @action(detail=False, methods=['POST'])
    def search_mesa(self, request):
        numero = request.data.get('numero', '')
        loja_id = request.data.get('loja', '')

        if not numero:
            return Response({"error": True, "message": "O campo 'Numero' é obrigatório."}, status=400)

        try:
            produtos = self.queryset.filter(numero__icontains=numero, loja_id=loja_id)
            serializer = self.serializer_class(produtos, many=True)
            return Response({"error": False, "mesas": serializer.data})
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    # POST MESA
    def create(self, request, *args, **kwargs):
        mesa_data = request.data.get('mesa', {})
        mesa_serializer = MesaSerializer(data=mesa_data)

        if not mesa_serializer.is_valid():
            return Response({"error": True, "message": mesa_serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Salvar a mesa no banco de dados
            mesa_serializer.save()

            # Retorna uma resposta com a mesa criado e um código 201 CREATED
            return Response({"error": False, "message": "Mesa criada com sucesso!", "mesa": mesa_serializer.data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    # PUT MESA
    @action(detail=True, methods=['PUT'])
    def update_mesa(self, request, pk=None):
        try:
            mesa = self.get_object()
            serializer = self.serializer_class(mesa, data=request.data['mesa'], partial=True)

            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Mesa.DoesNotExist:
            return Response({"error": True, "message": "Mesa não encontrada."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    

# RETORNA AS MESAS POR RESTAURANTE
class MesaLojaAPIView(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = MesaSerializer

    def get_queryset(self):
        loja_id = self.kwargs['loja_id']
        return Mesa.objects.filter(loja_id=loja_id)

    def get(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.serializer_class(queryset, many=True)
        return Response({ "error": False, "mesas": serializer.data})
    

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data['user_id'] = self.user.id  # Pode incluir mais informações sobre o usuário se necessário
        return data

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class ApartamentoViewSet(viewsets.ModelViewSet):
    queryset = Apartamento.objects.all()
    serializer_class = ApartamentoSerializer

    # FILTER APARTAMENTO
    @action(detail=False, methods=['POST'])
    def search_apartamento(self, request):
        numero = request.data.get('numero', '')
        loja_id = request.data.get('loja', '')

        if not numero:
            return Response({"error": True, "message": "O campo 'Numero' é obrigatório."}, status=400)

        try:
            produtos = self.queryset.filter(numero__icontains=numero, loja_id=loja_id)
            serializer = self.serializer_class(produtos, many=True)
            return Response({"error": False, "apartamentos": serializer.data})
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    # POST APARTAMENTO
    def create(self, request, *args, **kwargs):
        apartamento_data = request.data.get('apartamento', {})
        apartamento_serializer = ApartamentoSerializer(data=apartamento_data)

        if not apartamento_serializer.is_valid():
            return Response({"error": True, "message": apartamento_serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Salvar o produto no banco de dados
            apartamento_serializer.save()

            # Retorna uma resposta com o produto criado e um código 201 CREATED
            return Response({"error": False, "message": "Apartamento criado com sucesso!", "apartamento": apartamento_serializer.data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
     # PUT APARTAMENTO
    @action(detail=True, methods=['PUT'])
    def update_apartamento(self, request, pk=None):
        try:
            apartamento = self.get_object()
            serializer = self.serializer_class(apartamento, data=request.data['apartamento'], partial=True)

            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Apartamento.DoesNotExist:
            return Response({"error": True, "message": "Apartamento não encontrado."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": True, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    # RETORNA OS APARTAMENTOS POR RESTAURANTE
class ApartamentoLojaAPIView(APIView):
    serializer_class = ApartamentoSerializer

    def get_queryset(self):
        loja_id = self.kwargs['loja_id']
        return Apartamento.objects.filter(loja_id=loja_id)

    def get(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.serializer_class(queryset, many=True)
        return Response({ "error": False, "apartamentos": serializer.data})