from django.contrib import admin
from .models import  Categoria, Produto, Estoque, EstoqueItens, Venda, ItensVenda

admin.site.register(Categoria)
admin.site.register(EstoqueItens)
@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = (
        '__str__',
        'nome',      
        'codigo',      
        'descricao',      
        'preco_de_compra',      
        'preco_de_venda',      
        'categoria',      
        'estoque',      
        'estoque_minimo',   
        'tipo_produto',   
        'loja'
    )
    search_fields = ('nome',)
    list_filter = ('tipo_produto',)


class EstoqueItensInline(admin.TabularInline):
    model = EstoqueItens
    extra = 0


@admin.register(Estoque)
class EstoqueAdmin(admin.ModelAdmin):
    inlines = (EstoqueItensInline,)
    list_display = ('__str__','loja', 'funcionario')
    search_fields = ('nf',)
    list_filter = ('funcionario',)
    # date_hierarchy = 'created'



class ItensVendaInline(admin.TabularInline):
    model = ItensVenda
    extra = 0

@admin.register(Venda)
class VendaAdmin(admin.ModelAdmin):
    inlines = (ItensVendaInline,)
    list_display = (
        '__str__',
        'funcionario',
        'movimento',
        'motivo', 
        'total_venda',
        'data_venda', 
        'update', 
        'loja'
    )
    search_fields = ('data_venda',)
    list_filter = ('movimento',)