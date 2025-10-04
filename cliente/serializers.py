from rest_framework import serializers
from .models import Cliente, Loja

class ClienteSerializer(serializers.ModelSerializer):
    lojas = serializers.PrimaryKeyRelatedField(
        queryset=Loja.objects.all(),
        many=True
    )
    class Meta:
        model = Cliente
        fields = '__all__'
    
    def get_nome_restaurantes(self, obj):
        return [loja.nome for loja in obj.lojas.all()]