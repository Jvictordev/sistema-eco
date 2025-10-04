from django.contrib import admin


from .models import Operador, ItemPedido, Pedido, FormaPagamento, PagamentoPedido, RelacaoFormaPagamento, AberturaFechamentoCaixa, SangriaDeCaixa, RegistroFormaPagamento, RegistroFecharCaixaFormaPagamento, RelatorioCaixa, Proprietario, Garcon

admin.site.register(Operador)
admin.site.register(FormaPagamento)
admin.site.register(AberturaFechamentoCaixa)
admin.site.register(SangriaDeCaixa)
admin.site.register(RegistroFormaPagamento)
admin.site.register(RegistroFecharCaixaFormaPagamento)
admin.site.register(RelatorioCaixa)
admin.site.register(Garcon)
admin.site.register(Proprietario)


class ItemPedidoAdmin(admin.TabularInline):
    model = ItemPedido
    extra = 0
    # fields = (
    #     'pedido',        # relacionamento com Pedido (vai ser preenchido automaticamente no inline)
    #     'produto',
    #     'quantidade',
    #     'user_admin',
    #     'loja',
    # )
    readonly_fields = ('created',)
    

    

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'caixa_id', 'cliente', 'mesa', 'proprietario', 'apartamento','desconto', 'user_admin','garcon', 'valor_do_pedido', 'valor_total_a_pagar','troco', 'status', 'loja', 'delivery', 'date_created')
    search_fields = ('id', 'cliente')

    inlines = [ItemPedidoAdmin]

class RelacaoFormaPagamentoAdmin(admin.TabularInline):
    model = RelacaoFormaPagamento
    extra = 0


@admin.register(PagamentoPedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id','operador', 'data_pagamento','valor_total_a_pagar', 'caixa_id' )
    search_fields = ('id', 'operador')

    inlines = [RelacaoFormaPagamentoAdmin]