from django.db import models
from loja.models import Loja

class Cliente(models.Model):
    STATUS_CHOICES = (
        ('A', 'Ativo'),
        ('I', 'Inativo')
    )

    SEXO_CHOICES = (
        ('M', 'Masculino'),
        ('F', 'Feminino')
    )

    nome = models.CharField(max_length=50, null=False, blank=False)
    cpf = models.CharField(max_length=11, null=True, blank=True)
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES, null=True, blank=True, default='M')
    senha = models.CharField(max_length=10, null=True, blank=True,)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, blank=False, null=False, default='A')
    email = models.CharField(max_length=80, null=True, blank=True)
    telefone = models.CharField(max_length=15, null=True, blank=True,)
    saldo = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    created = models.DateTimeField(
        'criado em',
        auto_now_add=True,
        auto_now=False
    )
    updated = models.DateTimeField(
        'atualizado em',
        auto_now_add=False,
        auto_now=True
    )
    lojas = models.ManyToManyField(Loja, through='LojaCliente')

    def __str__(self):
        return f"{self.nome}"

class LojaCliente(models.Model):
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.cliente}"