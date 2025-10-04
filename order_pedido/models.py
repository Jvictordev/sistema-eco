from django.db import models
from loja.models import Loja, Mesa, Apartamento
from cliente.models import Cliente
from estoque.models import Produto
from django.contrib.auth.models import User
from decimal import Decimal
from django.db.models import Sum
from django.utils import timezone
from datetime import datetime
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.core.validators import RegexValidator
from django.utils import timezone
from django.db.models import Q


class Garcon(models.Model):
    SEXO_CHOICES = (
        ('M', 'Masculino'),
        ('F', 'Feminino')
    )

    STATUS_CHOICES = (
        ('A', 'Ativo'),
        ('I', 'Inativo')
    )

    nome = models.CharField(max_length=50, null=False, blank=False)
    email = models.EmailField(max_length=80, null=True, blank=True)
    senha = models.CharField(max_length=10, null=False, blank=False)

    cpf = models.CharField(
        max_length=14,
        blank=True,
        null=True,
        unique=True
    )

    telefone = models.CharField(max_length=15, null=False, blank=False)
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES, null=False, blank=False)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, blank=False, null=False, default='A')
    data_cadastro = models.DateTimeField(auto_now_add=True, auto_now=False)
    updated = models.DateTimeField('atualizado em', auto_now_add=False, auto_now=True)
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE)

    def __str__(self):
        return f"Garçon: {self.nome}"

class Proprietario(models.Model):
    SEXO_CHOICES = (
        ('M', 'Masculino'),
        ('F', 'Feminino')
    )

    STATUS_CHOICES = (
        ('A', 'Ativo'),
        ('I', 'Inativo')
    )

    nome = models.CharField(max_length=50, null=False, blank=False)
    cpf = models.CharField(
        max_length=14,
        blank=True,
        null=True,
        unique=True
    )
    email = models.EmailField(max_length=80, null=False, blank=False)
    telefone = models.CharField(max_length=15, null=False, blank=False)
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES, null=False, blank=False)
    saldo = models.DecimalField(max_digits=7, decimal_places=2, default=100)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, blank=False, null=False, default='A')
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE)
    data_cadastro = models.DateTimeField(auto_now_add=True, auto_now=False)
    updated = models.DateTimeField('atualizado em', auto_now_add=False, auto_now=True)

    

    # def renovar_saldo(self):
    #     # Renova o saldo para 100 reais
    #     self.saldo = 100
    #     # Atualiza a data da última renovação
    #     self.updated = timezone.now()
    #     # Salva as alterações no banco de dados
    #     self.save()

    # def agendar_renovacao_saldo(self):
    #     # Agendar a renovação do saldo a cada 30 dias
    #     # scheduler.every(30).days.do(self.renovar_saldo)
    #     schedule.every(1).minutes.do(self.renovar_saldo)

    #     # Iniciar o loop de execução da tarefa em uma thread separada
    #     def run_schedule():
    #         while True:
    #             schedule.run_pending()
    #             time.sleep(1)

    #     thread = threading.Thread(target=run_schedule)
    #     thread.start()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        # Ao salvar uma nova instância do Proprietario, inicia automaticamente o agendamento
        # if not hasattr(self, '_agendamento_iniciado'):
        #     self._agendamento_iniciado = True
        #     print("Agendamento do valor do saldo do proprietario")
        #     self.agendar_renovacao_saldo()

    def __str__(self):
        return f"Proprietario: {self.nome}"

# Agendador para renovar o saldo automaticamente após 30 dias
# def agendar_renovacao_saldo(proprietario_id):
#     schedule('proprietario.models.renovar_saldo', proprietario_id, q_options={'timeout': 300})

# # Sinal para agendar a renovação do saldo após cada salvamento do Proprietario
# @receiver(post_save, sender=Proprietario)
# def agendar_renovacao_saldo_apos_30_dias(sender, instance, **kwargs):
#     agendar_renovacao_saldo(instance.id)


class Operador(models.Model):
    STATUS_CHOICES = (
        ('A', 'Ativo'),
        ('I', 'Inativo'),
    )

    nome = models.CharField(max_length=50, blank=False, null=False)
    codigo = models.CharField(max_length=5, blank=False, null=False)
    status = models.CharField(max_length=1, default='A', choices=STATUS_CHOICES)
    created = models.DateTimeField('criado em', auto_now_add=True, auto_now=False)
    updated = models.DateTimeField('atualizado em', auto_now_add=False, auto_now=True)
    caixa_aberto = models.BooleanField(default=False)
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.nome}"



