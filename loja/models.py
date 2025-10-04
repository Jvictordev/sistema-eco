from django.db import models

class Loja(models.Model):
    nome = models.CharField(max_length=30, null=False, blank=False)
    serial_key = models.CharField(max_length=20, null=False, blank=False)
    cidade = models.CharField(max_length=30, null=False, blank=False)
    bairro = models.CharField(max_length=30, null=False, blank=False)
    numero_telefone = models.CharField(max_length=20, null=False, blank=False)
    rua = models.CharField(max_length=30, null=False, blank=False)
    cep = models.CharField(max_length=9, null=False, blank=False)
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
    
    def __str__(self):
            return self.nome
    

class Mesa(models.Model):
    STATUS_CHOICES = (
        ('L', 'Livre'),         # Status para mesa livre
        ('O', 'Ocupada'),       # Status para mesa ocupada
    )

    numero = models.IntegerField(unique=True)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='L')
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE)
    created = models.DateTimeField('criado em',auto_now_add=True, auto_now=False)
    updated = models.DateTimeField('atualizado em', auto_now_add=False, auto_now=True)

    def __str__(self):
        return f"Mesa: {str(self.numero)}"
    
class Apartamento(models.Model):
    STATUS_CHOICES = (
        ('D', 'Disponivél'),
        ('O', 'Ocupado'),
    )
    numero = models.IntegerField()
    proprietario = models.ForeignKey('order_pedido.Proprietario', on_delete=models.CASCADE)
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, null=False, blank=False, default='D')
    created = models.DateTimeField('criado em',auto_now_add=True, auto_now=False)
    updated = models.DateTimeField('atualizado em', auto_now_add=False, auto_now=True)

    def __str__(self):
        return f" Apto: {str(self.numero)}"