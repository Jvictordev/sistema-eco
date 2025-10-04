from rest_framework import serializers
from .models import FormaPagamento, Pedido, ItemPedido, Operador, SangriaDeCaixa, PagamentoPedido, RelacaoFormaPagamento, AberturaFechamentoCaixa, RegistroFecharCaixaFormaPagamento, RelatorioCaixa, Garcon, Proprietario


class GarconSerializer(serializers.ModelSerializer):
    class Meta:
        model= Garcon
        fields = '__all__'

class ProprietarioSerializer(serializers.ModelSerializer):
    class Meta:
        model= Proprietario
        fields = '__all__'


class FormaPagamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormaPagamento
        fields = '__all__'


class PagamentoPedidoSerializer(serializers.ModelSerializer):

    class Meta:
        model = PagamentoPedido
        fields = '__all__'

class RelacaoFormaPagamentoSerializer(serializers.ModelSerializer):
    descricao_forma_pagamento = serializers.CharField(source='forma_pagamento.descricao', read_only=True)

    class Meta:
        model = RelacaoFormaPagamento
        fields = '__all__'

class ItemPedidoSerializer(serializers.ModelSerializer):    
    class Meta:
        model = ItemPedido
        fields = '__all__'

class PedidoSerializer(serializers.ModelSerializer):
    operador_nome = serializers.CharField(source='operador.nome', read_only=True)
    mesa_numero = serializers.CharField(source='mesa.numero', read_only=True)
    proprietario_nome = serializers.CharField(source='proprietario.nome', read_only=True)
    cliente_nome = serializers.CharField(source='cliente.nome', read_only=True)
    apartamento_numero = serializers.CharField(source='apartamento.numero', read_only=True)
    # retorna os detalhes de IntensPedido
    item_pedido = ItemPedidoSerializer(many=True, read_only=True)
    # pagamentos = PagamentoPedidoSerializer(many=True, read_only=True)
    class Meta:
        model = Pedido
        fields = '__all__'

class OperadorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Operador
        fields = '__all__'


class SangriaDeCaixaSerializer(serializers.ModelSerializer):
    class Meta:
        model = SangriaDeCaixa
        fields = "__all__"

class InformacoesFormaPagamentoSerializer(serializers.Serializer):
    forma_pagamento_id = serializers.IntegerField()
    descricao = serializers.CharField()
    vendas = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)


class InformacoesOperadorSerializer(serializers.Serializer):
    operador_id = serializers.IntegerField()
    nome = serializers.CharField()
    informacoes_formas_pagamento = InformacoesFormaPagamentoSerializer(many=True, read_only=True)
    sangria_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    vendas_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    saldo_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)



class AberturaFechamentoCaixaSerializer(serializers.ModelSerializer): 
    operador_nome = serializers.SerializerMethodField()
    codigo_operador = serializers.SerializerMethodField()
    class Meta: 
        model = AberturaFechamentoCaixa
        fields = '__all__'

    def get_operador_nome(self, obj):
        # Aqui, 'obj' representa a instância de AberturaFechamentoCaixa
        # Certifique-se de ajustar o nome do campo do relacionamento com o operador
        if obj.operador:
            return obj.operador.nome  # Supondo que o campo com o nome do operador seja 'nome'
        return None
    def get_codigo_operador(self, obj):
        # Implemente a lógica para obter o código do operador
        # Certifique-se de ajustar o nome do campo do relacionamento com o operador
        if obj.operador:
            return obj.operador.codigo  # Supondo que o campo com o código do operador seja 'codigo'
        return None
    
class RegistroFecharCaixaFormaPagamentoSerializer(serializers.ModelSerializer):
    forma_pagamento_nome = serializers.SerializerMethodField()
    class Meta:
        model = RegistroFecharCaixaFormaPagamento
        fields = '__all__'

    def get_forma_pagamento_nome(self, obj):
        # Aqui, 'obj' representa a instância de RegistroFecharCaixaFormaPagamento
        # Certifique-se de ajustar o nome do campo do relacionamento com a forma de pagamento
        if obj.forma_pagamento:
            return obj.forma_pagamento.descricao  # Ajuste 'descricao' conforme necessário
        return None
    

class RelatorioCaixaSerializer(serializers.ModelSerializer):
    caixa_aberto = AberturaFechamentoCaixaSerializer()
    class Meta:   
        model = RelatorioCaixa
        fields = '__all__'