# Formas de pagamento - OK
class FormaPagamento(models.Model):
    STATUS_CHOICES = (
        ('A', 'Ativa'),
        ('I', 'Inativa')
    )
     
    descricao = models.CharField(max_length=30, null=False, blank=False)
    created = models.DateTimeField('criado em', auto_now_add=True, auto_now=False)
    updated = models.DateTimeField('atualizado em', auto_now_add=False, auto_now=True)
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='A', null=False, blank=False)

    def __str__(self):
            return  f"Forma de Pagamento: {self.descricao}"


# Pedidos - OK  
class Pedido(models.Model):
    STATUS_CHOICES = (
        ('PE', 'Pendente'),
        ('PG', 'Pago'),
        ('CA', 'Cancelado'),
    )

    produto = models.ManyToManyField(Produto, through='ItemPedido')
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, null=True, blank=True)
    garcon = models.ForeignKey(Garcon, on_delete=models.CASCADE, null=True, blank=True)
    desconto = models.IntegerField(null=True, blank=True)
    mesa = models.ForeignKey(Mesa, on_delete=models.CASCADE, null=True, blank=True)
    apartamento = models.ForeignKey(Apartamento, on_delete=models.CASCADE, null=True, blank=True)

    proprietario = models.ForeignKey(Proprietario, on_delete=models.CASCADE, null=True, blank=True)
    user_admin = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False)
    valor_do_pedido = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    taxa = models.DecimalField(max_digits=7, decimal_places=2, default=0.0)
    valor_total_a_pagar = models.DecimalField(max_digits=7, decimal_places=2, default=0.0)
    troco = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=2, choices=STATUS_CHOICES, default='PE')
    created = models.DateTimeField('criado em', auto_now_add=True, auto_now=False)
    # se caso de erro verificar aqui a data esta timezo.now().date()
    date_created = models.DateField('data de criação', auto_now_add=True)
    updated = models.DateTimeField('atualizado em', auto_now_add=False, auto_now=True)
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE)
    operador = models.ForeignKey(Operador, on_delete=models.CASCADE)
    caixa = models.ForeignKey('AberturaFechamentoCaixa', on_delete=models.CASCADE)
    delivery = models.BooleanField()

    def atualizar_valores_do_pedido(self):
        item_pedidos = self.item_pedido.all()
        total = sum(Decimal(item.produto.preco_de_venda) * item.quantidade for item in item_pedidos)

         # Aplica o desconto (se houver)
        if self.desconto > 0:
            total *= (1 - Decimal(self.desconto) / 100)  # Aplica o desconto em porcentagem
    
        
        # Adicionando a lógica para calcular a taxa de 10% se houver um garçom
        self.taxa = Decimal('0.1') * total if self.garcon else Decimal('0.0')
        
        self.valor_do_pedido = total
        self.valor_total_a_pagar = self.taxa + self.valor_do_pedido

        self.save()

    def calcular_troco(self):
        if self.valor_total_a_pagar and self.pagamentos.exists():
            valor_pago_total = sum(pagamento.valor_pago for pagamento in self.pagamentos.all())
            self.troco = valor_pago_total - self.valor_total_a_pagar
        else:
            self.troco = None

    def calcular_valor_final_caixa(self):
        # Verifica se o caixa está associado ao pedido
        if self.caixa:
            self.caixa.calcular_valor_final()

    def save(self, *args, **kwargs):
        self.calcular_troco()
        super().save(*args, **kwargs)

    def __str__(self):
        return  f"Pedido: {self.id}"
    
# Itens de um Pedido - OK 
class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='item_pedido')
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, null=False , blank=False)
    quantidade = models.DecimalField(max_digits=7, decimal_places=3, null=True, blank=True)
    user_admin = models.ForeignKey(User, on_delete=models.CASCADE)
    created = models.DateTimeField('criado em', auto_now_add=True, auto_now=False)
    updated = models.DateTimeField('atualizado em', auto_now_add=False, auto_now=True)
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE)
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.pedido.atualizar_valores_do_pedido()
    def total(self):
        return self.quantidade * self.produto.preco_de_venda

    def __str__(self):
        return f"Pedido: {self.pedido} - {self.created}"
    
