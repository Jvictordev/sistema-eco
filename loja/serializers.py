from rest_framework import serializers
from .models import Loja, Mesa, Apartamento

class LojaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Loja
        fields = '__all__'

class MesaSerializer(serializers.ModelSerializer):
    loja_nome = serializers.CharField(source='loja.nome', read_only=True)
    class Meta:
        model = Mesa
        fields = "__all__"


class ApartamentoSerializer(serializers.ModelSerializer):
    proprietario_nome = serializers.CharField(source='proprietario.nome', read_only=True)
    loja_nome = serializers.CharField(source='loja.nome', read_only=True)
    class Meta:
        model = Apartamento
        fields = '__all__'