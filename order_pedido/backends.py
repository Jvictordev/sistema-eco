# from django.contrib.auth.backends import ModelBackend
# from .models import Operador

# class OperadorBackend(ModelBackend):
#     def authenticate(self, request, pk, username=None, password=None, **kwargs):
#         try:
#             operador = Operador.objects.get(id=pk)
#         except Operador.DoesNotExist:
#             return None

#         if operador.check_password(password):
#             return operador
#         return None