class PagamentoPedido(models.Model):
    operador = models.ForeignKey(Operador, on_delete=models.CASCADE)
    forma_pagamento = models.ManyToManyField(FormaPagamento, through='RelacaoFormaPagamento')
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='pagamentos')
    # pedido = models.ManyToManyField(Pedido, related_name='pagamentos')
    valor_total_do_pedidos = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    valor_pago = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    desconto = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    valor_total_a_pagar = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    data_pagamento = models.DateTimeField('data de pagamento',auto_now_add=True, auto_now=False)
    updated = models.DateTimeField('atualizado em', auto_now_add=False, auto_now=True)
    caixa = models.ForeignKey('AberturaFechamentoCaixa', on_delete=models.CASCADE)
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE) 
    

    def __str__(self):
        return f"Pedido {self.pedido}"
    
# class MultiPagamentoPedido(models.Model):
#     operador = models.ForeignKey(Operador, on_delete=models.CASCADE)
#     forma_pagamento = models.ManyToManyField(FormaPagamento, through='RelacaoFormaPagamento')
#     # pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='pagamentos')
#     pedido = models.ManyToManyField(Pedido, related_name='pagamentos')
#     valor_total_do_pedidos = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
#     valor_pago = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
#     desconto = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
#     valor_total_a_pagar = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
#     data_pagamento = models.DateTimeField('data de pagamento',auto_now_add=True, auto_now=False)
#     updated = models.DateTimeField('atualizado em', auto_now_add=False, auto_now=True)
#     caixa = models.ForeignKey('AberturaFechamentoCaixa', on_delete=models.CASCADE)
#     loja = models.ForeignKey(Loja, on_delete=models.CASCADE) 
    
#     # id do caixa aberto

#     def __str__(self):
#         return f"Pedido {self.pedido}"

class RelacaoFormaPagamento(models.Model):
    forma_pagamento = models.ForeignKey(FormaPagamento, on_delete=models.CASCADE, related_name='forma_pagamento_pedido')
    pagamentos = models.ForeignKey(PagamentoPedido, on_delete=models.CASCADE, null=False , blank=False)
    valor = models.DecimalField(max_digits=7, decimal_places=3, null=True, blank=True)


    def __str__(self):
        return f'Forma de pagamento {self.forma_pagamento}'

    
# Retorna os Pedidos de um Mesa - OK
# class PedidoMesa(models.Model):
#     pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE)
#     mesa = models.ForeignKey(Mesa, on_delete=models.CASCADE)
#     loja = models.ForeignKey(Loja, on_delete=models.CASCADE)

#     def __str__(self):
#         return f"Pedido: {self.pedido} - Mesa: {self.mesa}"

# # Retorna os Pedidos de um Aparatamento - OK
# class PedidoApartamento(models.Model):
#     pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE)
#     apartamento = models.ForeignKey(Apartamento, on_delete=models.CASCADE)
#     loja = models.ForeignKey(Loja, on_delete=models.CASCADE)

#     def __str__(self):
#         return f"Pedido: {self.pedido} - Apartamento: {self.apartamento}"

class AberturaFechamentoCaixa(models.Model):
    STATUS_CHOICES = (
        ('A', 'Aberto'),
        ('F', 'Fechado'),
    )
    operador = models.ForeignKey(Operador, on_delete=models.CASCADE)
    status = models.CharField(max_length=1, default='A', choices=STATUS_CHOICES, null=False, blank=False)
    data_hora_abertura = models.DateTimeField('aberto em', auto_now_add=True, auto_now=False)
    valor_inicial = models.DecimalField(max_digits=10, decimal_places=2)
    data_hora_fechamento = models.DateTimeField('fechado em', auto_now_add=True, auto_now=False)
    valor_final = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE)

    def __str__(self):
        return f"Abertura {self.data_hora_abertura} por Operador {self.operador.codigo}"
    

    def calcular_valor_final(self):
        # Verifica se o caixa está aberto
        if self.status == 'A':
            # Soma dos valores dos pedidos associados ao caixa
            total_pedidos = Pedido.objects.filter(caixa=self).aggregate(Sum('valor_total_a_pagar'))['valor_total_a_pagar__sum']
            total_pedidos = total_pedidos or 0  # Define como 0 se não houver pedidos

            # Atualiza o campo valor_final do caixa
            self.valor_final = total_pedidos
            self.save()
    
    def delete(self):
        mesas = Mesa.objects.filter(status='O')

        # Atualiza o status de todas as mesas para 'L'
        for mesa in mesas:
            mesa.status = 'L'
            print(mesa.id)
            print(mesa.status)
        mesa.save()
        self.save()


