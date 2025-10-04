# from typing import Iterable, Optional
from django.db import models
from django.core.validators import MinValueValidator
from django.contrib.auth.models import User
from loja.models import Loja
# from django.db.models import Sum

class TimeStampedModel(models.Model):
    # só atualiza quando cria
    created = models.DateTimeField(
        'criado em',
        auto_now_add=True,
        auto_now=False
    )
    # atualiza quando altera
    updated = models.DateTimeField(
        'atualizado em',
        auto_now_add=False,
        auto_now=True
    )

    class Meta:
        abstract = True

class Categoria(models.Model):
    funcionario = models.ForeignKey(User, on_delete=models.CASCADE)
    nome = models.CharField(max_length=30, null=False, blank=False)
    created = models.DateTimeField('criado em', auto_now_add=True, auto_now=False)
    update = models.DateTimeField('atualizado em',auto_now_add=False, auto_now=True)
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, null=False, blank=False)

    def __str__(self):
        return self.nome
    
class Produto(models.Model): 

    FINALIDADE_CHOICES = (
        ('PV', 'Produto para Venda'),
        ('PP', 'Produto para Producao')
    )

    STATUS_PRODUTO_CHOICES = (
        ('A', 'Ativo'),
        ('E', 'Excluido'),
    )

    TIPO_PRODUTO_CHOICES = (
        ('AG', 'Agranel'),
        ('VL', 'Volume')
    )

    nome = models.CharField(max_length=30, null=False, blank=False, unique=True)
    codigo = models.CharField(max_length=50, unique=True)
    descricao = models.CharField(max_length=100, null=False, blank=False)
    # image = models.ImageField(upload_to='products', blank=True, null=True)

    preco_de_compra = models.DecimalField(max_digits=7, decimal_places=2)
    preco_de_venda = models.DecimalField(max_digits=7, decimal_places=2)


    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)
    tipo_produto = models.CharField(max_length=2, choices=TIPO_PRODUTO_CHOICES)
    finalidade = models.CharField(max_length=2, choices=FINALIDADE_CHOICES) 
    estoque = models.IntegerField(default=0)
    estoque_minimo = models.IntegerField(default=0)
    status = models.CharField(max_length=1, null=False, blank=False, default='A')
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, null=False, blank=False)

    
    def __str__(self):
        return self.nome
    
class Estoque(TimeStampedModel): 

    MOVIMENTO_CHOICES = (
        ('E', 'Entrada'),
        ('S', 'Saida'),
    )

    funcionario = models.ForeignKey(User, on_delete=models.CASCADE)
    nf = models.IntegerField('nota fiscal', null=True, blank=True)
    movimento = models.CharField(max_length=1, choices=MOVIMENTO_CHOICES)
    motivo = models.CharField(max_length=30, null=True, blank=True)
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, null=False, blank=False)

    def __str__(self):
        return str(self.loja)


class EstoqueItens(models.Model):
    estoque = models.ForeignKey(Estoque, on_delete=models.CASCADE)
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE)
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    saldo = models.IntegerField(null=True, blank=True)
    
    class Meta:
        ordering=('pk',)

    def __str__(self):
        return f"{self.pk} - {self.estoque.pk} - {self.produto}"
    
# TABELA DE VENDA -  PARA REGISTRAR VENDAS 
class Venda(models.Model):
    MOVIMENTO_VENDAS_CHOICES = (
        ('V', 'Venda'),
        ('C', 'Cancelamento'),
    )

    funcionario = models.ForeignKey(User, on_delete=models.CASCADE)
    movimento = models.CharField(max_length=1, choices=MOVIMENTO_VENDAS_CHOICES)
    motivo = models.CharField(max_length=30, null=True, blank=True)
    data_venda = models.DateTimeField(auto_now_add=True, auto_now=False)
    update = models.DateTimeField('atualizado em',auto_now_add=False, auto_now=True)
    total_venda = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, null=False, blank=False)

    def __str__(self):
        return f"Venda {self.pk}"

class ItensVenda(models.Model):
    venda = models.ForeignKey(Venda, on_delete=models.CASCADE)
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE)
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    preco_unitario = models.DecimalField(max_digits=7, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # def save(self, *args, **kwargs):
    #     # self.subtotal = self.preco_unitario * self.quantidade
    #     super().save()
        # self.venda.total_venda = self.venda.itensvenda_set.aggregate(Sum('subtotal'))['subtotal__sum'] or 0
        # self.venda.save()

    def __str__(self):
        return f"Item {self.pk} - {self.produto}"