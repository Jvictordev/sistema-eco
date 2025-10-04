from rest_framework import serializers
from .models import Categoria, Produto, Estoque, EstoqueItens, Venda, ItensVenda

class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = '__all__'


class ProdutoSerializer(serializers.ModelSerializer):
    # retrna o nome da categoria 
    categoria_nome = serializers.CharField(source='categoria.nome', read_only=True)  # Ajuste aqui
    class Meta:
        model = Produto
        fields = '__all__'


class EstoqueItensSerializer(serializers.ModelSerializer):

    produto_nome = serializers.CharField(source='produto.nome', read_only=True)
    class Meta:
        model = EstoqueItens
        fields = '__all__'

class EstoqueSerializer(serializers.ModelSerializer):
    estoqueitens_set= EstoqueItensSerializer(many=True, read_only=True)

    funcionario_nome = serializers.CharField(source='funcionario.username', read_only=True)  # Ajuste aqui
    loja_nome = serializers.CharField(source='loja.nome', read_only=True)  # Ajuste aqui
    class Meta:
        model = Estoque
        fields = '__all__'

    def validate(self, data):
        movimento = data.get('movimento')
        motivo = data.get('motivo')

        if movimento == 'S' and (motivo is None or motivo == ''):
            raise serializers.ValidationError('O campo Motivo é obrigatório quando o movimento é Saída.')

        return data
    
class ItensVendaSerializer(serializers.ModelSerializer):
    class Meta: 
        model = ItensVenda
        fields = '__all__'

class VendaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Venda
        fields = '__all__'

    def validate(self, data):
        movimento = data.get('movimento')
        motivo = data.get('motivo')

        if movimento == 'C' and (motivo is None or motivo == ''):
            raise serializers.ValidationError('O campo Motivo é obrigatório quando o movimento é Cancelamento.')
        return data