@receiver(post_delete, sender=AberturaFechamentoCaixa)
def atualizar_caixa_aberto_do_operador(sender, instance, **kwargs):
    # Verifique se a instância excluída tem um operador associado
        # Obtém todas as mesas com status 'O'
    
    if instance.operador:
        # Obtém o operador associado
        operador = instance.operador

        # Verifica se ainda há caixas abertos associados ao operador
        caixas_abertos = AberturaFechamentoCaixa.objects.filter(operador=operador, status='A').exists()



        # Atualiza o campo caixa_aberto do operador
        operador.caixa_aberto = caixas_abertos
        operador.save()

    # mesas = Mesa.objects.filter(status='O')
    # if mesa.status == 'O':
    #     # Atualiza o status de todas as mesas para 'L'
    #     for mesa in mesas:
    #             mesa.status = 'L'
    #             print(mesa.id)
    #             print(mesa.status)
    #             mesa.save()
    # mesa.save()
    


class RegistroFormaPagamento(models.Model):
    caixa = models.ForeignKey(AberturaFechamentoCaixa, on_delete=models.CASCADE)
    forma_pagamento = models.ForeignKey(FormaPagamento, on_delete=models.CASCADE)
    valor_total = models.DecimalField(max_digits=10, decimal_places=2)

class RegistroFecharCaixaFormaPagamento(models.Model):
    caixa = models.ForeignKey(AberturaFechamentoCaixa, on_delete=models.CASCADE)
    forma_pagamento = models.ForeignKey(FormaPagamento, on_delete=models.CASCADE)
    valor = models.DecimalField(max_digits=10, decimal_places=2)

class RelatorioCaixa(models.Model):
    caixa_aberto = models.ForeignKey('AberturaFechamentoCaixa', on_delete=models.CASCADE)
    registros_forma_pagamento = models.JSONField()
    registros_finalizadoras = models.JSONField()
    sangrias_caixa = models.JSONField()

     # Adicione um campo para armazenar as diferenças como JSON
    diferenca_forma_pagamento = models.JSONField(default=dict)

    def __str__(self):
        return f'RelatorioCaixa - Caixa {self.caixa_aberto.id}'
    def save(self, *args, **kwargs):
        # Converte os objetos Decimal para float antes de salvar no JSONField
        self.registros_forma_pagamento = self.convert_decimal_to_float(self.registros_forma_pagamento)
        self.registros_finalizadoras = self.convert_decimal_to_float(self.registros_finalizadoras)
        self.sangrias_caixa = self.convert_decimal_to_float(self.sangrias_caixa)

        # Converte os objetos datetime para strings antes de salvar no JSONField
        self.sangrias_caixa = self.convert_datetime_to_string(self.sangrias_caixa)

        super().save(*args, **kwargs)

    def convert_decimal_to_float(self, data):
        if isinstance(data, list):
            return [self.convert_decimal_to_float(item) for item in data]
        elif isinstance(data, dict):
            return {key: self.convert_decimal_to_float(value) for key, value in data.items()}
        elif isinstance(data, Decimal):
            return float(data)
        else:
            return data
        
    def convert_datetime_to_string(self, data):
        if isinstance(data, list):
            return [self.convert_datetime_to_string(item) for item in data]
        elif isinstance(data, dict):
            return {key: self.convert_datetime_to_string(value) for key, value in data.items()}
        elif isinstance(data, datetime):
            return data.strftime('%Y-%m-%dT%H:%M:%S')  # Use o formato desejado
        else:
            return data


class SangriaDeCaixa(models.Model):
    MOTIVO_CHOICES = (
        ('R', 'Retirada'),
        ('D', 'Despesa')
    )
    user_admin = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False)
    caixa = models.ForeignKey(AberturaFechamentoCaixa, on_delete=models.CASCADE)
    operador = models.ForeignKey(Operador, on_delete=models.CASCADE)
    data_hora = models.DateTimeField('data de retirada', auto_now_add=True, auto_now=False)
    descricao = models.CharField(max_length=100, null=True, blank=True)
    motivo = models.CharField(max_length=1, choices=MOTIVO_CHOICES, default='R')
    valor = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE)

    def __str__(self):
        return f"Sangria de caixa de {self.operador} em {self.data_hora}"

    