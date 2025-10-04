from django.contrib import admin
from .models import Loja, Mesa, Apartamento

# Register your models here.
admin.site.register(Mesa)
@admin.register(Loja)
class LojaList(admin.ModelAdmin):
    list_display = ('id','nome', 'serial_key')
    search_fields = ('nome',)

@admin.register(Apartamento)
class ApartamentoList(admin.ModelAdmin):
    list_display = ('id','proprietario', 'numero', 'loja', 'status')
    search_fields = ('proprietario',)